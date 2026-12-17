//! The core of TRAMA's tools. It takes text and returns data; it reads no file, prints nothing and
//! reads no clock, so that it builds natively and as WebAssembly from one source (ADR-0008).

#![forbid(unsafe_code)]

pub mod diagnostic;
pub mod lexer;
pub mod names;
pub mod parser;
pub mod prelude_table;
pub mod print;
pub mod source;
pub mod tree;
