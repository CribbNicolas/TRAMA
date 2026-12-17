//! The parser: tokens in; a tree and diagnostics out (T-003).
//!
//! It is a port of the reference parser in `tools/check_examples.py`, rule by rule and with the same
//! names, so that a difference found by `tools/check_parser.py` is a matter of reading two functions
//! side by side. Recursive descent, with Pratt parsing for expressions. Where it follows the
//! reference against the text of TRAMA-01, `crates/core/REFERENCE.md` says so.
//!
//! Unlike the reference, it goes on after an error, at definitions only: the failed item becomes a
//! hole, and parsing resumes at the next `fn`, `type`, `law`, `tool` or `plan` that starts a line at
//! column 1. The first diagnostic is always the reference's. Nesting is bounded (T1002).
//!
//! The bound is what keeps a text from overflowing the stack, so a caller must give the parser
//! enough stack for it: measured for 256 levels of the deepest path, nested blocks, it is under
//! 1 MB in a release build and under 4 MB in a debug build. `trama` parses on a thread of its own
//! with 64 MB; a host that embeds the core, as WebAssembly or otherwise, gives at least 4 MB.

use crate::diagnostic::{Applicability, Code, Diagnostic, Fix};
use crate::lexer::{Comment, Token, TokenKind, lex};
use crate::source::{Source, Span};
use crate::tree::*;

/// The most diagnostics kept; the rest are counted (TRAMA-03 §4.1).
pub const MAX_DIAGNOSTICS: usize = 20;
/// The deepest nesting of expressions, types and patterns. See the module's note on the stack.
pub const MAX_NESTING: usize = 256;

pub struct Parsed {
    pub program: Program,
    pub diagnostics: Vec<Diagnostic>,
    /// Diagnostics beyond the first `MAX_DIAGNOSTICS`, counted and not kept.
    pub more: usize,
}

type PResult<T> = Result<T, Box<Diagnostic>>;

/// What one turn of the loop in `expr` did.
enum Step {
    /// Nothing more belongs to the expression.
    Stop(Expr),
    /// A pipeline stage was added.
    Piped(Expr),
    /// Something else was added.
    Went(Expr),
}

/// A token that starts a line continues the previous expression only if it is one of these.
const CONTINUATION: &[&str] = &[
    "|>", ".", "&&", "||", "==", "!=", "<", "<=", ">", ">=", "+", "*", "/", "%", "catch",
    "implies", "with",
];
const COMPARISON: &[&str] = &["==", "!=", "<", "<=", ">", ">="];
const ARITHMETIC: &[&str] = &["+", "-", "*", "/", "%"];
const ASSIGN_OPS: &[&str] = &["=", "+=", "-=", "*=", "/="];
const DEFINITIONS: &[&str] = &["fn", "type", "law", "tool", "plan"];
const UNARY_BP: u8 = 9;

fn binding_power(text: &str) -> Option<u8> {
    Some(match text {
        "catch" => 1,
        "implies" => 2,
        "||" => 3,
        "&&" => 4,
        "==" | "!=" | "<" | "<=" | ">" | ">=" => 5,
        "|>" => 6,
        "+" | "-" => 7,
        "*" | "/" | "%" => 8,
        _ => return None,
    })
}

fn binary(text: &str) -> Binary {
    match text {
        "||" => Binary::Or,
        "&&" => Binary::And,
        "==" => Binary::Equal,
        "!=" => Binary::NotEqual,
        "<" => Binary::Less,
        "<=" => Binary::LessOrEqual,
        ">" => Binary::Greater,
        ">=" => Binary::GreaterOrEqual,
        "+" => Binary::Add,
        "-" => Binary::Subtract,
        "*" => Binary::Multiply,
        "/" => Binary::Divide,
        _ => Binary::Remainder,
    }
}

fn assignment(text: &str) -> Assignment {
    match text {
        "+=" => Assignment::Add,
        "-=" => Assignment::Subtract,
        "*=" => Assignment::Multiply,
        "/=" => Assignment::Divide,
        _ => Assignment::Replace,
    }
}

/// Parses a whole text. A lexical error ends it, as in the reference: the program is then empty.
pub fn parse(text: &str) -> Parsed {
    let lexed = lex(text);
    if !lexed.diagnostics.is_empty() {
        return Parsed {
            program: Program { items: Vec::new() },
            diagnostics: lexed.diagnostics,
            more: 0,
        };
    }
    let mut parser = Parser::new(text, lexed.tokens, 0);
    let items = parser.program(&lexed.comments);
    Parsed {
        program: Program { items },
        diagnostics: parser.diagnostics,
        more: parser.more,
    }
}

struct Parser<'a> {
    text: &'a str,
    toks: Vec<Token>,
    i: usize,
    /// Newlines are insignificant inside `( )` and `[ ]`.
    flat: Vec<bool>,
    /// Inside an argument that started with `.`.
    implicit: Vec<bool>,
    /// Inside a match guard.
    no_lambda: Vec<bool>,
    next_id: u32,
    depth: usize,
    /// How many of the levels in `depth` are links of a chain, for the message of T1002.
    links: usize,
    diagnostics: Vec<Diagnostic>,
    more: usize,
}

impl<'a> Parser<'a> {
    fn new(text: &'a str, toks: Vec<Token>, next_id: u32) -> Parser<'a> {
        Parser {
            text,
            toks,
            i: 0,
            flat: vec![false],
            implicit: vec![false],
            no_lambda: vec![false],
            next_id,
            depth: 0,
            links: 0,
            diagnostics: Vec::new(),
            more: 0,
        }
    }

    // --- token helpers ---------------------------------------------------------------------

    fn id(&mut self) -> NodeId {
        self.next_id += 1;
        NodeId(self.next_id)
    }

    fn peek(&self, k: usize) -> Token {
        self.toks[(self.i + k).min(self.toks.len() - 1)]
    }

    fn text_of(&self, tok: Token) -> &'a str {
        tok.text(self.text)
    }

    fn next(&mut self) -> Token {
        let tok = self.toks[self.i];
        if tok.kind != TokenKind::Eof {
            self.i += 1;
        }
        tok
    }

    fn at(&self, text: &str) -> bool {
        let tok = self.peek(0);
        matches!(tok.kind, TokenKind::Op | TokenKind::Kw) && self.text_of(tok) == text
    }

    fn start(&self) -> usize {
        self.peek(0).span.start
    }

    /// The end of the last token taken.
    fn end(&self) -> usize {
        if self.i == 0 {
            0
        } else {
            self.toks[self.i - 1].span.end
        }
    }

    fn span_from(&self, start: usize) -> Span {
        Span::new(start, self.end().max(start))
    }

    fn found(&self, tok: Token) -> String {
        if tok.kind == TokenKind::Eof {
            "end of input".to_string()
        } else {
            self.text_of(tok).to_string()
        }
    }

    fn fail_at<T>(&self, code: u16, tok: Token, expected: &str, message: String) -> PResult<T> {
        let found = format!("`{}`", self.found(tok));
        Err(Box::new(Diagnostic::error(
            Code(code),
            tok.span,
            found,
            expected,
            message,
        )))
    }

    fn fail<T>(&self, expected: &str, message: String) -> PResult<T> {
        self.fail_at(1001, self.peek(0), expected, message)
    }

    fn expect(&mut self, text: &str) -> PResult<Token> {
        if !self.at(text) {
            let found = self.found(self.peek(0));
            return self.fail(
                &format!("`{text}`"),
                format!("expected `{text}`, found `{found}`"),
            );
        }
        Ok(self.next())
    }

    fn expect_kind(&mut self, kind: TokenKind, what: &str) -> PResult<Token> {
        if self.peek(0).kind != kind {
            let found = self.found(self.peek(0));
            return self.fail(what, format!("expected {what}, found `{found}`"));
        }
        Ok(self.next())
    }

    fn name(&mut self, kind: TokenKind, what: &str) -> PResult<Name> {
        let tok = self.expect_kind(kind, what)?;
        Ok(self.name_of(tok))
    }

    fn name_of(&mut self, tok: Token) -> Name {
        Name {
            id: self.id(),
            span: tok.span,
            text: self.text_of(tok).to_string(),
        }
    }

    fn push(&mut self, flat: bool, implicit: bool) {
        self.flat.push(flat);
        self.implicit.push(implicit);
        self.no_lambda.push(false);
    }

    fn pop(&mut self) {
        self.flat.pop();
        self.implicit.pop();
        self.no_lambda.pop();
    }

    fn starts_new_line(&self, tok: Token) -> bool {
        tok.newline_before && !self.flat[self.flat.len() - 1]
    }

    fn statement_ends(&self) -> bool {
        let tok = self.peek(0);
        tok.kind == TokenKind::Eof || self.at(";") || self.at("}") || self.starts_new_line(tok)
    }

    fn separator(&mut self) -> PResult<()> {
        if self.at(";") {
            while self.at(";") {
                self.next();
            }
            return Ok(());
        }
        let tok = self.peek(0);
        if tok.kind == TokenKind::Eof || self.at("}") || self.starts_new_line(tok) {
            return Ok(());
        }
        let text = self.text_of(tok);
        self.fail(
            "a new line or `;`",
            format!("expected a new line or `;`, found `{text}`"),
        )
    }

    /// One more level of nesting, or T1002.
    fn enter(&mut self) -> PResult<()> {
        self.depth += 1;
        if self.depth > MAX_NESTING {
            let message = if self.links > 0 {
                format!(
                    "nesting deeper than the limit of {MAX_NESTING} levels, {} of them the links of \
                     a chain, each of which wraps what is before it; bind part of the chain with `let`",
                    self.links
                )
            } else {
                format!(
                    "nesting deeper than the limit of {MAX_NESTING} levels; lift the inner part into \
                     a binding or a function"
                )
            };
            return self.fail_at(1002, self.peek(0), "less nesting", message);
        }
        Ok(())
    }

    /// One more link of a chain, which wraps what was read before it (TRAMA-01 §11).
    fn enter_link(&mut self) -> PResult<()> {
        self.links += 1;
        self.enter()
    }

    fn report(&mut self, diagnostic: Diagnostic) {
        if self.diagnostics.len() < MAX_DIAGNOSTICS {
            self.diagnostics.push(diagnostic);
        } else {
            self.more += 1;
        }
    }

    // --- program and declarations ----------------------------------------------------------

    fn program(&mut self, comments: &[Comment]) -> Vec<Item> {
        while self.at(";") {
            self.next();
        }
        let mut items = Vec::new();
        while self.peek(0).kind != TokenKind::Eof {
            let first = self.i;
            let result = self.item().and_then(|item| {
                self.separator()?;
                Ok(item)
            });
            match result {
                Ok(mut item) => {
                    if !matches!(item.kind, ItemKind::Statement(_)) {
                        item.docs = self.docs_above(item.span.start, comments);
                    }
                    items.push(item);
                }
                Err(diagnostic) => {
                    self.report(*diagnostic);
                    (self.flat, self.implicit, self.no_lambda) =
                        (vec![false], vec![false], vec![false]);
                    (self.depth, self.links) = (0, 0);
                    let resume = self.resume_point(first);
                    let start = self.toks[first].span.start;
                    let end = self.toks[resume - 1].span.end;
                    self.i = resume;
                    items.push(Item {
                        id: self.id(),
                        span: Span::new(start, end),
                        docs: Vec::new(),
                        kind: ItemKind::Hole,
                    });
                }
            }
        }
        items
    }

    /// After a failed item: the next token that starts a line at column 1 and starts a
    /// definition, or the end of the text.
    fn resume_point(&self, first: usize) -> usize {
        let mut j = self.i.max(first + 1);
        while j < self.toks.len() - 1 {
            let tok = self.toks[j];
            let at_column_1 =
                tok.span.start == 0 || self.text.as_bytes()[tok.span.start - 1] == b'\n';
            if tok.kind == TokenKind::Kw && at_column_1 && DEFINITIONS.contains(&self.text_of(tok))
            {
                break;
            }
            j += 1;
        }
        j
    }

    /// The documentation comments on the lines directly above `start`, each alone on its line.
    fn docs_above(&self, start: usize, comments: &[Comment]) -> Vec<String> {
        let bytes = self.text.as_bytes();
        let line_start = |pos: usize| {
            bytes[..pos]
                .iter()
                .rposition(|&b| b == b'\n')
                .map_or(0, |p| p + 1)
        };
        let mut docs = Vec::new();
        let mut here = line_start(start);
        if !self.text[here..start].trim().is_empty() {
            return docs;
        }
        while here > 0 {
            let previous = line_start(here - 1);
            let line = &self.text[previous..here - 1];
            let indent = line.len() - line.trim_start().len();
            let Some(comment) = comments.iter().find(|c| c.span.start == previous + indent) else {
                break;
            };
            if !comment.doc {
                break;
            }
            docs.push(self.text[comment.span.start + 3..comment.span.end].to_string());
            here = previous;
        }
        docs.reverse();
        docs
    }

    fn item(&mut self) -> PResult<Item> {
        let tok = self.peek(0);
        let start = tok.span.start;
        let text = self.text_of(tok);
        if tok.kind == TokenKind::Hash || (tok.kind == TokenKind::Op && text == "@") {
            return self.fail(
                "a definition or a statement",
                "annotations (`@name`) are reserved and not part of v0.1".into(),
            );
        }
        let kind = if tok.kind == TokenKind::Kw && matches!(text, "fn" | "law" | "tool") {
            self.callable_decl(text)?
        } else if self.at("type") {
            ItemKind::Type(self.type_decl()?)
        } else if self.at("plan") {
            ItemKind::Plan(self.plan_decl()?)
        } else {
            ItemKind::Statement(self.statement()?)
        };
        Ok(Item {
            id: self.id(),
            span: self.span_from(start),
            docs: Vec::new(),
            kind,
        })
    }

    fn qname(&mut self) -> PResult<Vec<Name>> {
        let mut parts = vec![self.name(TokenKind::Name, "a name")?];
        while self.at(".")
            && self.peek(1).kind == TokenKind::Name
            && !self.starts_new_line(self.peek(0))
        {
            self.next();
            let tok = self.next();
            parts.push(self.name_of(tok));
        }
        Ok(parts)
    }

    fn callable_decl(&mut self, keyword: &str) -> PResult<ItemKind> {
        self.next();
        let path = self.qname()?;
        self.expect("(")?;
        let params = self.params()?;
        self.expect(")")?;
        let mut callable = Callable {
            path,
            params,
            result: None,
            effects: None,
            body: None,
        };
        if keyword == "tool" {
            self.expect("->")?;
            callable.result = Some(self.type_()?);
            callable.effects = Some(self.effects()?);
            return Ok(ItemKind::Tool(callable));
        }
        if keyword == "fn" {
            if !self.at("->") {
                let found = self.found(self.peek(0));
                return self.fail_at(
                    1016,
                    self.peek(0),
                    "`-> Type`",
                    format!(
                        "a `fn` needs its return type after the parameters, found `{found}`: write \
                         `-> Type`, or `-> ()` when it returns nothing"
                    ),
                );
            }
            self.next();
            callable.result = Some(self.type_()?);
            if self.at("!") {
                callable.effects = Some(self.effects()?);
            }
        }
        if keyword == "law" && self.at("->") {
            return self.fail(
                "`=` or a block",
                "a `law` has no return type: it is a `Bool`; remove `-> ...`".into(),
            );
        }
        if self.at("=") {
            self.next();
            callable.body = Some(Body::Expression(self.expr(0)?));
        } else if self.at("{") {
            callable.body = Some(Body::Block(self.block()?));
        } else {
            return self.fail(
                "`=` or a block",
                format!("expected `=` or a block after the `{keyword}` header"),
            );
        }
        Ok(if keyword == "fn" {
            ItemKind::Function(callable)
        } else {
            ItemKind::Law(callable)
        })
    }

    fn params(&mut self) -> PResult<Vec<Param>> {
        self.push(true, false);
        let mut params = Vec::new();
        while !self.at(")") {
            let start = self.start();
            let name = self.name(TokenKind::Name, "a parameter name")?;
            self.expect(":")?;
            let ty = self.type_()?;
            params.push(Param {
                id: self.id(),
                span: self.span_from(start),
                name,
                ty,
            });
            if self.at(",") {
                self.next();
            } else {
                break;
            }
        }
        self.pop();
        Ok(params)
    }

    fn effects(&mut self) -> PResult<EffectRow> {
        let start = self.start();
        self.expect("!")?;
        self.expect("{")?;
        self.push(true, false);
        let mut effects = Vec::new();
        while !self.at("}") {
            let begin = self.start();
            let kind = if self.at("fail") {
                self.next();
                EffectKind::Failure(self.type_()?)
            } else {
                EffectKind::Capability(self.qname()?)
            };
            effects.push(Effect {
                id: self.id(),
                span: self.span_from(begin),
                kind,
            });
            if self.at(",") {
                self.next();
            } else {
                break;
            }
        }
        self.pop();
        self.expect("}")?;
        Ok(EffectRow {
            id: self.id(),
            span: self.span_from(start),
            effects,
        })
    }

    fn type_(&mut self) -> PResult<Type> {
        self.enter()?;
        let result = self.type_inner();
        self.depth -= 1;
        result
    }

    fn type_inner(&mut self) -> PResult<Type> {
        let tok = self.peek(0);
        let start = tok.span.start;
        let kind = if self.at("(") {
            self.next();
            self.push(true, false);
            let mut items = Vec::new();
            while !self.at(")") {
                items.push(self.type_()?);
                if self.at(",") {
                    self.next();
                } else {
                    break;
                }
            }
            self.pop();
            self.expect(")")?;
            if self.at("->") {
                self.next();
                let result = Box::new(self.type_()?);
                let effects = if self.at("!") && self.text_of(self.peek(1)) == "{" {
                    Some(self.effects()?)
                } else {
                    None
                };
                TypeKind::Function {
                    params: items,
                    result,
                    effects,
                }
            } else if items.len() == 1 {
                return self.fail_at(
                    1001,
                    tok,
                    "`->` or a second item",
                    "a parenthesised type needs `->` (function) or at least two items (tuple)"
                        .into(),
                );
            } else {
                TypeKind::Tuple(items)
            }
        } else if self.at("[") {
            self.next();
            self.push(true, false);
            let item = self.type_()?;
            self.pop();
            self.expect("]")?;
            TypeKind::List(Box::new(item))
        } else if tok.kind == TokenKind::Name {
            self.next();
            let mut names = vec![self.name_of(tok)];
            let mut named = None;
            while self.at(".") && matches!(self.peek(1).kind, TokenKind::Name | TokenKind::TypeName)
            {
                self.next();
                let last = self.next();
                if last.kind == TokenKind::TypeName {
                    let name = self.name_of(last);
                    let args = self.type_args()?;
                    named = Some(TypeKind::Named {
                        namespaces: std::mem::take(&mut names),
                        name,
                        args,
                    });
                    break;
                }
                names.push(self.name_of(last));
            }
            named.unwrap_or(TypeKind::Variable(names))
        } else {
            let tok = self.expect_kind(TokenKind::TypeName, "a type")?;
            let name = self.name_of(tok);
            let args = self.type_args()?;
            TypeKind::Named {
                namespaces: Vec::new(),
                name,
                args,
            }
        };
        Ok(Type {
            id: self.id(),
            span: self.span_from(start),
            kind,
        })
    }

    fn type_args(&mut self) -> PResult<Vec<Type>> {
        let mut args = Vec::new();
        if self.at("[") && !self.starts_new_line(self.peek(0)) {
            self.next();
            self.push(true, false);
            loop {
                args.push(self.type_()?);
                if self.at(",") {
                    self.next();
                } else {
                    break;
                }
            }
            self.pop();
            self.expect("]")?;
        }
        Ok(args)
    }

    fn type_decl(&mut self) -> PResult<TypeDefinition> {
        self.next();
        let mut namespaces = Vec::new();
        while self.peek(0).kind == TokenKind::Name && self.text_of(self.peek(1)) == "." {
            let tok = self.next();
            namespaces.push(self.name_of(tok));
            self.next();
        }
        let name = self.name(TokenKind::TypeName, "a type name")?;
        let mut params = Vec::new();
        if self.at("[") {
            self.next();
            self.push(true, false);
            loop {
                params.push(self.name(TokenKind::Name, "a type variable")?);
                if self.at(",") {
                    self.next();
                } else {
                    break;
                }
            }
            self.pop();
            self.expect("]")?;
        }
        let mut definition = |body| TypeDefinition {
            namespaces: std::mem::take(&mut namespaces),
            name: name.clone(),
            params: std::mem::take(&mut params),
            body,
        };
        if self.at("(") {
            self.next();
            let fields = self.fields()?;
            self.expect(")")?;
            return Ok(definition(TypeBody::Record(fields)));
        }
        self.expect("=")?;
        if self.at("distinct") {
            self.next();
            return Ok(definition(TypeBody::Distinct(self.type_()?)));
        }
        if self.at("|") {
            return Ok(definition(TypeBody::Sum(self.sum_type()?)));
        }
        // Two tokens decide, and no position is saved (TRAMA-01 §11): a type name followed by `|`,
        // or by `(` on its line, starts a sum; anything else is an alias.
        let (first, second) = (self.peek(0), self.peek(1));
        let second_text = self.text_of(second);
        if first.kind == TokenKind::TypeName
            && second.kind == TokenKind::Op
            && (second_text == "|" || (second_text == "(" && !self.starts_new_line(second)))
        {
            return Ok(definition(TypeBody::Sum(self.sum_type()?)));
        }
        let alias = self.type_()?;
        if self.at("|") {
            return self.fail(
                "a variant name",
                "a variant of a sum is a type name, with its fields in `( )`, and what is before this \
                 `|` is a type: give it a variant, as in `| V(Map[Str, Int])`"
                    .into(),
            );
        }
        if !self.statement_ends() {
            let found = self.found(self.peek(0));
            return self.fail(
                "the end of the definition",
                format!(
                    "an alias ends after its type, and `{found}` follows it: a sum separates its \
                     variants with `|`, as in `type T = A | B`"
                ),
            );
        }
        Ok(definition(TypeBody::Alias(alias)))
    }

    fn fields(&mut self) -> PResult<Vec<Field>> {
        self.push(true, false);
        let mut fields = Vec::new();
        while !self.at(")") {
            let start = self.start();
            let name = self.name(TokenKind::Name, "a field name")?;
            self.expect(":")?;
            let ty = self.type_()?;
            fields.push(Field {
                id: self.id(),
                span: self.span_from(start),
                name,
                ty,
            });
            if self.at(",") {
                self.next();
            } else {
                break;
            }
        }
        self.pop();
        Ok(fields)
    }

    fn sum_type(&mut self) -> PResult<Vec<Variant>> {
        let mut bars = 0;
        if self.at("|") {
            self.next();
            bars += 1;
        }
        let mut variants = vec![self.variant()?];
        while self.at("|") {
            self.next();
            bars += 1;
            variants.push(self.variant()?);
        }
        if bars == 0 {
            return self.fail(
                "`|`",
                "a sum type with one variant needs a leading `|`".into(),
            );
        }
        Ok(variants)
    }

    fn variant(&mut self) -> PResult<Variant> {
        let start = self.start();
        let name = self.name(TokenKind::TypeName, "a variant name")?;
        let mut payload = Payload::None;
        if self.at("(") && !self.starts_new_line(self.peek(0)) {
            self.next();
            if self.peek(0).kind == TokenKind::Name && self.text_of(self.peek(1)) == ":" {
                payload = Payload::Fields(self.fields()?);
            } else {
                self.push(true, false);
                let mut types = Vec::new();
                while !self.at(")") {
                    types.push(self.type_()?);
                    if self.at(",") {
                        self.next();
                    } else {
                        break;
                    }
                }
                self.pop();
                payload = Payload::Positional(types);
            }
            self.expect(")")?;
        }
        Ok(Variant {
            id: self.id(),
            span: self.span_from(start),
            name,
            payload,
        })
    }

    fn plan_decl(&mut self) -> PResult<Plan> {
        self.next();
        let path = self.qname()?;
        self.expect("{")?;
        self.push(false, false);
        let mut entries = Vec::new();
        while !self.at("}") {
            let start = self.start();
            let mut targets = Vec::new();
            loop {
                let begin = self.start();
                let name = self.name(TokenKind::Name, "a plan target")?;
                let mut occurrence = None;
                if self.at("#") {
                    self.next();
                    let tok = self.expect_kind(TokenKind::Int, "an occurrence number")?;
                    occurrence = Some(self.text_of(tok).to_string());
                }
                targets.push(PlanTarget {
                    id: self.id(),
                    span: self.span_from(begin),
                    name,
                    occurrence,
                });
                if self.at(",") {
                    self.next();
                } else {
                    break;
                }
            }
            self.expect(":")?;
            let mut directives = vec![self.directive()?];
            while self.peek(0).kind == TokenKind::Name && !self.starts_new_line(self.peek(0)) {
                directives.push(self.directive()?);
            }
            entries.push(PlanEntry {
                id: self.id(),
                span: self.span_from(start),
                targets,
                directives,
            });
            self.separator()?;
        }
        self.pop();
        self.expect("}")?;
        Ok(Plan { path, entries })
    }

    /// A directive's name and its arguments; the reference reads the name where it calls
    /// `directive_args`.
    fn directive(&mut self) -> PResult<Directive> {
        let start = self.start();
        let name = self.name(TokenKind::Name, "a plan directive")?;
        let args = self.directive_args()?;
        Ok(Directive {
            id: self.id(),
            span: self.span_from(start),
            name,
            args,
        })
    }

    fn directive_args(&mut self) -> PResult<Option<Vec<Argument>>> {
        if self.at("(") && !self.starts_new_line(self.peek(0)) {
            self.next();
            return Ok(Some(self.arguments(")")?));
        }
        Ok(None)
    }

    // --- statements ------------------------------------------------------------------------

    fn block(&mut self) -> PResult<Block> {
        let start = self.start();
        self.expect("{")?;
        self.push(false, false);
        while self.at(";") {
            self.next();
        }
        let mut statements = Vec::new();
        while !self.at("}") {
            if self.peek(0).kind == TokenKind::Eof {
                return self.fail("`}`", "unclosed block".into());
            }
            statements.push(self.statement()?);
            self.separator()?;
        }
        self.pop();
        self.expect("}")?;
        Ok(Block {
            id: self.id(),
            span: self.span_from(start),
            statements,
        })
    }

    fn statement(&mut self) -> PResult<Statement> {
        let tok = self.peek(0);
        let kind = if self.at("let") {
            self.binding_statement(false)?
        } else if self.at("var") {
            self.binding_statement(true)?
        } else if self.at("for") || self.at("while") {
            self.loop_statement()?
        } else if self.at("return") {
            self.next();
            if self.statement_ends() {
                StatementKind::Return(None)
            } else {
                StatementKind::Return(Some(self.expr(0)?))
            }
        } else if self.at("break") {
            self.next();
            StatementKind::Break
        } else if self.at("continue") {
            self.next();
            StatementKind::Continue
        } else {
            self.expression_statement(tok)?
        };
        Ok(Statement {
            id: self.id(),
            span: self.span_from(tok.span.start),
            kind,
        })
    }

    /// `let` and `var`. Each kind of statement is a function of its own, for the reason `suffix`
    /// gives.
    #[inline(never)]
    fn binding_statement(&mut self, mutable: bool) -> PResult<StatementKind> {
        self.next();
        let pattern = if mutable {
            let name = self.name(TokenKind::Name, "a variable name")?;
            Pattern {
                id: self.id(),
                span: name.span,
                kind: PatternKind::Binding(name.text),
            }
        } else {
            self.pattern()?
        };
        self.expect("=")?;
        Ok(StatementKind::Binding {
            mutable,
            pattern,
            value: self.expr(0)?,
        })
    }

    #[inline(never)]
    fn loop_statement(&mut self) -> PResult<StatementKind> {
        let keyword = self.next();
        if self.text_of(keyword) == "for" {
            let pattern = self.pattern()?;
            self.expect("in")?;
            let iterable = self.expr(0)?;
            return Ok(StatementKind::For {
                pattern,
                iterable,
                body: self.block()?,
            });
        }
        let condition = self.expr(0)?;
        Ok(StatementKind::While {
            condition,
            body: self.block()?,
        })
    }

    #[inline(never)]
    fn expression_statement(&mut self, tok: Token) -> PResult<StatementKind> {
        let target = self.expr(0)?;
        let nxt = self.peek(0);
        let op = self.text_of(nxt);
        if !(nxt.kind == TokenKind::Op && ASSIGN_OPS.contains(&op) && !self.starts_new_line(nxt)) {
            return Ok(StatementKind::Expression(target));
        }
        let destructures =
            matches!(bare(&target).kind, ExprKind::Tuple(_)) && is_parameter(&target);
        if destructures && op != "=" {
            return self.fail_at(
                1001,
                tok,
                "`=`",
                "a tuple can only be bound with `=`".into(),
            );
        }
        if !destructures && !is_place(&target) {
            return self.fail_at(
                1001,
                tok,
                "a name, a field, an index or a tuple of names",
                "the left side of `=` must be a name, a field, an index or a tuple of names".into(),
            );
        }
        self.next();
        Ok(StatementKind::Assignment {
            target,
            operator: assignment(op),
            value: self.expr(0)?,
        })
    }

    // --- expressions -----------------------------------------------------------------------

    fn expr(&mut self, min_bp: u8) -> PResult<Expr> {
        self.enter()?;
        let result = self.expr_inner(min_bp);
        self.depth -= 1;
        result
    }

    fn expr_inner(&mut self, min_bp: u8) -> PResult<Expr> {
        let start = self.start();
        let marked = self.at("try");
        if marked {
            if min_bp != 0 {
                return self.fail(
                    "an operand",
                    "`try` must start the expression; put the operand in parentheses".into(),
                );
            }
            self.next();
        }
        let left = self.prefix()?;
        let (depth, links) = (self.depth, self.links);
        let chained = self.chain(left, min_bp);
        (self.depth, self.links) = (depth, links);
        let mut left = chained?;
        if marked {
            left = self.node(start, ExprKind::Try(Box::new(left)));
        }
        Ok(left)
    }

    /// The reference's loop in `expr`: what follows `left`. Each link wraps the tree built so far,
    /// so each counts one level of nesting, or a long chain would build a tree deeper than the
    /// limit; the caller restores the depth.
    fn chain(&mut self, mut left: Expr, min_bp: u8) -> PResult<Expr> {
        let mut after_pipe = false;
        loop {
            match self.suffix(left, min_bp, after_pipe)? {
                Step::Stop(done) => return Ok(done),
                Step::Piped(next) => {
                    left = next;
                    after_pipe = true;
                }
                Step::Went(next) => {
                    left = next;
                    after_pipe = false;
                }
            }
            self.enter_link()?;
        }
    }

    /// One turn of the reference's loop in `expr`: what follows `left`, if anything does. Each case
    /// is a function of its own, so that a deep expression keeps only the case it is in on the
    /// stack (T-003: the nesting limit must fit in the stack of a test thread, in a debug build).
    fn suffix(&mut self, left: Expr, min_bp: u8, after_pipe: bool) -> PResult<Step> {
        let tok = self.peek(0);
        if tok.kind == TokenKind::Eof {
            return Ok(Step::Stop(left));
        }
        let text = self.text_of(tok);
        if self.starts_new_line(tok) && !CONTINUATION.contains(&text) {
            return Ok(Step::Stop(left));
        }
        let op = tok.kind == TokenKind::Op;
        if after_pipe
            && ((op && matches!(text, "(" | "[" | "."))
                || (tok.kind == TokenKind::Kw && text == "with"))
        {
            return Err(Box::new(self.after_stage(&left, tok, text)));
        }
        if op && text == "(" {
            return self.call_suffix(left).map(Step::Went);
        }
        if op && text == "[" {
            return self.index_suffix(left).map(Step::Went);
        }
        if op && text == "." {
            return self.member_suffix(left).map(Step::Went);
        }
        if tok.kind == TokenKind::Kw && text == "with" {
            return self.with_suffix(left, tok).map(Step::Went);
        }
        match binding_power(text) {
            Some(power) if matches!(tok.kind, TokenKind::Op | TokenKind::Kw) => {
                if power < min_bp {
                    return Ok(Step::Stop(left));
                }
                if after_pipe && ARITHMETIC.contains(&text) {
                    return self.fail_at(
                        1012,
                        tok,
                        "parentheses around the pipeline",
                        "arithmetic after a pipeline stage needs parentheses".into(),
                    );
                }
                self.next();
                if text == "|>" {
                    return self.pipe_suffix(left).map(Step::Piped);
                }
                self.infix(left, text, power).map(Step::Went)
            }
            _ => Ok(Step::Stop(left)),
        }
    }

    /// T1021: a call, an index, a field or `with` right after a pipeline stage, which a reader
    /// takes as part of the stage. The fix puts the pipeline in parentheses.
    #[inline(never)]
    fn after_stage(&self, pipeline: &Expr, tok: Token, text: &str) -> Diagnostic {
        let example = match text {
            "(" => "(c)",
            "[" => "[0]",
            "." => ".len()",
            _ => " with (c: d)",
        };
        let mut diagnostic = Diagnostic::error(
            Code(1021),
            tok.span,
            format!("`{text}`"),
            "parentheses around the pipeline",
            format!(
                "`{text}` after a pipeline stage would apply to the whole pipeline, not to the stage: \
                 put the pipeline in parentheses, as in `(a |> f(b)){example}`"
            ),
        );
        let written = &self.text[pipeline.span.start..pipeline.span.end];
        diagnostic.fix = Some(Fix {
            span: pipeline.span,
            replacement: format!("({written})"),
            title: format!("write `({written})`"),
            applicability: Applicability::MaybeIncorrect,
        });
        diagnostic
    }

    #[inline(never)]
    fn call_suffix(&mut self, left: Expr) -> PResult<Expr> {
        self.next();
        let args = self.arguments(")")?;
        Ok(self.node(
            left.span.start,
            ExprKind::Call {
                callee: Box::new(left),
                args,
            },
        ))
    }

    #[inline(never)]
    fn index_suffix(&mut self, left: Expr) -> PResult<Expr> {
        self.next();
        self.push(true, false);
        let index = self.expr(0)?;
        self.pop();
        self.expect("]")?;
        Ok(self.node(
            left.span.start,
            ExprKind::Index {
                subject: Box::new(left),
                index: Box::new(index),
            },
        ))
    }

    #[inline(never)]
    fn member_suffix(&mut self, left: Expr) -> PResult<Expr> {
        self.next();
        let member = self.peek(0);
        let member = match member.kind {
            TokenKind::Name | TokenKind::TypeName => {
                Member::Field(self.text_of(member).to_string())
            }
            TokenKind::Int => Member::Position(self.text_of(member).to_string()),
            _ => {
                return self.fail(
                    "a field name or a tuple index",
                    "expected a field name or a tuple index after `.`".into(),
                );
            }
        };
        self.next();
        Ok(self.node(
            left.span.start,
            ExprKind::Member {
                subject: Box::new(left),
                member,
            },
        ))
    }

    #[inline(never)]
    fn with_suffix(&mut self, left: Expr, tok: Token) -> PResult<Expr> {
        self.next();
        self.expect("(")?;
        let fields = self.arguments(")")?;
        if fields.is_empty() || fields.iter().any(|f| f.label.is_none()) {
            return self.fail_at(
                1001,
                tok,
                "named fields",
                "`with` takes named fields: `value with (field: expr)`".into(),
            );
        }
        Ok(self.node(
            left.span.start,
            ExprKind::With {
                subject: Box::new(left),
                fields,
            },
        ))
    }

    #[inline(never)]
    fn pipe_suffix(&mut self, left: Expr) -> PResult<Expr> {
        let stage = self.pipe_stage()?;
        Ok(self.node(
            left.span.start,
            ExprKind::Pipeline {
                subject: Box::new(left),
                stage,
            },
        ))
    }

    /// An infix operator other than `|>`, already taken, and its right side.
    #[inline(never)]
    fn infix(&mut self, left: Expr, text: &str, power: u8) -> PResult<Expr> {
        let start = left.span.start;
        if text == "catch" {
            let arms = self.arms()?;
            return Ok(self.node(
                start,
                ExprKind::Catch {
                    subject: Box::new(left),
                    arms,
                },
            ));
        }
        if text == "implies" {
            let conclusion = self.expr(power)?;
            return Ok(self.node(
                start,
                ExprKind::Implies {
                    premise: Box::new(left),
                    conclusion: Box::new(conclusion),
                },
            ));
        }
        let right = self.expr(power + 1)?;
        let node = self.node(
            start,
            ExprKind::Binary {
                operator: binary(text),
                left: Box::new(left),
                right: Box::new(right),
            },
        );
        if COMPARISON.contains(&text) {
            let follow = self.peek(0);
            let follow_text = self.text_of(follow);
            if COMPARISON.contains(&follow_text)
                && follow.kind == TokenKind::Op
                && !(self.starts_new_line(follow) && !CONTINUATION.contains(&follow_text))
            {
                return self.fail_at(
                    1011,
                    follow,
                    "`&&` between the comparisons",
                    "comparisons do not chain; combine them with `&&`".into(),
                );
            }
        }
        Ok(node)
    }

    fn node(&mut self, start: usize, kind: ExprKind) -> Expr {
        Expr {
            id: self.id(),
            span: self.span_from(start),
            kind,
        }
    }

    fn pipe_stage(&mut self) -> PResult<Stage> {
        let tok = self.peek(0);
        let start = tok.span.start;
        if tok.kind == TokenKind::Hole {
            self.next();
            let label = hole_label(self.text_of(tok));
            return Ok(Stage {
                id: self.id(),
                span: self.span_from(start),
                kind: StageKind::Hole(label),
            });
        }
        if !matches!(tok.kind, TokenKind::Name | TokenKind::TypeName) {
            return self.fail(
                "a function call",
                "the right side of `|>` must be a function call".into(),
            );
        }
        self.next();
        let mut path = vec![self.name_of(tok)];
        // A qualified name stays on its line, as in `qname`.
        while self.at(".")
            && matches!(self.peek(1).kind, TokenKind::Name | TokenKind::TypeName)
            && !self.starts_new_line(self.peek(0))
        {
            self.next();
            let part = self.next();
            path.push(self.name_of(part));
        }
        let mut args = None;
        if self.at("(") && !self.starts_new_line(self.peek(0)) {
            self.next();
            args = Some(self.arguments(")")?);
        }
        Ok(Stage {
            id: self.id(),
            span: self.span_from(start),
            kind: StageKind::Call { path, args },
        })
    }

    fn arguments(&mut self, close: &str) -> PResult<Vec<Argument>> {
        self.push(true, false);
        let mut out = Vec::new();
        while !self.at(close) {
            let start = self.start();
            let mut label = None;
            if self.peek(0).kind == TokenKind::Name
                && self.text_of(self.peek(1)) == ":"
                && self.peek(1).kind == TokenKind::Op
            {
                let tok = self.next();
                label = Some(self.name_of(tok));
                self.next();
            }
            let implicit = self.at(".");
            let value = if implicit {
                let last = self.implicit.len() - 1;
                self.implicit[last] = true;
                let value = self.expr(0);
                self.implicit[last] = false;
                value?
            } else {
                self.expr(0)?
            };
            out.push(Argument {
                id: self.id(),
                span: self.span_from(start),
                label,
                implicit,
                value,
            });
            if self.at(",") {
                self.next();
            } else {
                break;
            }
        }
        self.pop();
        self.expect(close)?;
        Ok(out)
    }

    fn prefix(&mut self) -> PResult<Expr> {
        let tok = self.peek(0);
        match tok.kind {
            TokenKind::Name => self.prefix_name(tok),
            TokenKind::Kw => self.prefix_keyword(tok),
            TokenKind::Op if self.text_of(tok) == "(" => self.parenthesised(),
            TokenKind::Op if self.text_of(tok) == "[" => self.list_or_map(),
            TokenKind::Op if self.text_of(tok) == "{" => self.block_expr(),
            TokenKind::Op => self.prefix_operator(tok),
            TokenKind::Hash | TokenKind::Eof => self.expected_expression(),
            _ => self.prefix_literal(tok),
        }
    }

    #[inline(never)]
    fn prefix_name(&mut self, tok: Token) -> PResult<Expr> {
        let lambda = self.peek(1);
        if self.text_of(lambda) == "=>"
            && lambda.kind == TokenKind::Op
            && !self.no_lambda[self.no_lambda.len() - 1]
        {
            self.next();
            self.next();
            let name = self.name_of(tok);
            let body = self.expr(0)?;
            return Ok(self.node(
                tok.span.start,
                ExprKind::Lambda {
                    params: LambdaParams::Single(name),
                    body: Box::new(body),
                },
            ));
        }
        self.next();
        let kind = ExprKind::Reference(self.text_of(tok).to_string());
        Ok(self.node(tok.span.start, kind))
    }

    /// A literal, a constructor or a hole.
    #[inline(never)]
    fn prefix_literal(&mut self, tok: Token) -> PResult<Expr> {
        self.next();
        let text = self.text_of(tok);
        let kind = match tok.kind {
            TokenKind::Int => ExprKind::Literal(Literal::Integer(text.to_string())),
            TokenKind::Float => ExprKind::Literal(Literal::Decimal(text.to_string())),
            TokenKind::Duration => ExprKind::Literal(Literal::Duration(text.to_string())),
            TokenKind::String => ExprKind::Literal(Literal::Text(self.interpolations(tok)?)),
            TokenKind::TypeName => ExprKind::Constructor(text.to_string()),
            _ => ExprKind::Hole(hole_label(text)),
        };
        Ok(self.node(tok.span.start, kind))
    }

    #[inline(never)]
    fn prefix_keyword(&mut self, tok: Token) -> PResult<Expr> {
        let start = tok.span.start;
        let text = self.text_of(tok);
        let kind = match text {
            "true" | "false" => {
                self.next();
                ExprKind::Literal(Literal::Boolean(text == "true"))
            }
            "if" => return self.if_expr(),
            "match" => {
                self.next();
                let subject = self.expr(0)?;
                let arms = self.arms()?;
                ExprKind::Match {
                    subject: Box::new(subject),
                    arms,
                }
            }
            "fail" => {
                self.next();
                ExprKind::Fail(Box::new(self.expr(UNARY_BP)?))
            }
            _ => {
                return self.fail(
                    "an expression",
                    format!("`{text}` cannot start an expression"),
                );
            }
        };
        Ok(self.node(start, kind))
    }

    fn block_expr(&mut self) -> PResult<Expr> {
        let block = self.block()?;
        Ok(self.node(block.span.start, ExprKind::Block(block)))
    }

    #[inline(never)]
    fn prefix_operator(&mut self, tok: Token) -> PResult<Expr> {
        let start = tok.span.start;
        let kind = match self.text_of(tok) {
            "-" | "!" => {
                self.next();
                let operator = if self.text_of(tok) == "-" {
                    Unary::Negate
                } else {
                    Unary::Not
                };
                ExprKind::Unary {
                    operator,
                    operand: Box::new(self.expr(UNARY_BP)?),
                }
            }
            "." => {
                if !self.implicit[self.implicit.len() - 1] {
                    return self.fail_at(
                        1020,
                        tok,
                        "a value before the `.`",
                        "a leading `.` is only valid at the start of a call argument".into(),
                    );
                }
                self.next();
                let member = self.peek(0);
                let member = match member.kind {
                    TokenKind::Name => Member::Field(self.text_of(member).to_string()),
                    TokenKind::Int => Member::Position(self.text_of(member).to_string()),
                    _ => {
                        return self.fail(
                            "a field name or a tuple index",
                            "expected a field name or a tuple index after `.`".into(),
                        );
                    }
                };
                self.next();
                ExprKind::LeadingMember(member)
            }
            _ => return self.expected_expression(),
        };
        Ok(self.node(start, kind))
    }

    fn expected_expression<T>(&self) -> PResult<T> {
        let found = self.found(self.peek(0));
        self.fail(
            "an expression",
            format!("expected an expression, found `{found}`"),
        )
    }

    fn parenthesised(&mut self) -> PResult<Expr> {
        let opening = self.next();
        let start = opening.span.start;
        let implicit = self.implicit[self.implicit.len() - 1];
        self.push(true, implicit);
        let mut items = Vec::new();
        let mut comma = None;
        while !self.at(")") {
            items.push(self.expr(0)?);
            comma = None;
            if self.at(",") {
                comma = Some(self.next());
            } else {
                break;
            }
        }
        self.pop();
        self.expect(")")?;
        if self.at("=>") && !self.no_lambda[self.no_lambda.len() - 1] {
            let params: Option<Vec<LambdaParam>> = items.iter().map(lambda_param).collect();
            let Some(params) = params else {
                return self.fail_at(
                    1001,
                    opening,
                    "names or tuples of names",
                    "lambda parameters must be names or tuples of names".into(),
                );
            };
            self.next();
            let body = self.expr(0)?;
            return Ok(self.node(
                start,
                ExprKind::Lambda {
                    params: LambdaParams::List(params),
                    body: Box::new(body),
                },
            ));
        }
        if let (1, Some(comma)) = (items.len(), comma) {
            let mut diagnostic = Diagnostic::error(
                Code(1022),
                comma.span,
                "`,`",
                "`)` or a second item",
                "`(a,)` is not a tuple: TRAMA has no tuple of one, where Python and Rust read one; \
                 remove the comma",
            );
            diagnostic.fix = Some(Fix {
                span: comma.span,
                replacement: String::new(),
                title: "remove the comma".into(),
                applicability: Applicability::MaybeIncorrect,
            });
            return Err(Box::new(diagnostic));
        }
        let kind = if items.len() == 1 {
            ExprKind::Parenthesised(Box::new(items.pop().expect("one item")))
        } else {
            ExprKind::Tuple(items)
        };
        Ok(self.node(start, kind))
    }

    fn list_or_map(&mut self) -> PResult<Expr> {
        let start = self.next().span.start;
        self.push(true, false);
        let mut list = Vec::new();
        let mut map = Vec::new();
        let mut is_map = false;
        if self.at(":") {
            self.next(); // [:] is the empty map
            is_map = true;
        } else if !self.at("]") {
            let first = self.expr(0)?;
            is_map = self.at(":");
            if is_map {
                self.next();
                map.push((first, self.expr(0)?));
            } else {
                list.push(first);
            }
            while self.at(",") {
                self.next();
                if self.at("]") {
                    break;
                }
                let item = self.expr(0)?;
                if is_map {
                    self.expect(":")?;
                    map.push((item, self.expr(0)?));
                } else {
                    list.push(item);
                }
            }
        }
        self.pop();
        self.expect("]")?;
        let kind = if is_map {
            ExprKind::Map(map)
        } else {
            ExprKind::List(list)
        };
        Ok(self.node(start, kind))
    }

    fn if_expr(&mut self) -> PResult<Expr> {
        let start = self.next().span.start;
        let condition = self.expr(0)?;
        let then = self.block()?;
        let mut otherwise = None;
        if self.at("else") {
            self.next();
            otherwise = Some(if self.at("if") {
                // A link of a chain, counted as `chain` counts one.
                self.enter_link()?;
                let inner = self.if_expr();
                self.depth -= 1;
                self.links -= 1;
                Otherwise::If(Box::new(inner?))
            } else {
                Otherwise::Block(self.block()?)
            });
        }
        Ok(self.node(
            start,
            ExprKind::If {
                condition: Box::new(condition),
                then,
                otherwise,
            },
        ))
    }

    fn arms(&mut self) -> PResult<Vec<Arm>> {
        self.expect("{")?;
        self.push(false, false);
        let mut arms = Vec::new();
        while !self.at("}") {
            if self.peek(0).kind == TokenKind::Eof {
                return self.fail("`}`", "unclosed arms".into());
            }
            let start = self.start();
            let pattern = self.pattern()?;
            let mut guard = None;
            if self.at("if") {
                self.next();
                let last = self.no_lambda.len() - 1;
                self.no_lambda[last] = true;
                let condition = self.expr(0);
                self.no_lambda[last] = false;
                guard = Some(condition?);
            }
            self.expect("=>")?;
            let body = self.expr(0)?;
            arms.push(Arm {
                id: self.id(),
                span: self.span_from(start),
                pattern,
                guard,
                body,
            });
            self.separator()?;
        }
        self.pop();
        if arms.is_empty() {
            return self.fail("an arm", "at least one arm is required".into());
        }
        self.expect("}")?;
        Ok(arms)
    }

    fn pattern(&mut self) -> PResult<Pattern> {
        self.enter()?;
        let result = self.pattern_inner();
        self.depth -= 1;
        result
    }

    fn pattern_inner(&mut self) -> PResult<Pattern> {
        let tok = self.peek(0);
        let start = tok.span.start;
        let kind = match tok.kind {
            TokenKind::Name => {
                self.next();
                PatternKind::Binding(self.text_of(tok).to_string())
            }
            TokenKind::Int | TokenKind::Float | TokenKind::Duration | TokenKind::String => {
                self.next();
                if tok.kind == TokenKind::String {
                    self.pattern_string(tok)?;
                }
                PatternKind::Literal {
                    negative: false,
                    value: self.literal_of(tok),
                }
            }
            _ if self.at("true") || self.at("false") => {
                self.next();
                PatternKind::Literal {
                    negative: false,
                    value: Literal::Boolean(self.text_of(tok) == "true"),
                }
            }
            _ if self.at("-")
                && matches!(
                    self.peek(1).kind,
                    TokenKind::Int | TokenKind::Float | TokenKind::Duration
                ) =>
            {
                self.next();
                let number = self.next();
                PatternKind::Literal {
                    negative: true,
                    value: self.literal_of(number),
                }
            }
            TokenKind::TypeName => {
                self.next();
                let mut path = vec![self.name_of(tok)];
                if self.at(".") && self.peek(1).kind == TokenKind::TypeName {
                    self.next();
                    let part = self.next();
                    path.push(self.name_of(part));
                }
                let mut fields = None;
                if self.at("(") && !self.starts_new_line(self.peek(0)) {
                    self.next();
                    self.push(true, false);
                    let mut list = Vec::new();
                    while !self.at(")") {
                        let begin = self.start();
                        let mut label = None;
                        if self.peek(0).kind == TokenKind::Name && self.text_of(self.peek(1)) == ":"
                        {
                            let name = self.next();
                            label = Some(self.name_of(name));
                            self.next();
                        }
                        let pattern = self.pattern()?;
                        list.push(FieldPattern {
                            id: self.id(),
                            span: self.span_from(begin),
                            label,
                            pattern,
                        });
                        if self.at(",") {
                            self.next();
                        } else {
                            break;
                        }
                    }
                    self.pop();
                    self.expect(")")?;
                    fields = Some(list);
                }
                PatternKind::Constructor { path, fields }
            }
            _ if self.at("(") => {
                self.next();
                self.push(true, false);
                let mut items = Vec::new();
                while !self.at(")") {
                    items.push(self.pattern()?);
                    if self.at(",") {
                        self.next();
                    } else {
                        break;
                    }
                }
                self.pop();
                self.expect(")")?;
                if items.len() < 2 {
                    return self.fail_at(
                        1001,
                        tok,
                        "a second item",
                        "a tuple pattern needs at least two items".into(),
                    );
                }
                PatternKind::Tuple(items)
            }
            _ => {
                let found = self.found(tok);
                return self.fail("a pattern", format!("expected a pattern, found `{found}`"));
            }
        };
        Ok(Pattern {
            id: self.id(),
            span: self.span_from(start),
            kind,
        })
    }

    /// A string in a pattern is read as any string is (TRAMA-01 §9): a brace in it is escaped, and
    /// an interpolation is T1023, since a pattern cannot compute.
    fn pattern_string(&self, tok: Token) -> PResult<()> {
        let base = tok.span.start + 1;
        let bytes = &self.text.as_bytes()[base..tok.span.end - 1];
        let mut i = 0;
        while i < bytes.len() {
            match bytes[i] {
                b'\\' if bytes[i + 1..].starts_with(b"u{") => {
                    i += bytes[i..]
                        .iter()
                        .position(|&b| b == b'}')
                        .expect("checked by the lexer")
                        + 1;
                }
                b'\\' => i += 2,
                b'}' => return Err(Box::new(self.unescaped_close(tok, base + i))),
                b'{' => {
                    let mut diagnostic = Diagnostic::error(
                        Code(1023),
                        Span::new(base + i, base + i + 1),
                        "`{`",
                        "`\\{`, or a guard",
                        "a pattern cannot compute, so a string in it has no interpolation: write `\\{` \
                         for a brace, or bind the value and compare it in a guard, `s if s == \"{x}\" =>`",
                    );
                    diagnostic.notes.push(self.in_string(tok));
                    return Err(Box::new(diagnostic));
                }
                _ => i += 1,
            }
        }
        Ok(())
    }

    /// The note that says where the string around an error starts.
    fn in_string(&self, tok: Token) -> String {
        let (line, column) = Source::new("", self.text).line_col(tok.span.start);
        format!("in the string that starts at {line}:{column}")
    }

    fn unescaped_close(&self, tok: Token, at: usize) -> Diagnostic {
        let mut diagnostic = Diagnostic::error(
            Code(1001),
            Span::new(at, at + 1),
            "`}`",
            "`\\}`",
            "unescaped `}` in a string; write `\\}`",
        );
        diagnostic.notes.push(self.in_string(tok));
        diagnostic
    }

    /// A literal in a pattern; a string in it has no interpolation, which `pattern_string` checked.
    fn literal_of(&self, tok: Token) -> Literal {
        let text = self.text_of(tok).to_string();
        match tok.kind {
            TokenKind::Int => Literal::Integer(text),
            TokenKind::Float => Literal::Decimal(text),
            TokenKind::Duration => Literal::Duration(text),
            _ => {
                let body = &text[1..text.len() - 1];
                let mut out = String::new();
                decode_into(body, &mut out);
                Literal::Text(if out.is_empty() {
                    Vec::new()
                } else {
                    vec![TextPart::Text(out)]
                })
            }
        }
    }

    /// The parts of a string. An interpolated expression is parsed on its own, as the reference
    /// does, and an error in it is reported at its character, with the start of the string as a
    /// note; a syntax error after `in string interpolation: `.
    fn interpolations(&mut self, tok: Token) -> PResult<Vec<TextPart>> {
        let base = tok.span.start + 1;
        let body = &self.text[base..tok.span.end - 1];
        let bytes = body.as_bytes();
        let mut parts = Vec::new();
        let mut text = String::new();
        let mut i = 0;
        let mut run = 0; // where the text not yet decoded starts
        while i < bytes.len() {
            match bytes[i] {
                b'\\' => {
                    if body[i + 1..].starts_with("u{") {
                        i = i + body[i..].find('}').expect("checked by the lexer") + 1;
                    } else {
                        i += 2;
                    }
                }
                b'}' => return Err(Box::new(self.unescaped_close(tok, base + i))),
                b'{' => {
                    let (mut depth, mut j) = (1, i + 1);
                    while j < bytes.len() && depth > 0 {
                        match bytes[j] {
                            b'\\' => j += 1,
                            b'{' => depth += 1,
                            b'}' => depth -= 1,
                            _ => {}
                        }
                        j += 1;
                    }
                    if depth > 0 {
                        let mut diagnostic = Diagnostic::error(
                            Code(1001),
                            Span::new(base + i, base + i + 1),
                            "`{`",
                            "`}`, or `\\{` for a literal brace",
                            "unclosed `{` in a string; write `\\{` for a literal brace",
                        );
                        diagnostic.notes.push(self.in_string(tok));
                        return Err(Box::new(diagnostic));
                    }
                    decode_into(&body[run..i], &mut text);
                    if !text.is_empty() {
                        parts.push(TextPart::Text(std::mem::take(&mut text)));
                    }
                    let expr = self.interpolated(tok, base + i + 1, base + j - 1)?;
                    parts.push(TextPart::Interpolation(expr));
                    i = j;
                    run = j;
                }
                _ => i += 1,
            }
        }
        decode_into(&body[run..], &mut text);
        if !text.is_empty() {
            parts.push(TextPart::Text(text));
        }
        Ok(parts)
    }

    fn interpolated(&mut self, string: Token, start: usize, end: usize) -> PResult<Expr> {
        let inner = &self.text[start..end];
        let mut lexed = lex(inner);
        if let Some(mut diagnostic) = lexed.diagnostics.pop() {
            // At its character in this text: the inner text is on one line.
            diagnostic.span = Span::new(diagnostic.span.start + start, diagnostic.span.end + start);
            if let Some(fix) = &mut diagnostic.fix {
                fix.span = Span::new(fix.span.start + start, fix.span.end + start);
            }
            diagnostic.notes.push(self.in_string(string));
            return Err(Box::new(diagnostic));
        }
        for token in &mut lexed.tokens {
            token.span = Span::new(token.span.start + start, token.span.end + start);
        }
        let mut parser = Parser::new(self.text, lexed.tokens, self.next_id);
        (parser.depth, parser.links) = (self.depth, self.links);
        let result = parser.expr(0).and_then(|expr| {
            if parser.peek(0).kind != TokenKind::Eof {
                parser.fail(
                    "the end of the interpolated expression",
                    "unexpected text after the interpolated expression".into(),
                )
            } else {
                Ok(expr)
            }
        });
        self.next_id = parser.next_id;
        result.map_err(|mut diagnostic| {
            diagnostic.message = format!("in string interpolation: {}", diagnostic.message);
            diagnostic.notes.push(self.in_string(string));
            diagnostic
        })
    }
}

/// The expression inside any parentheses: the reference keeps none, so its checks see through them.
fn bare(expr: &Expr) -> &Expr {
    match &expr.kind {
        ExprKind::Parenthesised(inner) => bare(inner),
        _ => expr,
    }
}

fn is_place(expr: &Expr) -> bool {
    match &bare(expr).kind {
        ExprKind::Reference(_) => true,
        ExprKind::Member { subject, .. } | ExprKind::Index { subject, .. } => is_place(subject),
        _ => false,
    }
}

fn is_parameter(expr: &Expr) -> bool {
    match &bare(expr).kind {
        ExprKind::Reference(_) => true,
        ExprKind::Tuple(items) => items.iter().all(is_parameter),
        _ => false,
    }
}

/// A lambda's parameter from the expression it was first read as.
fn lambda_param(expr: &Expr) -> Option<LambdaParam> {
    let kind = match &expr.kind {
        ExprKind::Reference(name) => LambdaParamKind::Name(name.clone()),
        ExprKind::Tuple(items) => {
            LambdaParamKind::Tuple(items.iter().map(lambda_param).collect::<Option<_>>()?)
        }
        ExprKind::Parenthesised(inner) => {
            LambdaParamKind::Parenthesised(Box::new(lambda_param(inner)?))
        }
        _ => return None,
    };
    Some(LambdaParam {
        id: expr.id,
        span: expr.span,
        kind,
    })
}

fn hole_label(text: &str) -> Option<String> {
    (text.len() > 1).then(|| text[1..].to_string())
}

/// Decodes the escapes of a piece of a string; braces not escaped are kept as they are.
fn decode_into(body: &str, out: &mut String) {
    let mut chars = body.chars();
    while let Some(c) = chars.next() {
        if c != '\\' {
            out.push(c);
            continue;
        }
        match chars.next() {
            Some('n') => out.push('\n'),
            Some('t') => out.push('\t'),
            Some('r') => out.push('\r'),
            Some('u') => {
                let rest: String = chars.by_ref().take_while(|&c| c != '}').collect();
                let value = u32::from_str_radix(rest.trim_start_matches('{'), 16).unwrap_or(0xFFFD);
                out.push(char::from_u32(value).unwrap_or('\u{FFFD}'));
            }
            Some(other) => out.push(other),
            None => {}
        }
    }
}
