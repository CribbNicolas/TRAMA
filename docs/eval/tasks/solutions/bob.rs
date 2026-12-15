pub fn response(hey_bob: String) -> String {
    let said = hey_bob.trim();
    if said.is_empty() {
        return "Fine. Be that way!".to_string();
    }
    let question = said.ends_with('?');
    let yelling = said.chars().any(|c| c.is_alphabetic()) && said.to_uppercase() == said;
    match (question, yelling) {
        (true, true) => "Calm down, I know what I'm doing!",
        (false, true) => "Whoa, chill out!",
        (true, false) => "Sure.",
        (false, false) => "Whatever.",
    }
    .to_string()
}
