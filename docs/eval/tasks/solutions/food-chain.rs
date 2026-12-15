const ANIMALS: [(&str, &str); 8] = [
    ("fly", ""),
    ("spider", "It wriggled and jiggled and tickled inside her."),
    ("bird", "How absurd to swallow a bird!"),
    ("cat", "Imagine that, to swallow a cat!"),
    ("dog", "What a hog, to swallow a dog!"),
    ("goat", "Just opened her throat and swallowed a goat!"),
    ("cow", "I don't know how she swallowed a cow!"),
    ("horse", "She's dead, of course!"),
];

pub fn recite(start_verse: i64, end_verse: i64) -> Vec<String> {
    let mut lines: Vec<String> = Vec::new();
    for verse in start_verse..=end_verse {
        if !lines.is_empty() {
            lines.push(String::new());
        }
        let i = (verse - 1) as usize;
        let (animal, remark) = ANIMALS[i];
        lines.push(format!("I know an old lady who swallowed a {}.", animal));
        if i == ANIMALS.len() - 1 {
            lines.push(remark.to_string());
            continue;
        }
        if !remark.is_empty() {
            lines.push(remark.to_string());
        }
        for j in (1..=i).rev() {
            let prey = if ANIMALS[j - 1].0 == "spider" {
                "spider that wriggled and jiggled and tickled inside her"
            } else {
                ANIMALS[j - 1].0
            };
            lines.push(format!("She swallowed the {} to catch the {}.", ANIMALS[j].0, prey));
        }
        lines.push("I don't know why she swallowed the fly. Perhaps she'll die.".to_string());
    }
    lines
}
