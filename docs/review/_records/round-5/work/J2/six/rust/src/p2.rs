#[derive(Debug, PartialEq)]
pub enum PortError { NotANumber(String), OutOfRange(u64) }

pub fn parse_port(text: &str) -> Result<u64, PortError> {
    let n: u64 = text.trim().parse().map_err(|_| PortError::NotANumber(text.to_string()))?;
    if n == 0 || n > 65535 { return Err(PortError::OutOfRange(n)); }
    Ok(n)
}

pub fn ports(texts: &[String]) -> Result<Vec<u64>, PortError> {
    texts.iter().map(|t| parse_port(t)).collect()
}
