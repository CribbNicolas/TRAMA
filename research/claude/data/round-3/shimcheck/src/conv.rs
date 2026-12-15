//! Converts what a crate returns into the owned value a TRAMA card claims.
pub trait Conv<T> { fn conv(self) -> T; }
macro_rules! ident { ($($t:ty),*) => { $(impl Conv<$t> for $t { fn conv(self) -> $t { self } })* } }
ident!(bool, i8, i16, i32, i64, isize, u8, u16, u32, u64, usize, f32, f64, String, ());
impl<'a, T: Clone> Conv<T> for &'a T { fn conv(self) -> T { self.clone() } }
impl<'a> Conv<String> for &'a str { fn conv(self) -> String { self.to_string() } }
impl<'a, T: Clone> Conv<Vec<T>> for &'a [T] { fn conv(self) -> Vec<T> { self.to_vec() } }
impl<A: Conv<B>, B> Conv<Option<B>> for Option<A> { fn conv(self) -> Option<B> { self.map(Conv::conv) } }
impl<A: Conv<B>, B> Conv<Vec<B>> for Vec<A> { fn conv(self) -> Vec<B> { self.into_iter().map(Conv::conv).collect() } }
impl<A: Conv<C>, B: Conv<D>, C, D> Conv<(C, D)> for (A, B) { fn conv(self) -> (C, D) { (self.0.conv(), self.1.conv()) } }
impl<'a, T: Clone> Conv<T> for &'a mut T { fn conv(self) -> T { self.clone() } }
impl<'a> Conv<String> for std::borrow::Cow<'a, str> { fn conv(self) -> String { self.into_owned() } }
