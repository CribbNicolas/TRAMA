//! The tree: what a text says, at the level of constructs (T-003).
//!
//! It records what was written and rewrites nothing: a pipeline is a pipeline, an argument that
//! starts with a dot is one, a return type left out is absent, parentheses are a node. It holds no
//! spelling: the names of its types and variants say what a thing means, and nothing here knows
//! which characters or words wrote it. That knowledge is in the parser and the printer alone, so a
//! change of spelling (TRAMA-00, rule 4) changes those two and nothing built on the tree.
//!
//! Every node has an id, unique within one parsed text, and a span. Later passes keep what they
//! learn in tables keyed by id and leave the tree alone.

use crate::source::Span;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct NodeId(pub u32);

/// A whole text: its items in order.
#[derive(Clone, Debug, PartialEq)]
pub struct Program {
    pub items: Vec<Item>,
}

/// A word that names something: a binding, a field, a type, a variant, a namespace.
#[derive(Clone, Debug, PartialEq)]
pub struct Name {
    pub id: NodeId,
    pub span: Span,
    pub text: String,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Item {
    pub id: NodeId,
    pub span: Span,
    /// The documentation comments directly above a definition, each without its marker.
    pub docs: Vec<String>,
    pub kind: ItemKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum ItemKind {
    Function(Callable),
    Law(Callable),
    Tool(Callable),
    Type(TypeDefinition),
    Plan(Plan),
    Statement(Statement),
    /// An item that failed to parse; the parser went on after it.
    Hole,
}

/// A function, a law or a tool.
#[derive(Clone, Debug, PartialEq)]
pub struct Callable {
    /// The name, with the namespaces before it.
    pub path: Vec<Name>,
    pub params: Vec<Param>,
    /// Absent for a law, which has none.
    pub result: Option<Type>,
    pub effects: Option<EffectRow>,
    /// Absent for a tool, which has none.
    pub body: Option<Body>,
}

#[derive(Clone, Debug, PartialEq)]
pub enum Body {
    /// One expression, given after the header.
    Expression(Expr),
    Block(Block),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Param {
    pub id: NodeId,
    pub span: Span,
    pub name: Name,
    pub ty: Type,
}

/// The effects a callable or a function type may have.
#[derive(Clone, Debug, PartialEq)]
pub struct EffectRow {
    pub id: NodeId,
    pub span: Span,
    pub effects: Vec<Effect>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Effect {
    pub id: NodeId,
    pub span: Span,
    pub kind: EffectKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum EffectKind {
    /// The callable can fail, with a value of this type.
    Failure(Type),
    /// A capability, by its name and namespaces.
    Capability(Vec<Name>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Type {
    pub id: NodeId,
    pub span: Span,
    pub kind: TypeKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum TypeKind {
    /// A named type, with the namespaces before it and its arguments.
    Named {
        namespaces: Vec<Name>,
        name: Name,
        args: Vec<Type>,
    },
    /// A type variable, or a path of lower-case names that ends in one.
    Variable(Vec<Name>),
    /// A list of values of one type.
    List(Box<Type>),
    /// A tuple; with no items, the type of no value.
    Tuple(Vec<Type>),
    Function {
        params: Vec<Type>,
        result: Box<Type>,
        effects: Option<EffectRow>,
    },
}

#[derive(Clone, Debug, PartialEq)]
pub struct TypeDefinition {
    pub namespaces: Vec<Name>,
    pub name: Name,
    pub params: Vec<Name>,
    pub body: TypeBody,
}

#[derive(Clone, Debug, PartialEq)]
pub enum TypeBody {
    Record(Vec<Field>),
    /// Another name for a type.
    Alias(Type),
    /// A new type with the representation of another.
    Distinct(Type),
    Sum(Vec<Variant>),
}

/// A field of a record or of a variant.
#[derive(Clone, Debug, PartialEq)]
pub struct Field {
    pub id: NodeId,
    pub span: Span,
    pub name: Name,
    pub ty: Type,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Variant {
    pub id: NodeId,
    pub span: Span,
    pub name: Name,
    pub payload: Payload,
}

#[derive(Clone, Debug, PartialEq)]
pub enum Payload {
    None,
    Fields(Vec<Field>),
    /// Values by position; possibly none, written as an empty list.
    Positional(Vec<Type>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Plan {
    pub path: Vec<Name>,
    pub entries: Vec<PlanEntry>,
}

/// Directives for some targets of a plan.
#[derive(Clone, Debug, PartialEq)]
pub struct PlanEntry {
    pub id: NodeId,
    pub span: Span,
    pub targets: Vec<PlanTarget>,
    pub directives: Vec<Directive>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct PlanTarget {
    pub id: NodeId,
    pub span: Span,
    pub name: Name,
    /// Which occurrence of the name, as written.
    pub occurrence: Option<String>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Directive {
    pub id: NodeId,
    pub span: Span,
    pub name: Name,
    pub args: Option<Vec<Argument>>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Block {
    pub id: NodeId,
    pub span: Span,
    pub statements: Vec<Statement>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Statement {
    pub id: NodeId,
    pub span: Span,
    pub kind: StatementKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum StatementKind {
    /// A binding. `mutable` is a variable, which binds one name.
    Binding {
        mutable: bool,
        pattern: Pattern,
        value: Expr,
    },
    Assignment {
        target: Expr,
        operator: Assignment,
        value: Expr,
    },
    For {
        pattern: Pattern,
        iterable: Expr,
        body: Block,
    },
    While {
        condition: Expr,
        body: Block,
    },
    Return(Option<Expr>),
    Break,
    Continue,
    Expression(Expr),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Assignment {
    Replace,
    Add,
    Subtract,
    Multiply,
    Divide,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Expr {
    pub id: NodeId,
    pub span: Span,
    pub kind: ExprKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum ExprKind {
    /// A binding or a function, by name.
    Reference(String),
    /// A constructor or a type, by name.
    Constructor(String),
    Literal(Literal),
    /// A value still to be written, with its label if it has one.
    Hole(Option<String>),
    /// A member of the argument, in an argument that starts with one: the argument is then a
    /// function of one value.
    LeadingMember(Member),
    Member {
        subject: Box<Expr>,
        member: Member,
    },
    Call {
        callee: Box<Expr>,
        args: Vec<Argument>,
    },
    Index {
        subject: Box<Expr>,
        index: Box<Expr>,
    },
    /// The subject with some fields replaced.
    With {
        subject: Box<Expr>,
        fields: Vec<Argument>,
    },
    Unary {
        operator: Unary,
        operand: Box<Expr>,
    },
    Binary {
        operator: Binary,
        left: Box<Expr>,
        right: Box<Expr>,
    },
    Implies {
        premise: Box<Expr>,
        conclusion: Box<Expr>,
    },
    /// The subject passed to the stage as its first argument.
    Pipeline {
        subject: Box<Expr>,
        stage: Stage,
    },
    /// Failures of the subject handled by the arms.
    Catch {
        subject: Box<Expr>,
        arms: Vec<Arm>,
    },
    /// The expression's failure passed on to the caller.
    Try(Box<Expr>),
    Fail(Box<Expr>),
    Parenthesised(Box<Expr>),
    Tuple(Vec<Expr>),
    List(Vec<Expr>),
    Map(Vec<(Expr, Expr)>),
    Block(Block),
    If {
        condition: Box<Expr>,
        then: Block,
        otherwise: Option<Otherwise>,
    },
    Match {
        subject: Box<Expr>,
        arms: Vec<Arm>,
    },
    Lambda {
        params: LambdaParams,
        body: Box<Expr>,
    },
}

#[derive(Clone, Debug, PartialEq)]
pub enum Literal {
    Integer(String),
    Decimal(String),
    Duration(String),
    Boolean(bool),
    Text(Vec<TextPart>),
}

/// A part of a string: text with its escapes decoded, or an interpolated expression.
#[derive(Clone, Debug, PartialEq)]
pub enum TextPart {
    Text(String),
    Interpolation(Expr),
}

/// What follows the dot of a member: a field, or a position in a tuple.
#[derive(Clone, Debug, PartialEq)]
pub enum Member {
    Field(String),
    Position(String),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Argument {
    pub id: NodeId,
    pub span: Span,
    pub label: Option<Name>,
    /// Whether the value starts with a member of the argument (`ExprKind::LeadingMember`).
    pub implicit: bool,
    pub value: Expr,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Unary {
    Negate,
    Not,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Binary {
    Or,
    And,
    Equal,
    NotEqual,
    Less,
    LessOrEqual,
    Greater,
    GreaterOrEqual,
    Add,
    Subtract,
    Multiply,
    Divide,
    Remainder,
}

/// The right side of a pipeline.
#[derive(Clone, Debug, PartialEq)]
pub struct Stage {
    pub id: NodeId,
    pub span: Span,
    pub kind: StageKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum StageKind {
    /// A function by its path, with the arguments that follow the subject.
    Call {
        path: Vec<Name>,
        args: Option<Vec<Argument>>,
    },
    /// A stage still to be written, with its label if it has one.
    Hole(Option<String>),
}

#[derive(Clone, Debug, PartialEq)]
pub enum Otherwise {
    Block(Block),
    If(Box<Expr>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Arm {
    pub id: NodeId,
    pub span: Span,
    pub pattern: Pattern,
    pub guard: Option<Expr>,
    pub body: Expr,
}

#[derive(Clone, Debug, PartialEq)]
pub enum LambdaParams {
    /// One parameter, a name, with nothing around it.
    Single(Name),
    /// A list of parameters, each a name or a tuple of them.
    List(Vec<LambdaParam>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct LambdaParam {
    pub id: NodeId,
    pub span: Span,
    pub kind: LambdaParamKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum LambdaParamKind {
    Name(String),
    Tuple(Vec<LambdaParam>),
    Parenthesised(Box<LambdaParam>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Pattern {
    pub id: NodeId,
    pub span: Span,
    pub kind: PatternKind,
}

#[derive(Clone, Debug, PartialEq)]
pub enum PatternKind {
    /// A name, which binds the value; `_` binds nothing.
    Binding(String),
    Literal {
        negative: bool,
        value: Literal,
    },
    /// A variant or a record, by its path, with the patterns of its fields.
    Constructor {
        path: Vec<Name>,
        fields: Option<Vec<FieldPattern>>,
    },
    Tuple(Vec<Pattern>),
}

#[derive(Clone, Debug, PartialEq)]
pub struct FieldPattern {
    pub id: NodeId,
    pub span: Span,
    pub label: Option<Name>,
    pub pattern: Pattern,
}
