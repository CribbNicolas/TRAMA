#[derive(Debug, PartialEq, Clone)]
pub enum Token {
    Num(i64),
    Ident(String),
    Op(char),
    LParen,
    RParen,
}

#[derive(Debug, PartialEq)]
pub struct UnexpectedChar {
    pub ch: char,
    pub position: usize,
}

pub fn tokenize(source: &str) -> Result<Vec<Token>, UnexpectedChar> {
    let cs: Vec<char> = source.chars().collect();
    let mut tokens = Vec::new();
    let mut i = 0;
    while i < cs.len() {
        let c = cs[i];
        if c.is_whitespace() {
            i += 1;
        } else if c.is_ascii_digit() {
            let mut value: i64 = 0;
            while i < cs.len() && cs[i].is_ascii_digit() {
                value = value * 10 + cs[i].to_digit(10).unwrap() as i64;
                i += 1;
            }
            tokens.push(Token::Num(value));
        } else if c.is_alphabetic() || c == '_' {
            let start = i;
            while i < cs.len() && (cs[i].is_alphanumeric() || cs[i] == '_') {
                i += 1;
            }
            tokens.push(Token::Ident(cs[start..i].iter().collect()));
        } else {
            let token = match c {
                '+' | '-' | '*' | '/' | '=' => Token::Op(c),
                '(' => Token::LParen,
                ')' => Token::RParen,
                _ => return Err(UnexpectedChar { ch: c, position: i }),
            };
            tokens.push(token);
            i += 1;
        }
    }
    Ok(tokens)
}
