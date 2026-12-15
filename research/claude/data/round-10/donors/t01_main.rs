// Round 10: calls the round-4 Rust arm's top_words (docs/review/_records/round-4/work/J2/rs/t01_top_words.rs),
// included unchanged by r10_names.sh, on a text whose two words tie.
fn main() {
    println!("t01 top_words(\"b a\", 1)\tRust arm (round 4)\t{:?}", top_words("b a", 1));
}
