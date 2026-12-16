//! The shapes of the expressions of a tree, as `tools/check_parser.py` compares them with the
//! reference's (T-003).
//!
//! The reference builds a small tuple for every expression and keeps less than the tree: no
//! operator of a comparison or a unary, nothing inside a block, a list, an `if` or a `match`, no
//! literal's value. A shape is the tree projected onto what the reference keeps, written as text.
//! `shapes` lists, in the order the reference finishes them, the shape of every expression it reads
//! with its `expr()` at the lowest binding power, so that a difference of precedence, of
//! associativity or of where an expression ends shows as a difference of shape.

use trama_core::tree::*;

pub fn shapes(program: &Program) -> Vec<String> {
    let mut walk = Walk { out: Vec::new() };
    for item in &program.items {
        match &item.kind {
            ItemKind::Function(c) | ItemKind::Law(c) | ItemKind::Tool(c) => match &c.body {
                Some(Body::Expression(e)) => walk.slot(e),
                Some(Body::Block(b)) => walk.block(b),
                None => {}
            },
            ItemKind::Plan(p) => {
                for entry in &p.entries {
                    for d in &entry.directives {
                        for a in d.args.iter().flatten() {
                            walk.slot(&a.value);
                        }
                    }
                }
            }
            ItemKind::Statement(s) => walk.statement(s),
            ItemKind::Type(_) | ItemKind::Hole => {}
        }
    }
    walk.out
}

struct Walk {
    out: Vec<String>,
}

impl Walk {
    /// An expression the reference reads with `expr()` at the lowest binding power.
    fn slot(&mut self, e: &Expr) {
        self.inside(e);
        self.out.push(shape(e));
    }

    fn block(&mut self, b: &Block) {
        for s in &b.statements {
            self.statement(s);
        }
    }

    fn statement(&mut self, s: &Statement) {
        match &s.kind {
            StatementKind::Binding { value, .. } => self.slot(value),
            StatementKind::Assignment { target, value, .. } => {
                self.slot(target);
                self.slot(value);
            }
            StatementKind::For { iterable, body, .. } => {
                self.slot(iterable);
                self.block(body);
            }
            StatementKind::While { condition, body } => {
                self.slot(condition);
                self.block(body);
            }
            StatementKind::Return(Some(v)) => self.slot(v),
            StatementKind::Expression(e) => self.slot(e),
            StatementKind::Return(None) | StatementKind::Break | StatementKind::Continue => {}
        }
    }

    fn arms(&mut self, arms: &[Arm]) {
        for arm in arms {
            if let Some(g) = &arm.guard {
                self.slot(g);
            }
            self.slot(&arm.body);
        }
    }

    fn args(&mut self, args: &[Argument]) {
        for a in args {
            self.slot(&a.value);
        }
    }

    fn param(&mut self, p: &LambdaParam) {
        match &p.kind {
            LambdaParamKind::Name(_) => {}
            LambdaParamKind::Tuple(items) => items.iter().for_each(|i| self.param(i)),
            LambdaParamKind::Parenthesised(inner) => self.param(inner),
        }
        self.out.push(param_shape(p));
    }

    /// The expressions inside `e` that the reference reads at the lowest binding power.
    fn inside(&mut self, e: &Expr) {
        match &e.kind {
            ExprKind::Literal(Literal::Text(parts)) => {
                for part in parts {
                    if let TextPart::Interpolation(inner) = part {
                        self.slot(inner);
                    }
                }
            }
            ExprKind::Member { subject, .. } => self.inside(subject),
            ExprKind::Call { callee, args } => {
                self.inside(callee);
                self.args(args);
            }
            ExprKind::Index { subject, index } => {
                self.inside(subject);
                self.slot(index);
            }
            ExprKind::With { subject, fields } => {
                self.inside(subject);
                self.args(fields);
            }
            ExprKind::Unary { operand: x, .. } | ExprKind::Fail(x) | ExprKind::Try(x) => {
                self.inside(x)
            }
            ExprKind::Binary { left, right, .. } => {
                self.inside(left);
                self.inside(right);
            }
            ExprKind::Implies {
                premise,
                conclusion,
            } => {
                self.inside(premise);
                self.inside(conclusion);
            }
            ExprKind::Pipeline { subject, stage } => {
                self.inside(subject);
                if let StageKind::Call {
                    args: Some(args), ..
                } = &stage.kind
                {
                    self.args(args);
                }
            }
            ExprKind::Catch { subject, arms } => {
                self.inside(subject);
                self.arms(arms);
            }
            ExprKind::Parenthesised(inner) => self.slot(inner),
            ExprKind::Tuple(items) | ExprKind::List(items) => {
                items.iter().for_each(|i| self.slot(i))
            }
            ExprKind::Map(pairs) => {
                for (k, v) in pairs {
                    self.slot(k);
                    self.slot(v);
                }
            }
            ExprKind::Block(b) => self.block(b),
            ExprKind::If {
                condition,
                then,
                otherwise,
            } => {
                self.slot(condition);
                self.block(then);
                match otherwise {
                    Some(Otherwise::Block(b)) => self.block(b),
                    Some(Otherwise::If(e)) => self.inside(e),
                    None => {}
                }
            }
            ExprKind::Match { subject, arms } => {
                self.slot(subject);
                self.arms(arms);
            }
            ExprKind::Lambda { params, body } => {
                if let LambdaParams::List(list) = params {
                    list.iter().for_each(|p| self.param(p));
                }
                self.slot(body);
            }
            ExprKind::Reference(_)
            | ExprKind::Constructor(_)
            | ExprKind::Literal(_)
            | ExprKind::Hole(_)
            | ExprKind::LeadingMember(_) => {}
        }
    }
}

fn member(m: &Member) -> &str {
    match m {
        Member::Field(t) | Member::Position(t) => t,
    }
}

fn args_shape(args: &[Argument]) -> String {
    args.iter()
        .map(|a| {
            let value = if a.implicit {
                format!("(impl {})", shape(&a.value))
            } else {
                shape(&a.value)
            };
            match &a.label {
                Some(l) => format!(" {}={value}", l.text),
                None => format!(" {value}"),
            }
        })
        .collect()
}

fn param_shape(p: &LambdaParam) -> String {
    match &p.kind {
        LambdaParamKind::Name(n) => format!("n:{n}"),
        LambdaParamKind::Tuple(items) => {
            let inner: String = items
                .iter()
                .map(|i| format!(" {}", param_shape(i)))
                .collect();
            format!("(tuple{inner})")
        }
        LambdaParamKind::Parenthesised(inner) => param_shape(inner),
    }
}

/// What the reference keeps of an expression.
pub fn shape(e: &Expr) -> String {
    match &e.kind {
        ExprKind::Reference(t) => format!("n:{t}"),
        ExprKind::Constructor(t) => format!("c:{t}"),
        ExprKind::Literal(_) => "lit".into(),
        ExprKind::Hole(_) => "?".into(),
        ExprKind::LeadingMember(m) => format!("(. n:<implicit> {})", member(m)),
        ExprKind::Member { subject, member: m } => format!("(. {} {})", shape(subject), member(m)),
        ExprKind::Call { callee, args } => format!("(call {}{})", shape(callee), args_shape(args)),
        ExprKind::Index { subject, .. } => format!("(index {})", shape(subject)),
        ExprKind::With { subject, .. } => format!("(with {})", shape(subject)),
        ExprKind::Unary { operand, .. } => format!("(unary {})", shape(operand)),
        ExprKind::Binary {
            operator,
            left,
            right,
        } => {
            let op = match operator {
                Binary::Equal
                | Binary::NotEqual
                | Binary::Less
                | Binary::LessOrEqual
                | Binary::Greater
                | Binary::GreaterOrEqual => "cmp",
                Binary::Or => "||",
                Binary::And => "&&",
                Binary::Add => "+",
                Binary::Subtract => "-",
                Binary::Multiply => "*",
                Binary::Divide => "/",
                Binary::Remainder => "%",
            };
            format!("({op} {} {})", shape(left), shape(right))
        }
        ExprKind::Implies {
            premise,
            conclusion,
        } => format!("(implies {} {})", shape(premise), shape(conclusion)),
        ExprKind::Pipeline { subject, .. } => format!("(|> {})", shape(subject)),
        ExprKind::Catch { subject, .. } => format!("(catch {})", shape(subject)),
        ExprKind::Try(inner) => format!("(try {})", shape(inner)),
        ExprKind::Fail(inner) => format!("(fail {})", shape(inner)),
        ExprKind::Parenthesised(inner) => shape(inner),
        ExprKind::Tuple(items) => {
            let inner: String = items.iter().map(|i| format!(" {}", shape(i))).collect();
            format!("(tuple{inner})")
        }
        ExprKind::List(_) | ExprKind::Map(_) => "coll".into(),
        ExprKind::Block(_) => "block".into(),
        ExprKind::If { .. } => "if".into(),
        ExprKind::Match { .. } => "match".into(),
        ExprKind::Lambda { body, .. } => format!("(lambda {})", shape(body)),
    }
}
