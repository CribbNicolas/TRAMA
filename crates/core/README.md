# trama_core

The lexer, the parser, the tree, the pass over names and the diagnostics of TRAMA, with no dependency and no input or output of its own: `trama` in `crates/cli` is the command around it. What it accepts is [TRAMA-01](../../spec/TRAMA-01-Grammar.md), held to the reference in `tools/check_examples.py` as [REFERENCE.md](REFERENCE.md) says.

## The stack it needs

The parser, the printer and every pass over the tree recurse, and the tree is at most 256 levels deep: a text deeper than that is T1002, so no text can overflow the stack (TRAMA-01 §11). That bound fits in a fixed stack, which whoever embeds the core must give the thread that calls it:

- **at least 4 MB.** The deepest text the limit allows, of every kind of level, parses, prints, is read again and goes through the pass over names on a thread of 4 MB in a debug build: the test `the_deepest_text_fits_in_four_megabytes` in `tests/parser.rs`. A release build needs under 1 MB.
- A test thread of Rust has 2 MB, so a test that parses a deep text spawns a thread of 4 MB, as the tests here do.
- `trama` parses on a thread of 64 MB of its own. A host that embeds the core, as WebAssembly or otherwise, sets its stack to 4 MB or more before the first call.
