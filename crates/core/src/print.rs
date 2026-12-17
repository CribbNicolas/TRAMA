//! The plain printer, from a tree to text, and the outline of a tree (T-003).
//!
//! The printer has one fixed layout and no choices: four spaces of indentation, one statement per
//! line, a block's statements on their own lines, every variant of a sum on its own line after a
//! `|`. It does not fit lines and it adds and removes no parentheses. It exists so that
//! `tools/check_parser.py` can prove the tree has lost nothing: the tokens of the printed text are
//! those of the original, and parsing it gives the same tree. It is what the formatter will grow from.
//!
//! The outline is the tree as indented text, one node per line with its kind, what it holds and,
//! when a source is given, its span; without one it is the tree's content alone, which is how two
//! trees are compared.

use crate::lexer::{escape_of, hidden_in_string};
use crate::source::{Cursor, Source};
use crate::tree::*;

const INDENT: &str = "    ";

/// The program as text, in the printer's layout.
pub fn print(program: &Program) -> String {
    let mut printer = Printer {
        out: String::new(),
        depth: 0,
        inline: false,
    };
    for (n, item) in program.items.iter().enumerate() {
        if n > 0 {
            printer.out.push('\n');
        }
        printer.item(item);
    }
    printer.out
}

/// The header of a function, a law or a tool, without its body:
/// `fn shop.top(orders: [Order], n: Nat) -> [(CustomerId, Money)]`.
pub fn header(keyword: &str, callable: &Callable) -> String {
    let mut printer = Printer {
        out: String::new(),
        depth: 0,
        inline: true,
    };
    let bare = Callable {
        body: None,
        ..callable.clone()
    };
    printer.callable(keyword, &bare);
    printer.out
}

/// A type as text: `Map[Str, [Nat]]`.
pub fn type_text(t: &Type) -> String {
    let mut printer = Printer {
        out: String::new(),
        depth: 0,
        inline: true,
    };
    printer.ty(t);
    printer.out
}

struct Printer {
    out: String,
    depth: usize,
    /// Inside an interpolation, where the text must stay on one line.
    inline: bool,
}

impl Printer {
    fn push(&mut self, text: &str) {
        self.out.push_str(text);
    }

    fn line(&mut self) {
        self.out.push('\n');
        for _ in 0..self.depth {
            self.out.push_str(INDENT);
        }
    }

    fn list<T>(&mut self, items: &[T], mut each: impl FnMut(&mut Self, &T)) {
        for (n, item) in items.iter().enumerate() {
            if n > 0 {
                self.push(", ");
            }
            each(self, item);
        }
    }

    fn path(&mut self, names: &[Name]) {
        for (n, name) in names.iter().enumerate() {
            if n > 0 {
                self.push(".");
            }
            self.push(&name.text);
        }
    }

    fn item(&mut self, item: &Item) {
        for doc in &item.docs {
            self.push("///");
            self.push(doc);
            self.line();
        }
        match &item.kind {
            ItemKind::Function(c) => self.callable("fn", c),
            ItemKind::Law(c) => self.callable("law", c),
            ItemKind::Tool(c) => self.callable("tool", c),
            ItemKind::Type(t) => self.type_definition(t),
            ItemKind::Plan(p) => self.plan(p),
            ItemKind::Statement(s) => self.statement(s),
            ItemKind::Hole => self.push("?"),
        }
    }

    fn callable(&mut self, keyword: &str, c: &Callable) {
        self.push(keyword);
        self.push(" ");
        self.path(&c.path);
        self.push("(");
        self.list(&c.params, |p, param| {
            p.push(&param.name.text);
            p.push(": ");
            p.ty(&param.ty);
        });
        self.push(")");
        if let Some(result) = &c.result {
            self.push(" -> ");
            self.ty(result);
        }
        if let Some(effects) = &c.effects {
            self.push(" ");
            self.effects(effects);
        }
        match &c.body {
            Some(Body::Expression(e)) => {
                self.push(" = ");
                self.expr(e);
            }
            Some(Body::Block(b)) => {
                self.push(" ");
                self.block(b);
            }
            None => {}
        }
    }

    fn effects(&mut self, row: &EffectRow) {
        self.push("!{");
        self.list(&row.effects, |p, effect| match &effect.kind {
            EffectKind::Failure(t) => {
                p.push("fail ");
                p.ty(t);
            }
            EffectKind::Capability(path) => p.path(path),
        });
        self.push("}");
    }

    fn ty(&mut self, t: &Type) {
        match &t.kind {
            TypeKind::Named {
                namespaces,
                name,
                args,
            } => {
                for n in namespaces {
                    self.push(&n.text);
                    self.push(".");
                }
                self.push(&name.text);
                if !args.is_empty() {
                    self.push("[");
                    self.list(args, |p, a| p.ty(a));
                    self.push("]");
                }
            }
            TypeKind::Variable(path) => self.path(path),
            TypeKind::List(item) => {
                self.push("[");
                self.ty(item);
                self.push("]");
            }
            TypeKind::Tuple(items) => {
                self.push("(");
                self.list(items, |p, a| p.ty(a));
                self.push(")");
            }
            TypeKind::Function {
                params,
                result,
                effects,
            } => {
                self.push("(");
                self.list(params, |p, a| p.ty(a));
                self.push(") -> ");
                self.ty(result);
                if let Some(effects) = effects {
                    self.push(" ");
                    self.effects(effects);
                }
            }
        }
    }

    fn fields(&mut self, fields: &[Field]) {
        self.push("(");
        self.list(fields, |p, f| {
            p.push(&f.name.text);
            p.push(": ");
            p.ty(&f.ty);
        });
        self.push(")");
    }

    fn type_definition(&mut self, t: &TypeDefinition) {
        self.push("type ");
        for n in &t.namespaces {
            self.push(&n.text);
            self.push(".");
        }
        self.push(&t.name.text);
        if !t.params.is_empty() {
            self.push("[");
            self.list(&t.params, |p, n| p.push(&n.text));
            self.push("]");
        }
        match &t.body {
            TypeBody::Record(fields) => self.fields(fields),
            TypeBody::Alias(ty) => {
                self.push(" = ");
                self.ty(ty);
            }
            TypeBody::Distinct(ty) => {
                self.push(" = distinct ");
                self.ty(ty);
            }
            TypeBody::Sum(variants) => {
                self.push(" =");
                self.depth += 1;
                for v in variants {
                    self.line();
                    self.push("| ");
                    self.push(&v.name.text);
                    match &v.payload {
                        Payload::None => {}
                        Payload::Fields(fields) => self.fields(fields),
                        Payload::Positional(types) => {
                            self.push("(");
                            self.list(types, |p, a| p.ty(a));
                            self.push(")");
                        }
                    }
                }
                self.depth -= 1;
            }
        }
    }

    fn plan(&mut self, plan: &Plan) {
        self.push("plan ");
        self.path(&plan.path);
        self.push(" {");
        self.depth += 1;
        for entry in &plan.entries {
            self.line();
            self.list(&entry.targets, |p, t| {
                p.push(&t.name.text);
                if let Some(n) = &t.occurrence {
                    p.push("#");
                    p.push(n);
                }
            });
            self.push(":");
            for d in &entry.directives {
                self.push(" ");
                self.push(&d.name.text);
                if let Some(args) = &d.args {
                    self.arguments(args);
                }
            }
        }
        self.depth -= 1;
        self.line();
        self.push("}");
    }

    fn block(&mut self, block: &Block) {
        if self.inline {
            self.push("{ ");
            for (n, s) in block.statements.iter().enumerate() {
                if n > 0 {
                    self.push("; ");
                }
                self.statement(s);
            }
            self.push(" }");
            return;
        }
        self.push("{");
        self.depth += 1;
        for s in &block.statements {
            self.line();
            self.statement(s);
        }
        self.depth -= 1;
        self.line();
        self.push("}");
    }

    fn statement(&mut self, s: &Statement) {
        match &s.kind {
            StatementKind::Binding {
                mutable,
                pattern,
                value,
            } => {
                self.push(if *mutable { "var " } else { "let " });
                self.pattern(pattern);
                self.push(" = ");
                self.expr(value);
            }
            StatementKind::Assignment {
                target,
                operator,
                value,
            } => {
                self.expr(target);
                self.push(match operator {
                    Assignment::Replace => " = ",
                    Assignment::Add => " += ",
                    Assignment::Subtract => " -= ",
                    Assignment::Multiply => " *= ",
                    Assignment::Divide => " /= ",
                });
                self.expr(value);
            }
            StatementKind::For {
                pattern,
                iterable,
                body,
            } => {
                self.push("for ");
                self.pattern(pattern);
                self.push(" in ");
                self.expr(iterable);
                self.push(" ");
                self.block(body);
            }
            StatementKind::While { condition, body } => {
                self.push("while ");
                self.expr(condition);
                self.push(" ");
                self.block(body);
            }
            StatementKind::Return(value) => {
                self.push("return");
                if let Some(v) = value {
                    self.push(" ");
                    self.expr(v);
                }
            }
            StatementKind::Break => self.push("break"),
            StatementKind::Continue => self.push("continue"),
            StatementKind::Expression(e) => self.expr(e),
        }
    }

    fn arguments(&mut self, args: &[Argument]) {
        self.push("(");
        self.list(args, |p, a| {
            if let Some(label) = &a.label {
                p.push(&label.text);
                p.push(": ");
            }
            p.expr(&a.value);
        });
        self.push(")");
    }

    fn member(&mut self, member: &Member) {
        self.push(".");
        match member {
            Member::Field(text) | Member::Position(text) => self.push(text),
        }
    }

    fn literal(&mut self, literal: &Literal) {
        match literal {
            Literal::Integer(t) | Literal::Decimal(t) | Literal::Duration(t) => self.push(t),
            Literal::Boolean(b) => self.push(if *b { "true" } else { "false" }),
            Literal::Text(parts) => {
                self.push("\"");
                for part in parts {
                    match part {
                        TextPart::Text(text) => self.push(&escape(text)),
                        TextPart::Interpolation(e) => {
                            let inline = std::mem::replace(&mut self.inline, true);
                            self.push("{");
                            self.expr(e);
                            self.push("}");
                            self.inline = inline;
                        }
                    }
                }
                self.push("\"");
            }
        }
    }

    fn arms(&mut self, arms: &[Arm]) {
        if self.inline {
            self.push("{ ");
            for (n, arm) in arms.iter().enumerate() {
                if n > 0 {
                    self.push("; ");
                }
                self.arm(arm);
            }
            self.push(" }");
            return;
        }
        self.push("{");
        self.depth += 1;
        for arm in arms {
            self.line();
            self.arm(arm);
        }
        self.depth -= 1;
        self.line();
        self.push("}");
    }

    fn arm(&mut self, arm: &Arm) {
        self.pattern(&arm.pattern);
        if let Some(guard) = &arm.guard {
            self.push(" if ");
            self.expr(guard);
        }
        self.push(" => ");
        self.expr(&arm.body);
    }

    fn expr(&mut self, e: &Expr) {
        match &e.kind {
            ExprKind::Reference(t) | ExprKind::Constructor(t) => self.push(t),
            ExprKind::Literal(l) => self.literal(l),
            ExprKind::Hole(label) => {
                self.push("?");
                if let Some(l) = label {
                    self.push(l);
                }
            }
            ExprKind::LeadingMember(m) => self.member(m),
            ExprKind::Member { subject, member } => {
                self.expr(subject);
                // `1 .0` written `1.0` would be a decimal, and `1.5 .0` written `1.5.0` is lexed
                // otherwise too: a number keeps a space before its `.`.
                if matches!(
                    subject.kind,
                    ExprKind::Literal(Literal::Integer(_) | Literal::Decimal(_))
                ) {
                    self.push(" ");
                }
                self.member(member);
            }
            ExprKind::Call { callee, args } => {
                self.expr(callee);
                self.arguments(args);
            }
            ExprKind::Index { subject, index } => {
                self.expr(subject);
                self.push("[");
                self.expr(index);
                self.push("]");
            }
            ExprKind::With { subject, fields } => {
                self.expr(subject);
                self.push(" with ");
                self.arguments(fields);
            }
            ExprKind::Unary { operator, operand } => {
                self.push(match operator {
                    Unary::Negate => "-",
                    Unary::Not => "!",
                });
                // `- -x` must not become `--x`, which is not an operator.
                if *operator == Unary::Negate && starts_with_minus(operand) {
                    self.push(" ");
                }
                self.expr(operand);
            }
            ExprKind::Binary {
                operator,
                left,
                right,
            } => {
                self.expr(left);
                self.push(" ");
                self.push(binary_text(*operator));
                self.push(" ");
                self.expr(right);
            }
            ExprKind::Implies {
                premise,
                conclusion,
            } => {
                self.expr(premise);
                self.push(" implies ");
                self.expr(conclusion);
            }
            ExprKind::Pipeline { subject, stage } => {
                self.expr(subject);
                self.push(" |> ");
                match &stage.kind {
                    StageKind::Call { path, args } => {
                        self.path(path);
                        if let Some(args) = args {
                            self.arguments(args);
                        }
                    }
                    StageKind::Hole(label) => {
                        self.push("?");
                        if let Some(l) = label {
                            self.push(l);
                        }
                    }
                }
            }
            ExprKind::Catch { subject, arms } => {
                self.expr(subject);
                self.push(" catch ");
                self.arms(arms);
            }
            ExprKind::Try(inner) => {
                self.push("try ");
                self.expr(inner);
            }
            ExprKind::Fail(inner) => {
                self.push("fail ");
                self.expr(inner);
            }
            ExprKind::Parenthesised(inner) => {
                self.push("(");
                self.expr(inner);
                self.push(")");
            }
            ExprKind::Tuple(items) => {
                self.push("(");
                self.list(items, |p, i| p.expr(i));
                self.push(")");
            }
            ExprKind::List(items) => {
                self.push("[");
                self.list(items, |p, i| p.expr(i));
                self.push("]");
            }
            ExprKind::Map(pairs) => {
                self.push("[");
                if pairs.is_empty() {
                    self.push(":");
                }
                self.list(pairs, |p, (k, v)| {
                    p.expr(k);
                    p.push(": ");
                    p.expr(v);
                });
                self.push("]");
            }
            ExprKind::Block(b) => self.block(b),
            ExprKind::If {
                condition,
                then,
                otherwise,
            } => {
                self.push("if ");
                self.expr(condition);
                self.push(" ");
                self.block(then);
                match otherwise {
                    Some(Otherwise::Block(b)) => {
                        self.push(" else ");
                        self.block(b);
                    }
                    Some(Otherwise::If(e)) => {
                        self.push(" else ");
                        self.expr(e);
                    }
                    None => {}
                }
            }
            ExprKind::Match { subject, arms } => {
                self.push("match ");
                self.expr(subject);
                self.push(" ");
                self.arms(arms);
            }
            ExprKind::Lambda { params, body } => {
                match params {
                    LambdaParams::Single(name) => self.push(&name.text),
                    LambdaParams::List(list) => {
                        self.push("(");
                        self.list(list, |p, param| p.lambda_param(param));
                        self.push(")");
                    }
                }
                self.push(" => ");
                self.expr(body);
            }
        }
    }

    fn lambda_param(&mut self, param: &LambdaParam) {
        match &param.kind {
            LambdaParamKind::Name(n) => self.push(n),
            LambdaParamKind::Tuple(items) => {
                self.push("(");
                self.list(items, |p, i| p.lambda_param(i));
                self.push(")");
            }
            LambdaParamKind::Parenthesised(inner) => {
                self.push("(");
                self.lambda_param(inner);
                self.push(")");
            }
        }
    }

    fn pattern(&mut self, pattern: &Pattern) {
        match &pattern.kind {
            PatternKind::Binding(n) => self.push(n),
            PatternKind::Literal { negative, value } => {
                if *negative {
                    self.push("-");
                }
                self.literal(value);
            }
            PatternKind::Constructor { path, fields } => {
                self.path(path);
                if let Some(fields) = fields {
                    self.push("(");
                    self.list(fields, |p, f| {
                        if let Some(label) = &f.label {
                            p.push(&label.text);
                            p.push(": ");
                        }
                        p.pattern(&f.pattern);
                    });
                    self.push(")");
                }
            }
            PatternKind::Tuple(items) => {
                self.push("(");
                self.list(items, |p, i| p.pattern(i));
                self.push(")");
            }
        }
    }
}

fn starts_with_minus(e: &Expr) -> bool {
    match &e.kind {
        ExprKind::Unary { operator, .. } => *operator == Unary::Negate,
        ExprKind::Member { subject, .. }
        | ExprKind::Call {
            callee: subject, ..
        }
        | ExprKind::Index { subject, .. }
        | ExprKind::With { subject, .. }
        | ExprKind::Pipeline { subject, .. }
        | ExprKind::Catch { subject, .. } => starts_with_minus(subject),
        ExprKind::Binary { left, .. } => starts_with_minus(left),
        ExprKind::Implies { premise, .. } => starts_with_minus(premise),
        _ => false,
    }
}

fn binary_text(op: Binary) -> &'static str {
    match op {
        Binary::Or => "||",
        Binary::And => "&&",
        Binary::Equal => "==",
        Binary::NotEqual => "!=",
        Binary::Less => "<",
        Binary::LessOrEqual => "<=",
        Binary::Greater => ">",
        Binary::GreaterOrEqual => ">=",
        Binary::Add => "+",
        Binary::Subtract => "-",
        Binary::Multiply => "*",
        Binary::Divide => "/",
        Binary::Remainder => "%",
    }
}

/// Text of a string, with the escapes a string needs: the character itself, unless TRAMA-01 §2
/// says a string holds it only as an escape.
fn escape(text: &str) -> String {
    let mut out = String::new();
    for c in text.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '{' => out.push_str("\\{"),
            '}' => out.push_str("\\}"),
            c if hidden_in_string(c) => out.push_str(&escape_of(c)),
            c => out.push(c),
        }
    }
    out
}

// --- the outline ---------------------------------------------------------------------------

/// The tree as indented text: one node per line, its kind, what it holds, and its span as
/// `line:column-line:column` when `source` is given.
pub fn outline(program: &Program, source: Option<&Source>) -> String {
    let mut o = Outline {
        out: String::new(),
        depth: 0,
        cursor: source.map(|s| s.cursor()),
    };
    o.node("Program", "", None, |o| {
        for item in &program.items {
            o.item(item);
        }
    });
    o.out
}

struct Outline<'a> {
    out: String,
    depth: usize,
    cursor: Option<Cursor<'a>>,
}

impl Outline<'_> {
    fn node(
        &mut self,
        kind: &str,
        detail: &str,
        span: Option<crate::source::Span>,
        children: impl FnOnce(&mut Self),
    ) {
        for _ in 0..self.depth {
            self.out.push_str("  ");
        }
        self.out.push_str(kind);
        if !detail.is_empty() {
            self.out.push(' ');
            self.out.push_str(detail);
        }
        if let (Some(cursor), Some(span)) = (self.cursor.as_mut(), span) {
            let (l1, c1) = cursor.line_col(span.start);
            let (l2, c2) = cursor.line_col(span.end);
            self.out.push_str(&format!(" {l1}:{c1}-{l2}:{c2}"));
        }
        self.out.push('\n');
        self.depth += 1;
        children(self);
        self.depth -= 1;
    }

    fn leaf(&mut self, kind: &str, detail: &str, span: crate::source::Span) {
        self.node(kind, detail, Some(span), |_| {});
    }

    fn name(&mut self, role: &str, name: &Name) {
        self.leaf(role, &quote(&name.text), name.span);
    }

    fn path(&mut self, role: &str, names: &[Name]) {
        for n in names {
            self.name(role, n);
        }
    }

    fn item(&mut self, item: &Item) {
        let kind = match &item.kind {
            ItemKind::Function(_) => "Function",
            ItemKind::Law(_) => "Law",
            ItemKind::Tool(_) => "Tool",
            ItemKind::Type(_) => "TypeDefinition",
            ItemKind::Plan(_) => "Plan",
            ItemKind::Statement(_) => "StatementItem",
            ItemKind::Hole => "Hole",
        };
        self.node(kind, "", Some(item.span), |o| {
            for doc in &item.docs {
                o.node("Doc", &quote(doc), None, |_| {});
            }
            match &item.kind {
                ItemKind::Function(c) | ItemKind::Law(c) | ItemKind::Tool(c) => o.callable(c),
                ItemKind::Type(t) => o.type_definition(t),
                ItemKind::Plan(p) => o.plan(p),
                ItemKind::Statement(s) => o.statement(s),
                ItemKind::Hole => {}
            }
        });
    }

    fn callable(&mut self, c: &Callable) {
        self.path("Name", &c.path);
        for p in &c.params {
            self.node("Param", "", Some(p.span), |o| {
                o.name("Name", &p.name);
                o.ty(&p.ty);
            });
        }
        if let Some(r) = &c.result {
            self.node("Result", "", None, |o| o.ty(r));
        }
        if let Some(e) = &c.effects {
            self.effects(e);
        }
        match &c.body {
            Some(Body::Expression(e)) => self.node("Body", "", None, |o| o.expr(e)),
            Some(Body::Block(b)) => self.node("BodyBlock", "", None, |o| o.block(b)),
            None => {}
        }
    }

    fn effects(&mut self, row: &EffectRow) {
        self.node("Effects", "", Some(row.span), |o| {
            for e in &row.effects {
                match &e.kind {
                    EffectKind::Failure(t) => o.node("Failure", "", Some(e.span), |o| o.ty(t)),
                    EffectKind::Capability(path) => {
                        o.node("Capability", "", Some(e.span), |o| o.path("Name", path))
                    }
                }
            }
        });
    }

    fn ty(&mut self, t: &Type) {
        match &t.kind {
            TypeKind::Named {
                namespaces,
                name,
                args,
            } => self.node("NamedType", &quote(&name.text), Some(t.span), |o| {
                o.path("Namespace", namespaces);
                for a in args {
                    o.ty(a);
                }
            }),
            TypeKind::Variable(path) => {
                self.node("TypeVariable", "", Some(t.span), |o| o.path("Name", path))
            }
            TypeKind::List(item) => self.node("ListType", "", Some(t.span), |o| o.ty(item)),
            TypeKind::Tuple(items) => self.node("TupleType", "", Some(t.span), |o| {
                for i in items {
                    o.ty(i);
                }
            }),
            TypeKind::Function {
                params,
                result,
                effects,
            } => self.node("FunctionType", "", Some(t.span), |o| {
                for p in params {
                    o.ty(p);
                }
                o.node("Result", "", None, |o| o.ty(result));
                if let Some(e) = effects {
                    o.effects(e);
                }
            }),
        }
    }

    fn fields(&mut self, fields: &[Field]) {
        for f in fields {
            self.node("Field", "", Some(f.span), |o| {
                o.name("Name", &f.name);
                o.ty(&f.ty);
            });
        }
    }

    fn type_definition(&mut self, t: &TypeDefinition) {
        self.path("Namespace", &t.namespaces);
        self.name("Name", &t.name);
        self.path("TypeParam", &t.params);
        match &t.body {
            TypeBody::Record(fields) => self.node("Record", "", None, |o| o.fields(fields)),
            TypeBody::Alias(ty) => self.node("Alias", "", None, |o| o.ty(ty)),
            TypeBody::Distinct(ty) => self.node("Distinct", "", None, |o| o.ty(ty)),
            TypeBody::Sum(variants) => self.node("Sum", "", None, |o| {
                for v in variants {
                    o.node(
                        "Variant",
                        &quote(&v.name.text),
                        Some(v.span),
                        |o| match &v.payload {
                            Payload::None => {}
                            Payload::Fields(fields) => {
                                o.node("Fields", "", None, |o| o.fields(fields))
                            }
                            Payload::Positional(types) => o.node("Positional", "", None, |o| {
                                for t in types {
                                    o.ty(t);
                                }
                            }),
                        },
                    );
                }
            }),
        }
    }

    fn plan(&mut self, plan: &Plan) {
        self.path("Name", &plan.path);
        for entry in &plan.entries {
            self.node("PlanEntry", "", Some(entry.span), |o| {
                for t in &entry.targets {
                    let detail = match &t.occurrence {
                        Some(n) => format!("{} #{n}", quote(&t.name.text)),
                        None => quote(&t.name.text),
                    };
                    o.node("Target", &detail, Some(t.span), |_| {});
                }
                for d in &entry.directives {
                    o.node("Directive", &quote(&d.name.text), Some(d.span), |o| {
                        if let Some(args) = &d.args {
                            o.node("Arguments", "", None, |o| o.arguments(args));
                        }
                    });
                }
            });
        }
    }

    fn block(&mut self, b: &Block) {
        self.node("Block", "", Some(b.span), |o| {
            for s in &b.statements {
                o.statement(s);
            }
        });
    }

    fn statement(&mut self, s: &Statement) {
        match &s.kind {
            StatementKind::Binding {
                mutable,
                pattern,
                value,
            } => self.node(
                "Binding",
                if *mutable { "mutable" } else { "" },
                Some(s.span),
                |o| {
                    o.pattern(pattern);
                    o.expr(value);
                },
            ),
            StatementKind::Assignment {
                target,
                operator,
                value,
            } => self.node("Assignment", &format!("{operator:?}"), Some(s.span), |o| {
                o.expr(target);
                o.expr(value);
            }),
            StatementKind::For {
                pattern,
                iterable,
                body,
            } => self.node("For", "", Some(s.span), |o| {
                o.pattern(pattern);
                o.expr(iterable);
                o.block(body);
            }),
            StatementKind::While { condition, body } => self.node("While", "", Some(s.span), |o| {
                o.expr(condition);
                o.block(body);
            }),
            StatementKind::Return(value) => self.node("Return", "", Some(s.span), |o| {
                if let Some(v) = value {
                    o.expr(v);
                }
            }),
            StatementKind::Break => self.leaf("Break", "", s.span),
            StatementKind::Continue => self.leaf("Continue", "", s.span),
            StatementKind::Expression(e) => {
                self.node("ExpressionStatement", "", Some(s.span), |o| o.expr(e))
            }
        }
    }

    fn arguments(&mut self, args: &[Argument]) {
        for a in args {
            let mut detail = String::new();
            if let Some(label) = &a.label {
                detail.push_str(&quote(&label.text));
            }
            if a.implicit {
                detail.push_str(if detail.is_empty() {
                    "implicit"
                } else {
                    " implicit"
                });
            }
            self.node("Argument", &detail, Some(a.span), |o| o.expr(&a.value));
        }
    }

    fn arms(&mut self, arms: &[Arm]) {
        for arm in arms {
            self.node("Arm", "", Some(arm.span), |o| {
                o.pattern(&arm.pattern);
                if let Some(g) = &arm.guard {
                    o.node("Guard", "", None, |o| o.expr(g));
                }
                o.expr(&arm.body);
            });
        }
    }

    fn literal(&mut self, literal: &Literal, span: crate::source::Span, prefix: &str) {
        match literal {
            Literal::Integer(t) => self.leaf("Integer", &format!("{prefix}{t}"), span),
            Literal::Decimal(t) => self.leaf("Decimal", &format!("{prefix}{t}"), span),
            Literal::Duration(t) => self.leaf("Duration", &format!("{prefix}{t}"), span),
            Literal::Boolean(b) => self.leaf("Boolean", &b.to_string(), span),
            Literal::Text(parts) => self.node("Text", prefix.trim(), Some(span), |o| {
                for part in parts {
                    match part {
                        TextPart::Text(t) => o.node("Part", &quote(t), None, |_| {}),
                        TextPart::Interpolation(e) => {
                            o.node("Interpolation", "", None, |o| o.expr(e))
                        }
                    }
                }
            }),
        }
    }

    fn expr(&mut self, e: &Expr) {
        let span = Some(e.span);
        match &e.kind {
            ExprKind::Reference(t) => self.leaf("Reference", &quote(t), e.span),
            ExprKind::Constructor(t) => self.leaf("Constructor", &quote(t), e.span),
            ExprKind::Literal(l) => self.literal(l, e.span, ""),
            ExprKind::Hole(label) => self.leaf(
                "Hole",
                &label.as_deref().map(quote).unwrap_or_default(),
                e.span,
            ),
            ExprKind::LeadingMember(m) => self.leaf("LeadingMember", &member(m), e.span),
            ExprKind::Member { subject, member: m } => {
                self.node("Member", &member(m), span, |o| o.expr(subject))
            }
            ExprKind::Call { callee, args } => self.node("Call", "", span, |o| {
                o.expr(callee);
                o.arguments(args);
            }),
            ExprKind::Index { subject, index } => self.node("Index", "", span, |o| {
                o.expr(subject);
                o.expr(index);
            }),
            ExprKind::With { subject, fields } => self.node("With", "", span, |o| {
                o.expr(subject);
                o.arguments(fields);
            }),
            ExprKind::Unary { operator, operand } => {
                self.node("Unary", &format!("{operator:?}"), span, |o| o.expr(operand))
            }
            ExprKind::Binary {
                operator,
                left,
                right,
            } => self.node("Binary", &format!("{operator:?}"), span, |o| {
                o.expr(left);
                o.expr(right);
            }),
            ExprKind::Implies {
                premise,
                conclusion,
            } => self.node("Implies", "", span, |o| {
                o.expr(premise);
                o.expr(conclusion);
            }),
            ExprKind::Pipeline { subject, stage } => self.node("Pipeline", "", span, |o| {
                o.expr(subject);
                match &stage.kind {
                    StageKind::Call { path, args } => o.node("Stage", "", Some(stage.span), |o| {
                        o.path("Name", path);
                        if let Some(args) = args {
                            o.node("Arguments", "", None, |o| o.arguments(args));
                        }
                    }),
                    StageKind::Hole(label) => o.leaf(
                        "StageHole",
                        &label.as_deref().map(quote).unwrap_or_default(),
                        stage.span,
                    ),
                }
            }),
            ExprKind::Catch { subject, arms } => self.node("Catch", "", span, |o| {
                o.expr(subject);
                o.arms(arms);
            }),
            ExprKind::Try(inner) => self.node("Try", "", span, |o| o.expr(inner)),
            ExprKind::Fail(inner) => self.node("Fail", "", span, |o| o.expr(inner)),
            ExprKind::Parenthesised(inner) => {
                self.node("Parenthesised", "", span, |o| o.expr(inner))
            }
            ExprKind::Tuple(items) => self.node("Tuple", "", span, |o| {
                for i in items {
                    o.expr(i);
                }
            }),
            ExprKind::List(items) => self.node("List", "", span, |o| {
                for i in items {
                    o.expr(i);
                }
            }),
            ExprKind::Map(pairs) => self.node("Map", "", span, |o| {
                for (k, v) in pairs {
                    o.node("Entry", "", None, |o| {
                        o.expr(k);
                        o.expr(v);
                    });
                }
            }),
            ExprKind::Block(b) => self.block(b),
            ExprKind::If {
                condition,
                then,
                otherwise,
            } => self.node("If", "", span, |o| {
                o.expr(condition);
                o.block(then);
                match otherwise {
                    Some(Otherwise::Block(b)) => o.node("Else", "", None, |o| o.block(b)),
                    Some(Otherwise::If(e)) => o.node("Else", "", None, |o| o.expr(e)),
                    None => {}
                }
            }),
            ExprKind::Match { subject, arms } => self.node("Match", "", span, |o| {
                o.expr(subject);
                o.arms(arms);
            }),
            ExprKind::Lambda { params, body } => self.node("Lambda", "", span, |o| {
                match params {
                    LambdaParams::Single(n) => o.name("Param", n),
                    LambdaParams::List(list) => o.node("Params", "", None, |o| {
                        for p in list {
                            o.lambda_param(p);
                        }
                    }),
                }
                o.expr(body);
            }),
        }
    }

    fn lambda_param(&mut self, p: &LambdaParam) {
        match &p.kind {
            LambdaParamKind::Name(n) => self.leaf("Param", &quote(n), p.span),
            LambdaParamKind::Tuple(items) => self.node("TupleParam", "", Some(p.span), |o| {
                for i in items {
                    o.lambda_param(i);
                }
            }),
            LambdaParamKind::Parenthesised(inner) => {
                self.node("ParenthesisedParam", "", Some(p.span), |o| {
                    o.lambda_param(inner)
                })
            }
        }
    }

    fn pattern(&mut self, p: &Pattern) {
        match &p.kind {
            PatternKind::Binding(n) => self.leaf("BindingPattern", &quote(n), p.span),
            PatternKind::Literal { negative, value } => {
                self.node("LiteralPattern", "", Some(p.span), |o| {
                    o.literal(value, p.span, if *negative { "-" } else { "" })
                })
            }
            PatternKind::Constructor { path, fields } => {
                self.node("ConstructorPattern", "", Some(p.span), |o| {
                    o.path("Name", path);
                    if let Some(fields) = fields {
                        // A node even when empty: `C()` and `C` are two patterns.
                        o.node("Fields", "", None, |o| {
                            for f in fields {
                                o.node("FieldPattern", "", Some(f.span), |o| {
                                    if let Some(l) = &f.label {
                                        o.name("Label", l);
                                    }
                                    o.pattern(&f.pattern);
                                });
                            }
                        });
                    }
                })
            }
            PatternKind::Tuple(items) => self.node("TuplePattern", "", Some(p.span), |o| {
                for i in items {
                    o.pattern(i);
                }
            }),
        }
    }
}

fn member(m: &Member) -> String {
    match m {
        Member::Field(t) => quote(t),
        Member::Position(t) => format!("#{t}"),
    }
}

/// A text in double quotes, with what would break the line escaped.
fn quote(text: &str) -> String {
    format!("{:?}", text)
}
