pub fn translate(phrase: String) -> String {
    phrase.split_whitespace().map(word).collect::<Vec<_>>().join(" ")
}

fn word(w: &str) -> String {
    let vowels = ['a', 'e', 'i', 'o', 'u'];
    let chars: Vec<char> = w.chars().collect();
    if vowels.contains(&chars[0]) || w.starts_with("xr") || w.starts_with("yt") {
        return format!("{}ay", w);
    }
    let mut i = 0;
    while i < chars.len() {
        if vowels.contains(&chars[i]) {
            break;
        }
        if chars[i] == 'q' && i + 1 < chars.len() && chars[i + 1] == 'u' {
            i += 2;
            break;
        }
        if chars[i] == 'y' && i > 0 {
            break;
        }
        i += 1;
    }
    let head: String = chars[..i].iter().collect();
    let tail: String = chars[i..].iter().collect();
    format!("{}{}ay", tail, head)
}
