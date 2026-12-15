#[derive(Debug, Clone, PartialEq)]
pub struct Label {
    pub value: f64,
    pub unit: String,
    pub tolerance: Option<String>,
}

const VALUES: [&str; 10] = ["black", "brown", "red", "orange", "yellow", "green", "blue", "violet", "grey", "white"];

fn value_of(color: &str) -> i64 {
    VALUES.iter().position(|c| *c == color).unwrap() as i64
}

pub fn label_decoder(colors: Vec<String>) -> Label {
    if colors.len() == 1 {
        return Label { value: value_of(&colors[0]) as f64, unit: "ohms".to_string(), tolerance: None };
    }
    let n = colors.len();
    let mut number = 0i64;
    for color in &colors[..n - 2] {
        number = number * 10 + value_of(color);
    }
    let ohms = number * 10i64.pow(value_of(&colors[n - 2]) as u32);
    let tolerance = match colors[n - 1].as_str() {
        "grey" => "±0.05%",
        "violet" => "±0.1%",
        "blue" => "±0.25%",
        "green" => "±0.5%",
        "brown" => "±1%",
        "red" => "±2%",
        "gold" => "±5%",
        _ => "±10%",
    };
    let (scale, unit) = if ohms >= 1_000_000_000 {
        (1_000_000_000i64, "gigaohms")
    } else if ohms >= 1_000_000 {
        (1_000_000, "megaohms")
    } else if ohms >= 1_000 {
        (1_000, "kiloohms")
    } else {
        (1, "ohms")
    };
    Label { value: ohms as f64 / scale as f64, unit: unit.to_string(), tolerance: Some(tolerance.to_string()) }
}
