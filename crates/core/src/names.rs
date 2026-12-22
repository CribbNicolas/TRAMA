//! The pass over names: TRAMA-02 §2, and in §3 the paragraphs "Scope" and "Rules a first attempt
//! meets". The trees of a set of texts and the prelude go in; out come, for every node that uses a
//! name, what it refers to, and the diagnostics whose codes begin with `T20`. The trees are not
//! changed.
//!
//! "The program" is the set of texts given in one call: nothing else exists before the store.
//!
//! What names alone cannot decide is kept undecided, with its candidates, for the checker: a field
//! (which one depends on the type of the subject), `x.f(a)` (a field of `x` called, or `f(x, a)`),
//! and a constructor with several candidates (the expected type decides).

use crate::diagnostic::{Applicability, Code, Diagnostic, Edit, Fix, Level};
use crate::prelude_table::{Basis, ENTRIES, Entry};
use crate::print::{header, type_text};
use crate::source::Span;
use crate::tree::*;
use std::collections::{BTreeMap, HashMap, HashSet};

/// The most names a T2002 suggests (T-005, "Choices made here").
pub const MAX_SUGGESTIONS: usize = 5;

/// The types of the language (TRAMA-02 §3): visible everywhere, defined nowhere in a text.
pub const LANGUAGE_TYPES: &[&str] = &[
    "Int",
    "Nat",
    "Float",
    "Bool",
    "Str",
    "Duration",
    "Time",
    "Json",
    "Map",
    "Set",
    "Option",
    "Never",
    "ToolError",
    "I8",
    "I16",
    "I32",
    "I64",
    "U8",
    "U16",
    "U32",
    "U64",
    "F32",
    "F64",
];

/// The variants of the language's sums, with their type: `Option` (TRAMA-02 §3) and `ToolError`
/// (TRAMA-02 §5).
pub const LANGUAGE_VARIANTS: &[(&str, &str)] = &[
    ("Some", "Option"),
    ("None", "Option"),
    ("Timeout", "ToolError"),
    ("Refused", "ToolError"),
    ("NotFound", "ToolError"),
    ("InvalidResult", "ToolError"),
    ("RateLimited", "ToolError"),
    ("Other", "ToolError"),
];

/// The words the tools answer to, which no definition may take (TRAMA-02 §2). A diagnostic code
/// (`T2001`) cannot be written as a name of a definition, so only `reference` is listed.
pub const TOOL_WORDS: &[&str] = &["reference"];

/// What a name refers to.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Target {
    /// A parameter of the definition, by the id of its `Param`.
    Parameter(NodeId),
    /// A local binding, by the id of the node that binds it: a pattern, a lambda's parameter, or
    /// the target of an assignment that T2011 reported.
    Local(NodeId),
    /// A definition of the texts, by qualified name: `shop.top`, `shop.Status`.
    Definition(String),
    /// A variant of a sum of the texts, by the qualified name of its type and its own name.
    Variant { ty: String, name: String },
    /// A name of the prelude.
    Prelude(&'static str),
    /// A type of the language, `Int`.
    LanguageType(&'static str),
    /// A variant of a sum of the language: `Some` of `Option`.
    LanguageVariant {
        ty: &'static str,
        name: &'static str,
    },
}

impl Target {
    /// The target as the table prints it: `local 3:7`, `definition shop.top`, `prelude len`.
    fn describe(&self, at: &impl Fn(NodeId) -> String) -> String {
        match self {
            Target::Parameter(id) => format!("parameter {}", at(*id)),
            Target::Local(id) => format!("local {}", at(*id)),
            Target::Definition(q) => format!("definition {q}"),
            Target::Variant { ty, name } => format!("variant {ty}.{name}"),
            Target::Prelude(n) => format!("prelude {n}"),
            Target::LanguageType(n) => format!("type {n}"),
            Target::LanguageVariant { ty, name } => format!("variant {ty}.{name}"),
        }
    }
}

/// What the pass decided for one use.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Resolution {
    Resolved(Target),
    /// A field: which one depends on the type of the subject. `a.b` on a local, `.b`, `x.0`.
    Field,
    /// `x.f(a)`: the field `f` of `x`, called, if the type of `x` has one; otherwise the function
    /// `f` with `x` first, which is any of these (none when `f` names nothing).
    FieldOrFunction(Vec<Target>),
    /// A constructor that several definitions have: the type expected at that place decides.
    OneOf(Vec<Target>),
    /// T2001: a short name that more than one namespace defines.
    Ambiguous(Vec<String>),
    /// T2002: a name that is visible nowhere.
    Unknown,
}

/// One use of a name.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Use {
    /// The name as written, qualified if it was: `shop.top`, `len`, `Status.Paid`.
    pub name: String,
    pub span: Span,
    /// Whether the use is called: `f(x)`, a pipeline stage, `x.f(a)`.
    pub called: bool,
    pub resolution: Resolution,
}

/// What the pass returns: per text, in the order given.
#[derive(Clone, Debug, Default)]
pub struct Names {
    /// The uses of each text, by the id of the node that uses the name.
    pub uses: Vec<BTreeMap<NodeId, Use>>,
    /// The diagnostics of each text, ordered by position.
    pub diagnostics: Vec<Vec<Diagnostic>>,
    /// Where each local of a text is bound, by the id that `Target::Local` and
    /// `Target::Parameter` give.
    pub binding_spans: Vec<BTreeMap<NodeId, Span>>,
}

impl Names {
    /// The names called that resolve to nothing (T2002), with how often each was called: what
    /// T-010 reads. Most frequent first, then by name.
    pub fn unknown_calls(&self) -> Vec<(String, usize)> {
        let mut counts: BTreeMap<String, usize> = BTreeMap::new();
        for uses in &self.uses {
            for u in uses.values() {
                if u.called && u.resolution == Resolution::Unknown {
                    *counts.entry(u.name.clone()).or_default() += 1;
                }
            }
        }
        let mut out: Vec<(String, usize)> = counts.into_iter().collect();
        out.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        out
    }

    /// The uses of one text, in the order of the text.
    pub fn in_order(&self, text: usize) -> Vec<&Use> {
        let mut rows: Vec<&Use> = self.uses[text].values().collect();
        rows.sort_by_key(|u| (u.span.start, u.span.end));
        rows
    }

    /// What a use refers to, as the table prints it: `prelude len`, `local 3:7`, `field or
    /// prelude len`, `unknown`. `position` writes a byte offset of that text.
    pub fn describe(&self, text: usize, u: &Use, position: &impl Fn(usize) -> String) -> String {
        let at = |id: NodeId| {
            self.binding_spans[text]
                .get(&id)
                .map(|s| position(s.start))
                .unwrap_or_else(|| format!("#{}", id.0))
        };
        let all = |ts: &[Target]| ts.iter().map(|t| t.describe(&at)).collect::<Vec<_>>();
        match &u.resolution {
            Resolution::Resolved(t) => t.describe(&at),
            Resolution::Field => "field".to_string(),
            Resolution::FieldOrFunction(ts) if ts.is_empty() => "field".to_string(),
            Resolution::FieldOrFunction(ts) => format!("field or {}", all(ts).join(" or ")),
            Resolution::OneOf(ts) => format!("one of {}", all(ts).join(", ")),
            Resolution::Ambiguous(qs) => format!("ambiguous {}", qs.join(", ")),
            Resolution::Unknown => "unknown".to_string(),
        }
    }
}

/// The pass over a set of texts: each text and its tree, in the same order. The text is read
/// only to lay out a fix.
pub fn resolve(inputs: &[(&str, &Program)]) -> Names {
    let programs: Vec<&Program> = inputs.iter().map(|(_, p)| *p).collect();
    let mut pass = Pass::new(&programs);
    let mut names = Names::default();
    for (text, (source, program)) in inputs.iter().enumerate() {
        pass.text = text;
        pass.source = source.to_string();
        pass.uses = BTreeMap::new();
        pass.binding_spans = BTreeMap::new();
        pass.diagnostics = std::mem::take(&mut pass.early[text]);
        pass.program(program);
        let mut diagnostics = std::mem::take(&mut pass.diagnostics);
        diagnostics.sort_by_key(|d| (d.span.start, d.span.end, d.code.0));
        names.uses.push(std::mem::take(&mut pass.uses));
        names
            .binding_spans
            .push(std::mem::take(&mut pass.binding_spans));
        names.diagnostics.push(diagnostics);
    }
    names
}

// ---------------------------------------------------------------------------------------------
// Definitions

#[derive(Clone, Debug, PartialEq)]
enum DefKind {
    Function,
    Law,
    Tool,
    /// A type; `variants` is empty unless it is a sum. A record or a `distinct` type is built by
    /// its name, so it is a constructor too.
    Type {
        variants: Vec<String>,
        constructible: bool,
    },
    Variant {
        ty: String,
    },
}

#[derive(Clone, Debug)]
struct Def {
    qualified: String,
    namespace: Vec<String>,
    name: String,
    kind: DefKind,
    text: usize,
    span: Span,
    /// How a suggestion shows it: the header of a function, `type shop.Order`.
    shown: String,
}

impl Def {
    fn is_value(&self) -> bool {
        matches!(self.kind, DefKind::Function | DefKind::Law | DefKind::Tool)
    }
    fn is_type(&self) -> bool {
        matches!(self.kind, DefKind::Type { .. })
    }
    fn is_constructor(&self) -> bool {
        matches!(
            self.kind,
            DefKind::Variant { .. }
                | DefKind::Type {
                    constructible: true,
                    ..
                }
        )
    }
    fn target(&self) -> Target {
        match &self.kind {
            DefKind::Variant { ty } => Target::Variant {
                ty: ty.clone(),
                name: self.name.clone(),
            },
            _ => Target::Definition(self.qualified.clone()),
        }
    }
}

fn joined(parts: &[&str]) -> String {
    parts.join(".")
}

fn names_of(path: &[Name]) -> Vec<&str> {
    path.iter().map(|n| n.text.as_str()).collect()
}

fn span_of(path: &[Name]) -> Span {
    Span::new(path[0].span.start, path[path.len() - 1].span.end)
}

fn prelude(name: &str) -> Option<&'static Entry> {
    ENTRIES.iter().find(|e| e.name == name)
}

fn language_type(name: &str) -> Option<&'static str> {
    LANGUAGE_TYPES.iter().copied().find(|t| *t == name)
}

/// How a suggestion shows a name of the prelude: its signatures, and where they come from when
/// they are not decided, so that a guess never reads like a decision.
fn prelude_shown(e: &Entry) -> String {
    let Some((first, rest)) = e.signatures.split_first() else {
        return format!("{}, whose signature is still open", e.call);
    };
    let mut out = format!("{}{}", e.name, first);
    if !rest.is_empty() {
        out.push_str("; also ");
        out.push_str(&rest.join(", "));
    }
    if e.basis == Some(Basis::Name) {
        out.push_str(" (deduced from the name only)");
    }
    out
}

// ---------------------------------------------------------------------------------------------
// Locals

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum BindKind {
    Parameter,
    Let,
    Var,
    /// A name of a `for`, of an arm, of a lambda: immutable, and not in a statement of its own.
    Other,
}

#[derive(Clone, Debug)]
struct Binding {
    name: String,
    id: NodeId,
    span: Span,
    kind: BindKind,
    /// How many lambdas enclose it.
    lambda: usize,
    read: bool,
    /// The span of the `let` or `var` that binds it, when the pattern is the bare name.
    statement: Option<Span>,
    /// The type written for it: a parameter's.
    ty: Option<String>,
}

/// The state of one definition, or of the script of a text.
#[derive(Default)]
struct Context {
    namespace: Vec<String>,
    definition: Option<String>,
    bindings: Vec<Binding>,
    scopes: Vec<Vec<usize>>,
    lambda: usize,
    /// The short names called in it: `f(x)`, `|> f`, `x.f(a)`.
    called: HashSet<String>,
    /// Locals that hide a namespace that the same function calls into: binding, qualified name.
    hidden: Vec<(usize, String)>,
    /// Where the first statement of the body begins, for a fix that adds one before it.
    body_start: Option<usize>,
    /// T2004 on a parameter, whose fix needs every use of the parameter: the index of the
    /// diagnostic, the binding, and the edits of the statement itself.
    copies: Vec<(usize, usize, Vec<Edit>)>,
}

// ---------------------------------------------------------------------------------------------
// The pass

struct Pass {
    defs: Vec<Def>,
    by_qualified: HashMap<String, usize>,
    /// Every namespace and every prefix of one, joined: `a`, `a.b`.
    namespaces: HashSet<String>,
    /// Namespaces that hold a `tool`.
    tool_namespaces: HashSet<String>,
    /// The name of every field of a record or a variant of the texts.
    fields: HashSet<String>,
    /// Diagnostics found while collecting definitions, per text.
    early: Vec<Vec<Diagnostic>>,
    text: usize,
    uses: BTreeMap<NodeId, Use>,
    binding_spans: BTreeMap<NodeId, Span>,
    diagnostics: Vec<Diagnostic>,
    cx: Context,
    /// The text being resolved.
    source: String,
}

impl Pass {
    fn new(programs: &[&Program]) -> Pass {
        let mut pass = Pass {
            defs: Vec::new(),
            by_qualified: HashMap::new(),
            namespaces: HashSet::new(),
            tool_namespaces: HashSet::new(),
            fields: HashSet::new(),
            early: vec![Vec::new(); programs.len()],
            text: 0,
            uses: BTreeMap::new(),
            binding_spans: BTreeMap::new(),
            diagnostics: Vec::new(),
            cx: Context::default(),
            source: String::new(),
        };
        for (text, program) in programs.iter().enumerate() {
            for item in &program.items {
                pass.collect(text, item);
            }
        }
        pass.check_definitions();
        pass
    }

    fn collect(&mut self, text: usize, item: &Item) {
        let (path, kind, shown): (Vec<&Name>, DefKind, String) = match &item.kind {
            ItemKind::Function(c) => (c.path.iter().collect(), DefKind::Function, header("fn", c)),
            ItemKind::Law(c) => (c.path.iter().collect(), DefKind::Law, header("law", c)),
            ItemKind::Tool(c) => (c.path.iter().collect(), DefKind::Tool, header("tool", c)),
            ItemKind::Type(t) => {
                let variants = match &t.body {
                    TypeBody::Sum(vs) => vs.iter().map(|v| v.name.text.clone()).collect(),
                    _ => Vec::new(),
                };
                let constructible = matches!(t.body, TypeBody::Record(_) | TypeBody::Distinct(_));
                let mut path: Vec<&Name> = t.namespaces.iter().collect();
                path.push(&t.name);
                let q = joined(&path.iter().map(|n| n.text.as_str()).collect::<Vec<_>>());
                (
                    path,
                    DefKind::Type {
                        variants,
                        constructible,
                    },
                    format!("type {q}"),
                )
            }
            _ => return,
        };
        if let ItemKind::Type(t) = &item.kind {
            let mut add = |fields: &[Field]| {
                self.fields
                    .extend(fields.iter().map(|f| f.name.text.clone()))
            };
            match &t.body {
                TypeBody::Record(fields) => add(fields),
                TypeBody::Sum(variants) => {
                    for v in variants {
                        if let Payload::Fields(fields) = &v.payload {
                            add(fields);
                        }
                    }
                }
                TypeBody::Alias(_) | TypeBody::Distinct(_) => {}
            }
        }
        let parts: Vec<&str> = path.iter().map(|n| n.text.as_str()).collect();
        let qualified = joined(&parts);
        let namespace: Vec<String> = parts[..parts.len() - 1]
            .iter()
            .map(|s| s.to_string())
            .collect();
        for k in 1..=namespace.len() {
            self.namespaces.insert(namespace[..k].join("."));
        }
        if kind == DefKind::Tool {
            self.tool_namespaces.insert(namespace.join("."));
        }
        let span = Span::new(path[0].span.start, path[path.len() - 1].span.end);
        self.add(Def {
            qualified: qualified.clone(),
            namespace: namespace.clone(),
            name: parts[parts.len() - 1].to_string(),
            kind,
            text,
            span,
            shown,
        });
        if let ItemKind::Type(t) = &item.kind
            && let TypeBody::Sum(variants) = &t.body
        {
            for v in variants {
                self.add(Def {
                    qualified: format!("{qualified}.{}", v.name.text),
                    namespace: namespace.clone(),
                    name: v.name.text.clone(),
                    kind: DefKind::Variant {
                        ty: qualified.clone(),
                    },
                    text,
                    span: v.name.span,
                    shown: format!("{}, a variant of {qualified}", v.name.text),
                });
            }
        }
    }

    fn add(&mut self, def: Def) {
        let index = self.defs.len();
        if let Some(&first) = self.by_qualified.get(&def.qualified) {
            let earlier = &self.defs[first];
            let mut d = Diagnostic::error(
                Code(2012),
                def.span,
                format!("`{}`", def.qualified),
                "a qualified name no other definition has",
                format!(
                    "`{}` is defined twice: a qualified name names one definition",
                    def.qualified
                ),
            );
            d.notes.push(if earlier.text == def.text {
                "the first definition is earlier in this text".to_string()
            } else {
                format!("the first definition is in text {}", earlier.text + 1)
            });
            d.definition = Some(def.qualified.clone());
            self.early[def.text].push(d);
        } else {
            self.by_qualified.insert(def.qualified.clone(), index);
        }
        self.defs.push(def);
    }

    /// The rules on what a definition may be named: T2013, and T2014 for a variant named like a
    /// visible type.
    fn check_definitions(&mut self) {
        let mut found = Vec::new();
        for def in &self.defs {
            let ns = def.namespace.join(".");
            if let DefKind::Variant { ty } = &def.kind {
                let visible = language_type(&def.name).is_some()
                    || self.defs.iter().any(|d| {
                        d.is_type()
                            && d.name == def.name
                            && (d.namespace == def.namespace || self.unique_type(&def.name))
                    });
                if visible {
                    found.push((def.text, self.union(def, ty)));
                }
                continue;
            }
            let reason = if prelude(&def.name).is_some() {
                Some((
                    format!("`{}` is a name of the prelude", def.name),
                    "a short name means one thing, and a name of the prelude is never defined again",
                ))
            } else if def.is_type() && language_type(&def.name).is_some() {
                Some((
                    format!("`{}` is a type of the language", def.name),
                    "a short name means one thing, and a type of the language is never defined again",
                ))
            } else if TOOL_WORDS.contains(&def.name.as_str()) {
                Some((
                    format!("`{}` is a word the tools answer to", def.name),
                    "the tools read it as a word of their own",
                ))
            } else if matches!(def.kind, DefKind::Function | DefKind::Law)
                && self.tool_namespaces.contains(&ns)
            {
                Some((
                    format!("the namespace `{ns}` belongs to a catalogued tool"),
                    "only the catalogue defines names in the namespace of a tool",
                ))
            } else {
                None
            };
            if let Some((reason, why)) = reason {
                let mut d = Diagnostic::error(
                    Code(2013),
                    def.span,
                    format!("`{}`", def.qualified),
                    "a name that no prelude name, type of the language, tool word or tool has",
                    format!("`{}` cannot be defined: {reason}", def.qualified),
                );
                d.notes.push(format!("rename the definition: {why}"));
                d.definition = Some(def.qualified.clone());
                found.push((def.text, d));
            }
        }
        for (text, d) in found {
            self.early[text].push(d);
        }
    }

    fn unique_type(&self, name: &str) -> bool {
        self.defs
            .iter()
            .filter(|d| d.is_type() && d.name == name)
            .count()
            == 1
    }

    /// T2014: `type T = Int | Str`, which reads as a union and is a sum of two new variants.
    fn union(&self, def: &Def, ty: &str) -> Diagnostic {
        let clashing: Vec<&Def> = self
            .defs
            .iter()
            .filter(|d| {
                matches!(&d.kind, DefKind::Variant { ty: t } if t == ty)
                    && d.text == def.text
                    && (language_type(&d.name).is_some()
                        || self.defs.iter().any(|t| t.is_type() && t.name == d.name))
            })
            .collect();
        let wrapped = |name: &str| {
            let article = if name.starts_with(['A', 'E', 'I', 'O', 'U']) {
                "An"
            } else {
                "A"
            };
            format!("{article}{name}({name})")
        };
        let sum: Vec<String> = self
            .defs
            .iter()
            .filter(|d| {
                matches!(&d.kind, DefKind::Variant { ty: t } if t == ty) && d.text == def.text
            })
            .map(|d| {
                if clashing.iter().any(|c| c.name == d.name) {
                    wrapped(&d.name)
                } else {
                    d.name.clone()
                }
            })
            .collect();
        let mut d = Diagnostic::error(
            Code(2014),
            def.span,
            format!("the variant `{}`", def.name),
            "a variant named unlike any type",
            format!(
                "the variant `{}` of `{ty}` is named like the type `{}`: TRAMA has no unions, and this is a sum of new variants that hold nothing",
                def.name, def.name
            ),
        );
        d.notes.push(format!(
            "to hold a value of each type, name the variants and give them the type: `| {}`",
            sum.join(" | ")
        ));
        d.definition = Some(ty.to_string());
        d.fix = Some(Fix {
            edits: vec![Edit {
                span: def.span,
                replacement: wrapped(&def.name),
            }],
            title: format!("write `{}`", wrapped(&def.name)),
            applicability: Applicability::MaybeIncorrect,
        });
        d
    }

    // -----------------------------------------------------------------------------------------
    // Items

    fn program(&mut self, program: &Program) {
        for item in &program.items {
            match &item.kind {
                ItemKind::Function(c) | ItemKind::Law(c) | ItemKind::Tool(c) => self.callable(c),
                ItemKind::Type(t) => self.type_definition(t),
                ItemKind::Plan(p) => {
                    self.cx = Context::default();
                    let parts = names_of(&p.path);
                    self.cx.definition = Some(joined(&parts));
                    self.value_path(p.path[0].id, span_of(&p.path), &parts, false);
                }
                ItemKind::Statement(_) | ItemKind::Hole => {}
            }
        }
        // The statements of a text are its script: one scope, in order, which no definition sees.
        let statements: Vec<&Statement> = program
            .items
            .iter()
            .filter_map(|i| match &i.kind {
                ItemKind::Statement(s) => Some(s),
                _ => None,
            })
            .collect();
        if !statements.is_empty() {
            self.cx = Context::default();
            self.open();
            for s in statements {
                self.statement(s);
            }
            self.close();
            self.finish();
        }
    }

    fn callable(&mut self, c: &Callable) {
        let parts = names_of(&c.path);
        self.cx = Context {
            namespace: parts[..parts.len() - 1]
                .iter()
                .map(|s| s.to_string())
                .collect(),
            definition: Some(joined(&parts)),
            ..Context::default()
        };
        self.open();
        for p in &c.params {
            self.ty(&p.ty);
            if self.local(&p.name.text).is_some() {
                let d = self.error(
                    2004,
                    p.name.span,
                    format!("a second parameter `{}`", p.name.text),
                    "a name for each parameter",
                    format!("two parameters are named `{}`", p.name.text),
                );
                self.diagnostics.push(d);
                continue;
            }
            self.bind(&p.name.text, p.id, p.name.span, BindKind::Parameter, None);
            if let Some(b) = self.cx.bindings.last_mut() {
                b.ty = Some(type_text(&p.ty));
            }
        }
        if let Some(t) = &c.result {
            self.ty(t);
        }
        if let Some(row) = &c.effects {
            self.effects(row);
        }
        match &c.body {
            Some(Body::Expression(e)) => self.expr(e),
            Some(Body::Block(b)) => {
                self.cx.body_start = b.statements.first().map(|s| s.span.start);
                self.block(b)
            }
            None => {}
        }
        self.close();
        self.finish();
    }

    fn type_definition(&mut self, t: &TypeDefinition) {
        let mut parts = names_of(&t.namespaces);
        parts.push(&t.name.text);
        self.cx = Context {
            namespace: parts[..parts.len() - 1]
                .iter()
                .map(|s| s.to_string())
                .collect(),
            definition: Some(joined(&parts)),
            ..Context::default()
        };
        match &t.body {
            TypeBody::Record(fields) => fields.iter().for_each(|f| self.ty(&f.ty)),
            TypeBody::Alias(ty) | TypeBody::Distinct(ty) => self.ty(ty),
            TypeBody::Sum(variants) => {
                for v in variants {
                    match &v.payload {
                        Payload::None => {}
                        Payload::Fields(fields) => fields.iter().for_each(|f| self.ty(&f.ty)),
                        Payload::Positional(types) => types.iter().for_each(|t| self.ty(t)),
                    }
                }
            }
        }
    }

    fn effects(&mut self, row: &EffectRow) {
        for e in &row.effects {
            if let EffectKind::Failure(t) = &e.kind {
                self.ty(t);
            }
        }
    }

    /// The end of a definition or a script: the fixes that copy a parameter, and T2009.
    fn finish(&mut self) {
        for (index, binding, extra) in std::mem::take(&mut self.cx.copies) {
            let fix = self.copy(binding, extra);
            if let Some(d) = self.diagnostics.get_mut(index) {
                d.fix = fix;
            }
        }
        let prelude_hidden: Vec<usize> = (0..self.cx.bindings.len())
            .filter(|&i| {
                let b = &self.cx.bindings[i];
                b.kind != BindKind::Parameter
                    && self.cx.called.contains(&b.name)
                    && prelude(&b.name)
                        .is_some_and(|e| !e.signatures.is_empty() || e.call.contains('('))
            })
            .collect();
        for i in prelude_hidden {
            let b = self.cx.bindings[i].clone();
            let message = format!(
                "the local `{}` is named like the prelude function `{}` that this definition calls: after the binding, a call of `{}` calls the local",
                b.name, b.name, b.name
            );
            let d = self.hiding(&b, message);
            self.diagnostics.push(d);
        }
        let hidden = std::mem::take(&mut self.cx.hidden);
        let mut seen = HashSet::new();
        for (i, q) in hidden {
            if !seen.insert(i) {
                continue;
            }
            let b = self.cx.bindings[i].clone();
            let message = format!(
                "the local `{}` is named like the namespace of `{q}`, which this definition calls: `{q}` reads as a field of the local",
                b.name
            );
            let d = self.hiding(&b, message);
            self.diagnostics.push(d);
        }
    }

    /// The fix of T2004 on a parameter (TRAMA-01 §5): a `var` copy under another name, bound
    /// before the first statement, and every use of the parameter renamed.
    fn copy(&self, binding: usize, mut edits: Vec<Edit>) -> Option<Fix> {
        let b = &self.cx.bindings[binding];
        let start = self.cx.body_start?;
        let line = self.source[..start].rfind('\n').map_or(0, |i| i + 1);
        let indent = &self.source[line..start];
        let indent = if indent.trim().is_empty() { indent } else { "" };
        let mut new = format!("{}_", b.name);
        while self.cx.bindings.iter().any(|other| other.name == new) {
            new.push('_');
        }
        // The one edit given is the second binding, an assignment to the copy.
        for e in &mut edits {
            e.replacement = new.clone();
        }
        edits.push(Edit {
            span: Span::new(start, start),
            replacement: format!("var {new} = {}\n{indent}", b.name),
        });
        let parameter = Resolution::Resolved(Target::Parameter(b.id));
        for u in self.uses.values().filter(|u| u.resolution == parameter) {
            edits.push(Edit {
                span: u.span,
                replacement: new.clone(),
            });
        }
        edits.sort_by_key(|e| (e.span.start, e.span.end));
        Some(Fix {
            edits,
            title: format!("copy `{}` into a `var` `{new}` and use that", b.name),
            applicability: Applicability::MaybeIncorrect,
        })
    }

    /// T2009, with the fix that renames the local at its binding and at every use.
    fn hiding(&mut self, b: &Binding, message: String) -> Diagnostic {
        let new = format!("{}_", b.name);
        let mut d = self.error(
            2009,
            b.span,
            format!("the local `{}`", b.name),
            "a local named unlike what the definition calls",
            message,
        );
        let mut edits = vec![Edit {
            span: Span::new(b.span.start, b.span.start + b.name.len()),
            replacement: new.clone(),
        }];
        let local = Resolution::Resolved(match b.kind {
            BindKind::Parameter => Target::Parameter(b.id),
            _ => Target::Local(b.id),
        });
        for u in self.uses.values() {
            if u.resolution == local {
                edits.push(Edit {
                    span: Span::new(u.span.start, u.span.start + b.name.len()),
                    replacement: new.clone(),
                });
            }
        }
        edits.sort_by_key(|e| e.span.start);
        d.fix = Some(Fix {
            edits,
            title: format!("rename the local to `{new}`"),
            applicability: Applicability::MaybeIncorrect,
        });
        d
    }

    // -----------------------------------------------------------------------------------------
    // Scopes

    fn open(&mut self) {
        self.cx.scopes.push(Vec::new());
    }

    /// Ends a scope: T2006 for each name of it that was never read.
    fn close(&mut self) {
        let scope = self.cx.scopes.pop().unwrap_or_default();
        for i in scope {
            let b = &self.cx.bindings[i];
            if b.read || b.kind == BindKind::Parameter || b.name.starts_with('_') {
                continue;
            }
            let mut d = Diagnostic::error(
                Code(2006),
                Span::new(b.span.start, b.span.start + b.name.len()),
                format!("`{}`", b.name),
                "a binding that is read",
                format!("`{}` is bound and never read", b.name),
            );
            d.level = Level::Warning;
            d.notes
                .push("remove it, or write `_` where a pattern needs a name".to_string());
            d.definition = self.cx.definition.clone();
            self.diagnostics.push(d);
        }
    }

    /// The innermost visible local with that name.
    fn local(&self, name: &str) -> Option<usize> {
        self.cx
            .scopes
            .iter()
            .rev()
            .flat_map(|s| s.iter().rev())
            .copied()
            .find(|&i| self.cx.bindings[i].name == name)
    }

    fn bind(
        &mut self,
        name: &str,
        id: NodeId,
        span: Span,
        kind: BindKind,
        statement: Option<Span>,
    ) {
        self.binding_spans.insert(id, span);
        if name == "_" {
            return;
        }
        let index = self.cx.bindings.len();
        self.cx.bindings.push(Binding {
            name: name.to_string(),
            id,
            span,
            kind,
            lambda: self.cx.lambda,
            read: false,
            statement,
            ty: None,
        });
        if let Some(scope) = self.cx.scopes.last_mut() {
            scope.push(index);
        }
    }

    fn local_target(&self, i: usize) -> Target {
        let b = &self.cx.bindings[i];
        match b.kind {
            BindKind::Parameter => Target::Parameter(b.id),
            _ => Target::Local(b.id),
        }
    }

    fn error(
        &self,
        code: u16,
        span: Span,
        found: impl Into<String>,
        expected: impl Into<String>,
        message: impl Into<String>,
    ) -> Diagnostic {
        let mut d = Diagnostic::error(Code(code), span, found, expected, message);
        d.definition = self.cx.definition.clone();
        d
    }

    fn record(
        &mut self,
        id: NodeId,
        span: Span,
        name: String,
        called: bool,
        resolution: Resolution,
    ) {
        self.uses.insert(
            id,
            Use {
                name,
                span,
                called,
                resolution,
            },
        );
    }

    // -----------------------------------------------------------------------------------------
    // Statements and patterns

    fn block(&mut self, b: &Block) {
        self.open();
        for s in &b.statements {
            self.statement(s);
        }
        self.close();
    }

    fn statement(&mut self, s: &Statement) {
        match &s.kind {
            StatementKind::Binding {
                mutable,
                pattern,
                value,
            } => {
                self.expr(value);
                let kind = if *mutable {
                    BindKind::Var
                } else {
                    BindKind::Let
                };
                let bare = matches!(pattern.kind, PatternKind::Binding(_)).then_some(s.span);
                self.pattern(pattern, kind, bare);
            }
            StatementKind::Assignment {
                target,
                operator,
                value,
            } => {
                self.expr(value);
                self.assignment(s, target, *operator, false);
            }
            StatementKind::For {
                pattern,
                iterable,
                body,
            } => {
                self.expr(iterable);
                self.open();
                self.pattern(pattern, BindKind::Other, None);
                self.block(body);
                self.close();
            }
            StatementKind::While { condition, body } => {
                self.expr(condition);
                self.block(body);
            }
            StatementKind::Return(e) => {
                if let Some(e) = e {
                    self.expr(e);
                }
            }
            StatementKind::Break | StatementKind::Continue => {}
            StatementKind::Expression(e) => self.expr(e),
        }
    }

    /// Binds the names of a pattern and resolves its constructors. `statement` is the span of the
    /// `let` or `var` whose pattern is a bare name.
    fn pattern(&mut self, p: &Pattern, kind: BindKind, statement: Option<Span>) {
        match &p.kind {
            PatternKind::Binding(name) => {
                if matches!(kind, BindKind::Let | BindKind::Var)
                    && name != "_"
                    && let Some(first) = self.local(name)
                {
                    return self.bound_again(first, p, kind, statement);
                }
                self.bind(name, p.id, p.span, kind, statement);
            }
            PatternKind::Literal { value, .. } => self.literal(value),
            PatternKind::Constructor { path, fields } => {
                let parts = names_of(path);
                self.constructor_path(p.id, span_of(path), &parts);
                for f in fields.iter().flatten() {
                    self.pattern(&f.pattern, kind, None);
                }
            }
            PatternKind::Tuple(ps) => ps.iter().for_each(|q| self.pattern(q, kind, None)),
        }
    }

    /// T2004 for `let` or `var` on a visible name; the fix makes the first binding a `var` and the
    /// second an assignment, when both are statements that bind a bare name.
    fn bound_again(&mut self, first: usize, p: &Pattern, kind: BindKind, statement: Option<Span>) {
        let b = &self.cx.bindings[first];
        let word = if kind == BindKind::Var { "var" } else { "let" };
        let what = match b.kind {
            BindKind::Parameter => "a parameter",
            BindKind::Let => "bound with `let`",
            BindKind::Var => "a `var`",
            BindKind::Other => "bound by a pattern",
        };
        let mut d = self.error(
            2004,
            p.span,
            format!("`{word} {}`", b.name),
            format!("a name not visible here, or `{} = ...` on a `var`", b.name),
            format!(
                "`{}` is bound again: it is already visible here, {what}, and a name is bound once",
                b.name
            ),
        );
        let mut edits = Vec::new();
        if b.kind == BindKind::Let
            && let Some(s) = b.statement
        {
            edits.push(Edit {
                span: Span::new(s.start, s.start + 3),
                replacement: "var".to_string(),
            });
        }
        let second = statement.map(|s| Edit {
            span: Span::new(s.start, p.span.start),
            replacement: String::new(),
        });
        match (b.kind, second) {
            (BindKind::Parameter, Some(_)) => {
                // `let n = ...` on a parameter: the copy's fix, with this binding an assignment to
                // the copy. Filled in at the end of the definition, when every use is known.
                let edit = Edit {
                    span: Span::new(statement.map_or(p.span.start, |s| s.start), p.span.end),
                    replacement: String::new(),
                };
                self.cx
                    .copies
                    .push((self.diagnostics.len(), first, vec![edit]));
            }
            (BindKind::Let | BindKind::Var, Some(e))
                if b.kind == BindKind::Var || !edits.is_empty() =>
            {
                edits.push(e);
                d.fix = Some(Fix {
                    edits,
                    title: format!(
                        "make the first `{}` a `var` and the second an assignment",
                        b.name
                    ),
                    applicability: Applicability::MaybeIncorrect,
                });
            }
            _ => d.notes.push(format!(
                "give the new value another name; `{}` cannot become a `var` where it is bound",
                b.name
            )),
        }
        self.diagnostics.push(d);
    }

    /// `in_tuple`: the target is one item of `(a, b) = ...`.
    fn assignment(&mut self, s: &Statement, target: &Expr, operator: Assignment, in_tuple: bool) {
        // `(a, b) = (b, a + b)`: each name is a target of its own.
        if operator == Assignment::Replace {
            match &target.kind {
                ExprKind::Tuple(items) => {
                    return items
                        .iter()
                        .for_each(|t| self.assignment(s, t, operator, true));
                }
                ExprKind::Parenthesised(inner) => {
                    return self.assignment(s, inner, operator, in_tuple);
                }
                _ => {}
            }
        }
        if let ExprKind::Reference(name) = &target.kind
            && operator == Assignment::Replace
        {
            let Some(i) = self.local(name) else {
                let d = self.undeclared(s, target, name, in_tuple);
                self.diagnostics.push(d);
                self.bind(name, target.id, target.span, BindKind::Let, Some(s.span));
                return;
            };
            let resolution = Resolution::Resolved(self.local_target(i));
            self.record(target.id, target.span, name.clone(), false, resolution);
            self.assigned(i, target.span);
            return;
        }
        self.expr(target);
        let mut root = target;
        loop {
            match &root.kind {
                ExprKind::Index { subject, .. } | ExprKind::Member { subject, .. } => {
                    root = subject
                }
                ExprKind::Parenthesised(inner) => root = inner,
                _ => break,
            }
        }
        if let ExprKind::Reference(name) = &root.kind
            && let Some(Use {
                resolution: Resolution::Resolved(Target::Local(id) | Target::Parameter(id)),
                ..
            }) = self.uses.get(&root.id)
        {
            let id = *id;
            if let Some(i) = self
                .cx
                .bindings
                .iter()
                .position(|b| b.id == id && &b.name == name)
            {
                self.assigned(i, root.span);
            }
        }
    }

    /// T2004 or T2008 for an assignment to the local `i`.
    fn assigned(&mut self, i: usize, span: Span) {
        let b = self.cx.bindings[i].clone();
        if b.kind != BindKind::Var {
            let what = match b.kind {
                BindKind::Parameter => "a parameter",
                BindKind::Let => "bound with `let`",
                _ => "bound by a pattern",
            };
            let mut d = self.error(
                2004,
                span,
                format!("an assignment to `{}`", b.name),
                "an assignment to a `var`",
                format!("`{}` is {what} and cannot be assigned", b.name),
            );
            if b.kind == BindKind::Let
                && let Some(s) = b.statement
            {
                d.fix = Some(Fix::one(
                    Span::new(s.start, s.start + 3),
                    "var",
                    format!("make `{}` a `var`", b.name),
                    Applicability::MaybeIncorrect,
                ));
            } else if b.kind == BindKind::Parameter {
                self.cx.copies.push((self.diagnostics.len(), i, Vec::new()));
            } else {
                d.notes.push(format!(
                    "a name bound by a pattern cannot become a `var`: copy it, `var {}_ = {}`",
                    b.name, b.name
                ));
            }
            self.diagnostics.push(d);
        } else if b.lambda < self.cx.lambda {
            let mut d = self.error(
                2008,
                span,
                format!("an assignment to `{}` in a lambda", b.name),
                "a lambda that assigns only its own names",
                format!(
                    "a lambda cannot assign to `{}`, a variable of the function around it: it holds a copy, and the assignment would be lost",
                    b.name
                ),
            );
            d.notes.push(
                "write the loop as `for`, or compute the value with a pipeline and bind it"
                    .to_string(),
            );
            self.diagnostics.push(d);
        }
    }

    /// T2011: `=` on a name never declared; the fix adds `let`.
    fn undeclared(&self, s: &Statement, target: &Expr, name: &str, in_tuple: bool) -> Diagnostic {
        let mut d = self.error(
            2011,
            target.span,
            format!("`{name} =` on a name never declared"),
            format!("`let {name} = ...` for a new name"),
            format!("`{name}` is assigned but was never declared: a new name takes `let`"),
        );
        let close: Vec<&Binding> = self
            .visible_bindings()
            .into_iter()
            .filter(|b| b.kind == BindKind::Var && distance(&b.name, name) <= 2)
            .collect();
        if in_tuple {
            // `let` before the statement would bind the other names of the tuple again.
            d.notes.push(format!(
                "declare it before this statement, `var {name} = ...`; a `let` here would bind every name of the tuple"
            ));
            return d;
        }
        // The scopes of the definition are its parameters and its body; any other is a block inside.
        let nested = self.cx.scopes.len() > 2;
        if nested {
            d.notes.push(format!(
                "`let` binds `{name}` until the end of this block only; to read it after, declare it before the block with `var`"
            ));
        }
        let applicability = if close.is_empty() && !nested {
            Applicability::Safe
        } else {
            for b in &close {
                d.notes.push(format!(
                    "or, to assign the `var` `{}`, write its name",
                    b.name
                ));
            }
            Applicability::MaybeIncorrect
        };
        d.fix = Some(Fix::one(
            Span::new(s.span.start, s.span.start),
            "let ",
            format!("write `let {name} =`"),
            applicability,
        ));
        d
    }

    fn visible_bindings(&self) -> Vec<&Binding> {
        let mut seen = HashSet::new();
        self.cx
            .scopes
            .iter()
            .rev()
            .flat_map(|s| s.iter().rev())
            .map(|&i| &self.cx.bindings[i])
            .filter(|b| seen.insert(b.name.clone()))
            .collect()
    }

    // -----------------------------------------------------------------------------------------
    // Expressions

    fn literal(&mut self, l: &Literal) {
        if let Literal::Text(parts) = l {
            for p in parts {
                if let TextPart::Interpolation(e) = p {
                    self.expr(e);
                }
            }
        }
    }

    fn expr(&mut self, e: &Expr) {
        match &e.kind {
            ExprKind::Reference(name) => self.short_value(e.id, e.span, name, false),
            ExprKind::Constructor(name) => self.constructor_path(e.id, e.span, &[name]),
            ExprKind::Literal(l) => self.literal(l),
            ExprKind::Hole(_) => {}
            ExprKind::LeadingMember(m) => {
                let name = match m {
                    Member::Field(f) | Member::Position(f) => format!(".{f}"),
                };
                self.record(e.id, e.span, name, false, Resolution::Field);
            }
            ExprKind::Member { .. } => self.member(e, false),
            ExprKind::Call { callee, args } => {
                match &callee.kind {
                    ExprKind::Reference(name) => {
                        self.cx.called.insert(name.clone());
                        self.short_value(callee.id, callee.span, name, true);
                    }
                    ExprKind::Member { .. } => self.member(callee, true),
                    _ => self.expr(callee),
                }
                for a in args {
                    self.expr(&a.value);
                }
            }
            ExprKind::Index { subject, index } => {
                self.expr(subject);
                self.expr(index);
            }
            ExprKind::With { subject, fields } => {
                self.expr(subject);
                for f in fields {
                    self.expr(&f.value);
                }
            }
            ExprKind::Unary { operand, .. } => self.expr(operand),
            ExprKind::Binary { left, right, .. } => {
                self.expr(left);
                self.expr(right);
            }
            ExprKind::Implies {
                premise,
                conclusion,
            } => {
                self.expr(premise);
                self.expr(conclusion);
            }
            ExprKind::Pipeline { subject, stage } => {
                self.expr(subject);
                if let StageKind::Call { path, args } = &stage.kind {
                    let parts = names_of(path);
                    if parts.len() == 1 {
                        self.cx.called.insert(parts[0].to_string());
                    }
                    let constructor = parts[parts.len() - 1]
                        .starts_with(|c: char| c.is_ascii_uppercase())
                        && self.local(parts[0]).is_none();
                    if constructor {
                        // `x |> Some`, `x |> Status.Held`: the stage builds a value.
                        self.constructor_path(stage.id, span_of(path), &parts);
                    } else {
                        self.value_path(stage.id, span_of(path), &parts, true);
                    }
                    for a in args.iter().flatten() {
                        self.expr(&a.value);
                    }
                }
            }
            ExprKind::Catch { subject, arms } => {
                self.expr(subject);
                self.arms(arms);
            }
            ExprKind::Try(inner) | ExprKind::Fail(inner) | ExprKind::Parenthesised(inner) => {
                self.expr(inner)
            }
            ExprKind::Tuple(items) | ExprKind::List(items) => {
                items.iter().for_each(|x| self.expr(x))
            }
            ExprKind::Map(pairs) => {
                for (k, v) in pairs {
                    self.expr(k);
                    self.expr(v);
                }
            }
            ExprKind::Block(b) => self.block(b),
            ExprKind::If {
                condition,
                then,
                otherwise,
            } => {
                self.expr(condition);
                self.block(then);
                match otherwise {
                    Some(Otherwise::Block(b)) => self.block(b),
                    Some(Otherwise::If(e)) => self.expr(e),
                    None => {}
                }
            }
            ExprKind::Match { subject, arms } => {
                self.expr(subject);
                self.arms(arms);
            }
            ExprKind::Lambda { params, body } => {
                self.cx.lambda += 1;
                self.open();
                match params {
                    LambdaParams::Single(n) => {
                        self.bind(&n.text, n.id, n.span, BindKind::Other, None)
                    }
                    LambdaParams::List(ps) => ps.iter().for_each(|p| self.lambda_param(p)),
                }
                self.expr(body);
                self.close();
                self.cx.lambda -= 1;
            }
        }
    }

    fn lambda_param(&mut self, p: &LambdaParam) {
        match &p.kind {
            LambdaParamKind::Name(n) => self.bind(n, p.id, p.span, BindKind::Other, None),
            LambdaParamKind::Tuple(ps) => ps.iter().for_each(|q| self.lambda_param(q)),
            LambdaParamKind::Parenthesised(q) => self.lambda_param(q),
        }
    }

    fn arms(&mut self, arms: &[Arm]) {
        for arm in arms {
            self.open();
            self.pattern(&arm.pattern, BindKind::Other, None);
            if let Some(g) = &arm.guard {
                self.expr(g);
            }
            self.expr(&arm.body);
            self.close();
        }
    }

    /// `a.b.c`, rooted at a name: a local makes each dot a field; anything else makes the dots a
    /// qualification, as far as a definition is named, and fields after it.
    fn member(&mut self, e: &Expr, called: bool) {
        let mut chain: Vec<(&Expr, &str)> = Vec::new();
        let mut root = e;
        while let ExprKind::Member {
            subject,
            member: Member::Field(f),
        } = &root.kind
        {
            chain.push((root, f.as_str()));
            root = subject;
        }
        if chain.is_empty() {
            // A position, `x.0`: always a field.
            if let ExprKind::Member {
                subject,
                member: Member::Position(p),
            } = &e.kind
            {
                self.expr(subject);
                let span = Span::new(e.span.end - p.len(), e.span.end);
                self.record(e.id, span, format!(".{p}"), false, Resolution::Field);
            }
            return;
        }
        chain.reverse();
        // How many links of the chain the name at its root takes; the rest are fields.
        let taken = match &root.kind {
            ExprKind::Reference(r) if self.local(r).is_none() => {
                self.qualified(root, &chain, r, called)
            }
            ExprKind::Reference(r) => {
                self.short_value(root.id, root.span, r, false);
                if let Some(i) = self.local(r)
                    && called
                {
                    self.hides(i, r, &chain);
                }
                0
            }
            ExprKind::Constructor(c) => self.type_variant(root, &chain, c),
            _ => {
                self.expr(root);
                0
            }
        };
        let last = chain.len() - 1;
        for (k, (node, f)) in chain.iter().enumerate().skip(taken) {
            let span = Span::new(node.span.end - f.len(), node.span.end);
            let resolution = if k == last && called {
                self.cx.called.insert(f.to_string());
                let functions = self.short_candidates(f);
                // An unknown root is one mistake, already reported: `slack` in `slack.post(...)`.
                let reported = self
                    .uses
                    .get(&root.id)
                    .is_some_and(|u| u.resolution == Resolution::Unknown);
                if functions.is_empty() && !self.fields.contains(*f) && !reported {
                    // No type here has a field `f` and no function is named `f`: no type of the
                    // subject could give `x.f(a)` a meaning. A suggestion is written after the
                    // dot, so a qualified name is none.
                    let mut candidates = self.value_suggestions();
                    candidates.retain(|(name, _)| !name.contains('.'));
                    self.unknown(node.id, span, f, f, candidates, true);
                    continue;
                }
                Resolution::FieldOrFunction(functions)
            } else {
                Resolution::Field
            };
            self.record(
                node.id,
                span,
                f.to_string(),
                k == last && called,
                resolution,
            );
        }
    }

    /// T2009 by a namespace: the local `r` is the root of a call that, without it, would call a
    /// definition.
    fn hides(&mut self, i: usize, r: &str, chain: &[(&Expr, &str)]) {
        let mut parts = vec![r];
        parts.extend(chain.iter().map(|(_, f)| *f));
        let q = joined(&parts);
        if self.namespaces.contains(r)
            && self
                .by_qualified
                .get(&q)
                .is_some_and(|&d| self.defs[d].is_value())
        {
            self.cx.hidden.push((i, q));
        }
    }

    /// The root `r` is not a local: the longest qualified name of a definition the chain spells.
    /// Returns how many links it took.
    fn qualified(&mut self, root: &Expr, chain: &[(&Expr, &str)], r: &str, called: bool) -> usize {
        let mut parts = vec![r];
        parts.extend(chain.iter().map(|(_, f)| *f));
        for k in (1..parts.len()).rev() {
            if let Some(&i) = self.by_qualified.get(&joined(&parts[..=k])) {
                let node = chain[k - 1].0;
                let span = Span::new(root.span.start, node.span.end);
                let is_called = called && k == parts.len() - 1;
                let target = self.defs[i].target();
                self.record(
                    node.id,
                    span,
                    joined(&parts[..=k]),
                    is_called,
                    Resolution::Resolved(target),
                );
                return k;
            }
        }
        if !self.namespaces.contains(r) {
            // Not a namespace: the root is a short name, and the rest are fields of it.
            self.short_value(root.id, root.span, r, false);
            return 0;
        }
        // A namespace with no such definition: the first link past the namespace is unknown.
        let mut j = 0;
        while j + 1 < parts.len() && self.namespaces.contains(&joined(&parts[..=j + 1])) {
            j += 1;
        }
        let k = (j + 1).min(parts.len() - 1);
        let node = chain[k - 1].0;
        let span = Span::new(root.span.start, node.span.end);
        let namespace: Vec<String> = parts[..=j].iter().map(|s| s.to_string()).collect();
        let name = joined(&parts[..=k]);
        let candidates: Vec<(String, String)> = self
            .defs
            .iter()
            .filter(|d| {
                !matches!(d.kind, DefKind::Variant { .. })
                    && (d.namespace == namespace || d.name == parts[k])
            })
            .map(|d| (d.qualified.clone(), d.shown.clone()))
            .collect();
        let is_called = called && k == parts.len() - 1;
        self.unknown(node.id, span, &name, parts[k], candidates, is_called);
        k
    }

    /// `Type.Variant`, rooted at a constructor. Returns how many links it took.
    fn type_variant(&mut self, root: &Expr, chain: &[(&Expr, &str)], c: &str) -> usize {
        let (node, f) = chain[0];
        let span = Span::new(root.span.start, node.span.end);
        let path = [c, f];
        if self.type_candidates(c).is_empty() && language_type(c).is_none() {
            self.constructor_path(root.id, root.span, &[c]);
            return 0;
        }
        self.constructor_path(node.id, span, &path);
        1
    }

    /// A value named by a path: one name, short, or a qualified one (a stage, a plan).
    fn value_path(&mut self, id: NodeId, span: Span, parts: &[&str], called: bool) {
        if parts.len() == 1 {
            return self.short_value(id, span, parts[0], called);
        }
        let q = joined(parts);
        if let Some(i) = self.local(parts[0]) {
            self.cx.bindings[i].read = true;
            self.record(id, span, q, called, Resolution::Field);
            return;
        }
        if let Some(&i) = self.by_qualified.get(&q) {
            let target = self.defs[i].target();
            self.record(id, span, q, called, Resolution::Resolved(target));
            return;
        }
        let namespace: Vec<String> = parts[..parts.len() - 1]
            .iter()
            .map(|s| s.to_string())
            .collect();
        let candidates: Vec<(String, String)> = self
            .defs
            .iter()
            .filter(|d| {
                d.is_value() && (d.namespace == namespace || d.name == parts[parts.len() - 1])
            })
            .map(|d| (d.qualified.clone(), d.shown.clone()))
            .collect();
        self.unknown(id, span, &q, parts[parts.len() - 1], candidates, called);
    }

    /// What a short value name can be, without diagnostics: for `x.f(a)`.
    fn short_candidates(&self, name: &str) -> Vec<Target> {
        if let Some(i) = self.local(name) {
            return vec![self.local_target(i)];
        }
        if let Some(d) = self
            .defs
            .iter()
            .find(|d| d.is_value() && d.name == name && d.namespace == self.cx.namespace)
        {
            return vec![d.target()];
        }
        if let Some(e) = prelude(name) {
            return vec![Target::Prelude(e.name)];
        }
        self.defs
            .iter()
            .filter(|d| d.is_value() && d.name == name)
            .map(|d| d.target())
            .collect()
    }

    /// A short value name, in the order of TRAMA-02 §2: a local, a definition of the same
    /// namespace, the prelude, then a definition of another namespace when exactly one has it.
    fn short_value(&mut self, id: NodeId, span: Span, name: &str, called: bool) {
        if let Some(i) = self.local(name) {
            self.cx.bindings[i].read = true;
            let target = self.local_target(i);
            return self.record(
                id,
                span,
                name.to_string(),
                called,
                Resolution::Resolved(target),
            );
        }
        let same = self
            .defs
            .iter()
            .find(|d| d.is_value() && d.name == name && d.namespace == self.cx.namespace)
            .map(|d| d.target());
        if let Some(t) = same {
            return self.record(id, span, name.to_string(), called, Resolution::Resolved(t));
        }
        if let Some(e) = prelude(name) {
            return self.record(
                id,
                span,
                name.to_string(),
                called,
                Resolution::Resolved(Target::Prelude(e.name)),
            );
        }
        let others: Vec<&Def> = self
            .defs
            .iter()
            .filter(|d| d.is_value() && d.name == name)
            .collect();
        match others.as_slice() {
            [one] => {
                let t = one.target();
                self.record(id, span, name.to_string(), called, Resolution::Resolved(t))
            }
            [] => {
                let candidates = self.value_suggestions();
                self.unknown(id, span, name, name, candidates, called)
            }
            many => {
                let qualified: Vec<String> = many.iter().map(|d| d.qualified.clone()).collect();
                let mut d = self.error(
                    2001,
                    span,
                    format!("`{name}`"),
                    "one of the qualified names",
                    format!(
                        "`{name}` is defined in {} namespaces: write it qualified",
                        many.len()
                    ),
                );
                d.notes = many.iter().map(|d| d.shown.clone()).collect();
                self.diagnostics.push(d);
                self.record(
                    id,
                    span,
                    name.to_string(),
                    called,
                    Resolution::Ambiguous(qualified),
                );
            }
        }
    }

    /// Every value name visible here, with how a suggestion shows it, in order: locals from the
    /// innermost, definitions of the namespace, the prelude, definitions of other namespaces.
    fn value_suggestions(&self) -> Vec<(String, String)> {
        let mut out = Vec::new();
        for b in self.visible_bindings() {
            let shown = match b.kind {
                BindKind::Parameter => match &b.ty {
                    Some(t) => format!("{}: {t}, a parameter", b.name),
                    None => format!("{}, a parameter", b.name),
                },
                _ => format!("{}, a local", b.name),
            };
            out.push((b.name.clone(), shown));
        }
        for d in self
            .defs
            .iter()
            .filter(|d| d.is_value() && d.namespace == self.cx.namespace)
        {
            out.push((d.name.clone(), d.shown.clone()));
        }
        for e in ENTRIES {
            out.push((e.name.to_string(), prelude_shown(e)));
        }
        for d in self
            .defs
            .iter()
            .filter(|d| d.is_value() && d.namespace != self.cx.namespace)
        {
            let unique = self
                .defs
                .iter()
                .filter(|o| o.is_value() && o.name == d.name)
                .count()
                == 1;
            let name = if unique {
                d.name.clone()
            } else {
                d.qualified.clone()
            };
            out.push((name, d.shown.clone()));
        }
        out
    }

    /// T2002, with the closest of `candidates` as notes and the closest as the fix. `word` is
    /// the part of the name compared.
    fn unknown(
        &mut self,
        id: NodeId,
        span: Span,
        name: &str,
        word: &str,
        candidates: Vec<(String, String)>,
        called: bool,
    ) {
        let close = closest(word, candidates);
        let mut d = self.error(
            2002,
            span,
            format!("`{name}`"),
            "a local, a definition or a name of the prelude",
            format!("unknown name `{name}`: nothing visible here has it"),
        );
        d.notes = close.iter().map(|(_, shown)| shown.clone()).collect();
        if let Some((best, _)) = close.first() {
            d.fix = Some(Fix::one(
                span,
                best.clone(),
                format!("write `{best}`"),
                Applicability::MaybeIncorrect,
            ));
        }
        self.diagnostics.push(d);
        self.record(id, span, name.to_string(), called, Resolution::Unknown);
    }

    // -----------------------------------------------------------------------------------------
    // Constructors and types

    /// The types a short type name can be, from this namespace: the namespace's own, else the
    /// one of another namespace if it is the only one.
    fn type_candidates(&self, name: &str) -> Vec<&Def> {
        let same: Vec<&Def> = self
            .defs
            .iter()
            .filter(|d| d.is_type() && d.name == name && d.namespace == self.cx.namespace)
            .collect();
        if !same.is_empty() {
            return same;
        }
        self.defs
            .iter()
            .filter(|d| d.is_type() && d.name == name)
            .collect()
    }

    /// A constructor named by a path: `Paid`, `Status.Paid`, `shop.Status.Paid`, `Some`.
    fn constructor_path(&mut self, id: NodeId, span: Span, parts: &[&str]) {
        let name = joined(parts);
        if parts.len() == 1 {
            let c = parts[0];
            let mut targets: Vec<Target> = LANGUAGE_VARIANTS
                .iter()
                .filter(|(n, _)| *n == c)
                .map(|(n, t)| Target::LanguageVariant { ty: t, name: n })
                .collect();
            targets.extend(
                self.defs
                    .iter()
                    .filter(|d| d.is_constructor() && d.name == c)
                    .map(|d| d.target()),
            );
            return match targets.len() {
                0 => {
                    let candidates = self.constructor_suggestions();
                    self.unknown(id, span, &name, c, candidates, false)
                }
                1 => self.record(
                    id,
                    span,
                    name,
                    false,
                    Resolution::Resolved(targets.remove(0)),
                ),
                _ => self.record(id, span, name, false, Resolution::OneOf(targets)),
            };
        }
        if let Some(&i) = self.by_qualified.get(&name)
            && self.defs[i].is_constructor()
        {
            let t = self.defs[i].target();
            return self.record(id, span, name, false, Resolution::Resolved(t));
        }
        let (ty, variant) = (parts[parts.len() - 2], parts[parts.len() - 1]);
        if parts.len() == 2 {
            if let Some((n, t)) = LANGUAGE_VARIANTS
                .iter()
                .find(|(n, t)| *t == ty && *n == variant)
            {
                return self.record(
                    id,
                    span,
                    name,
                    false,
                    Resolution::Resolved(Target::LanguageVariant { ty: t, name: n }),
                );
            }
            let types: Vec<String> = self
                .type_candidates(ty)
                .iter()
                .map(|d| d.qualified.clone())
                .collect();
            if let [q] = types.as_slice()
                && let Some(&i) = self.by_qualified.get(&format!("{q}.{variant}"))
            {
                let t = self.defs[i].target();
                return self.record(id, span, name, false, Resolution::Resolved(t));
            }
        }
        let owner: Vec<String> = if parts.len() == 2 {
            self.type_candidates(ty)
                .iter()
                .map(|d| d.qualified.clone())
                .collect()
        } else {
            vec![joined(&parts[..parts.len() - 1])]
        };
        let mut candidates: Vec<(String, String)> = self
            .defs
            .iter()
            .filter(|d| matches!(&d.kind, DefKind::Variant { ty } if owner.contains(ty)))
            .map(|d| {
                (
                    format!("{}.{}", joined(&parts[..parts.len() - 1]), d.name),
                    d.shown.clone(),
                )
            })
            .collect();
        candidates.extend(
            LANGUAGE_VARIANTS
                .iter()
                .filter(|(_, t)| *t == ty)
                .map(|(n, t)| (format!("{t}.{n}"), format!("{n}, a variant of {t}"))),
        );
        self.unknown(id, span, &name, variant, candidates, false);
    }

    fn constructor_suggestions(&self) -> Vec<(String, String)> {
        let mut out: Vec<(String, String)> = self
            .defs
            .iter()
            .filter(|d| d.is_constructor())
            .map(|d| (d.name.clone(), d.shown.clone()))
            .collect();
        out.extend(
            LANGUAGE_VARIANTS
                .iter()
                .map(|(n, t)| (n.to_string(), format!("{n}, a variant of {t}"))),
        );
        out
    }

    fn ty(&mut self, t: &Type) {
        match &t.kind {
            TypeKind::Named {
                namespaces,
                name,
                args,
            } => {
                let mut parts = names_of(namespaces);
                parts.push(&name.text);
                let span = Span::new(t.span.start, name.span.end);
                self.type_name(t.id, span, &parts);
                args.iter().for_each(|a| self.ty(a));
            }
            TypeKind::Variable(_) => {}
            TypeKind::List(inner) => self.ty(inner),
            TypeKind::Tuple(items) => items.iter().for_each(|i| self.ty(i)),
            TypeKind::Function {
                params,
                result,
                effects,
            } => {
                params.iter().for_each(|p| self.ty(p));
                self.ty(result);
                if let Some(row) = effects {
                    self.effects(row);
                }
            }
        }
    }

    fn type_name(&mut self, id: NodeId, span: Span, parts: &[&str]) {
        let name = joined(parts);
        if parts.len() > 1 {
            if let Some(&i) = self.by_qualified.get(&name)
                && self.defs[i].is_type()
            {
                return self.record(
                    id,
                    span,
                    name,
                    false,
                    Resolution::Resolved(Target::Definition(self.defs[i].qualified.clone())),
                );
            }
            let namespace: Vec<String> = parts[..parts.len() - 1]
                .iter()
                .map(|s| s.to_string())
                .collect();
            let candidates = self
                .defs
                .iter()
                .filter(|d| d.is_type() && d.namespace == namespace)
                .map(|d| (d.qualified.clone(), d.shown.clone()))
                .collect();
            return self.unknown(id, span, &name, parts[parts.len() - 1], candidates, false);
        }
        if let Some(t) = language_type(&name) {
            return self.record(
                id,
                span,
                name,
                false,
                Resolution::Resolved(Target::LanguageType(t)),
            );
        }
        let candidates: Vec<String> = self
            .type_candidates(&name)
            .iter()
            .map(|d| d.qualified.clone())
            .collect();
        match candidates.as_slice() {
            [q] => {
                let q = q.clone();
                self.record(
                    id,
                    span,
                    name,
                    false,
                    Resolution::Resolved(Target::Definition(q)),
                )
            }
            [] => {
                let mut visible: Vec<(String, String)> = LANGUAGE_TYPES
                    .iter()
                    .map(|t| (t.to_string(), format!("{t}, a type of the language")))
                    .collect();
                visible.extend(
                    self.defs
                        .iter()
                        .filter(|d| d.is_type())
                        .map(|d| (d.name.clone(), d.shown.clone())),
                );
                self.unknown(id, span, &name, &name, visible, false)
            }
            many => {
                let mut d = self.error(
                    2001,
                    span,
                    format!("`{name}`"),
                    "one of the qualified names",
                    format!(
                        "the type `{name}` is defined in {} namespaces: write it qualified",
                        many.len()
                    ),
                );
                d.notes = many.iter().map(|q| format!("type {q}")).collect();
                self.diagnostics.push(d);
                let many = many.to_vec();
                self.record(id, span, name, false, Resolution::Ambiguous(many));
            }
        }
    }
}

// ---------------------------------------------------------------------------------------------
// Closeness

/// The edit distance with adjacent transpositions (optimal string alignment), by character and
/// ignoring case, so that `lenght` is one step from `length` and `paid` none from `Paid`.
pub fn distance(a: &str, b: &str) -> usize {
    let a: Vec<char> = a.to_lowercase().chars().collect();
    let b: Vec<char> = b.to_lowercase().chars().collect();
    let mut d = vec![vec![0usize; b.len() + 1]; a.len() + 1];
    for (i, row) in d.iter_mut().enumerate() {
        row[0] = i;
    }
    for (j, cell) in d[0].iter_mut().enumerate() {
        *cell = j;
    }
    for i in 1..=a.len() {
        for j in 1..=b.len() {
            let cost = usize::from(a[i - 1] != b[j - 1]);
            let mut best = (d[i - 1][j] + 1)
                .min(d[i][j - 1] + 1)
                .min(d[i - 1][j - 1] + cost);
            if i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1] {
                best = best.min(d[i - 2][j - 2] + 1);
            }
            d[i][j] = best;
        }
    }
    d[a.len()][b.len()]
}

/// The candidates close enough to `word` to suggest, closest first, at most five; ties keep the
/// order given (locals, the namespace, the prelude in the order of its data file, the rest). A
/// name appears once. Close enough is within a third of the length of `word` (at least one edit),
/// or one name starting with the other, of three characters or more: `len` for `lenght`.
fn closest(word: &str, candidates: Vec<(String, String)>) -> Vec<(String, String)> {
    let bound = word.chars().count().div_ceil(3).max(1);
    let short = |name: &str| name.rsplit('.').next().unwrap_or(name).to_string();
    let prefix = |a: &str, b: &str| {
        let (a, b) = (a.to_lowercase(), b.to_lowercase());
        a.len().min(b.len()) >= 3 && (a.starts_with(&b) || b.starts_with(&a))
    };
    let mut seen = HashSet::new();
    let mut scored: Vec<(usize, usize, (String, String))> = candidates
        .into_iter()
        .filter(|(name, _)| seen.insert(name.clone()))
        .enumerate()
        .map(|(order, c)| (distance(word, &short(&c.0)), order, c))
        .filter(|(d, _, c)| *d <= bound || prefix(word, &short(&c.0)))
        .collect();
    scored.sort_by_key(|(d, order, _)| (*d, *order));
    scored
        .into_iter()
        .take(MAX_SUGGESTIONS)
        .map(|(_, _, c)| c)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn distance_counts_a_swap_as_one() {
        assert_eq!(distance("lenght", "length"), 1);
        assert_eq!(distance("lenght", "len"), 3);
        assert_eq!(distance("paid", "Paid"), 0);
        assert_eq!(distance("", "abc"), 3);
    }

    #[test]
    fn closest_keeps_five_in_order() {
        let c: Vec<(String, String)> = ["ab", "ac", "ad", "ae", "af", "ag", "zz"]
            .iter()
            .map(|n| (n.to_string(), n.to_string()))
            .collect();
        let got: Vec<String> = closest("a", c).into_iter().map(|x| x.0).collect();
        assert_eq!(got, ["ab", "ac", "ad", "ae", "af"]);
    }
}
