// The code points Rust's str::trim and Go-style checks remove, compared with Unicode White_Space.
fn main() {
    let mut ws: Vec<u32> = (0x09..0x0E).collect();
    ws.extend([0x20, 0x85, 0xA0, 0x1680]);
    ws.extend(0x2000..0x200B);
    ws.extend([0x2028, 0x2029, 0x202F, 0x205F, 0x3000]);
    let got: Vec<u32> = (0..0x110000u32).filter_map(char::from_u32).filter(|&c| format!("{c}x{c}").trim() == "x").map(|c| c as u32).collect();
    let hex = |v: Vec<u32>| if v.is_empty() { "-".to_string() } else { v.iter().map(|c| format!("{:04X}", c)).collect::<Vec<_>>().join(" ") };
    let extra: Vec<u32> = got.iter().copied().filter(|c| !ws.contains(c)).collect();
    let missing: Vec<u32> = ws.iter().copied().filter(|c| !got.contains(c)).collect();
    println!("rust str::trim\t{}\textra {}\tmissing {}", got.len(), hex(extra), hex(missing));
}
