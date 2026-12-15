#![allow(non_snake_case, clippy::all)]
use crate::conv::Conv;

#[derive(Clone, Debug)] pub struct SnapMatch { pub start: usize, pub end: usize, pub is_empty: bool, pub len: usize, pub as_str: String, }
impl Conv<SnapMatch> for regex::Match<'_> { fn conv(self) -> SnapMatch { SnapMatch { start: Conv::conv(self.start()), end: Conv::conv(self.end()), is_empty: Conv::conv(self.is_empty()), len: Conv::conv(self.len()), as_str: Conv::conv(self.as_str()), } } }
impl Conv<SnapMatch> for SnapMatch { fn conv(self) -> SnapMatch { self } }
#[derive(Clone, Debug)] pub struct SnapBytesMatch { pub start: usize, pub end: usize, pub is_empty: bool, pub len: usize, pub as_bytes: Vec<u8>, }
impl Conv<SnapBytesMatch> for regex::bytes::Match<'_> { fn conv(self) -> SnapBytesMatch { SnapBytesMatch { start: Conv::conv(self.start()), end: Conv::conv(self.end()), is_empty: Conv::conv(self.is_empty()), len: Conv::conv(self.len()), as_bytes: Conv::conv(self.as_bytes()), } } }
impl Conv<SnapBytesMatch> for SnapBytesMatch { fn conv(self) -> SnapBytesMatch { self } }
pub fn escape(pattern: String) -> String { let x = regex::escape(&pattern); Conv::conv(x) }
pub fn CaptureLocations__get(self_: regex::CaptureLocations, i: usize) -> Option<(usize, usize)> { let x = regex::CaptureLocations::get(&self_, i); Conv::conv(x) }
pub fn CaptureLocations__len(self_: regex::CaptureLocations) -> usize { let x = regex::CaptureLocations::len(&self_); Conv::conv(x) }
pub fn Regex__new(re: String) -> Result<regex::Regex, regex::Error> { regex::Regex::new(&re).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn Regex__is_match(self_: regex::Regex, haystack: String) -> bool { let x = regex::Regex::is_match(&self_, &haystack); Conv::conv(x) }
pub fn Regex__find(self_: regex::Regex, haystack: String) -> Option<SnapMatch> { let x = regex::Regex::find(&self_, &haystack); Conv::conv(x) }
pub fn Regex__find_iter(self_: regex::Regex, haystack: String) -> Vec<SnapMatch> { let x = regex::Regex::find_iter(&self_, &haystack); x.into_iter().map(Conv::conv).collect() }
pub fn Regex__split(self_: regex::Regex, haystack: String) -> Vec<String> { let x = regex::Regex::split(&self_, &haystack); x.into_iter().map(Conv::conv).collect() }
pub fn Regex__splitn(self_: regex::Regex, haystack: String, limit: usize) -> Vec<String> { let x = regex::Regex::splitn(&self_, &haystack, limit); x.into_iter().map(Conv::conv).collect() }
pub fn Regex__replace__cand0(self_: regex::Regex, haystack: String, rep: String) -> String { let x = regex::Regex::replace(&self_, &haystack, rep); Conv::conv(x) }
pub fn Regex__replace_all__cand0(self_: regex::Regex, haystack: String, rep: String) -> String { let x = regex::Regex::replace_all(&self_, &haystack, rep); Conv::conv(x) }
pub fn Regex__replacen__cand0(self_: regex::Regex, haystack: String, limit: usize, rep: String) -> String { let x = regex::Regex::replacen(&self_, &haystack, limit, rep); Conv::conv(x) }
pub fn Regex__shortest_match(self_: regex::Regex, haystack: String) -> Option<usize> { let x = regex::Regex::shortest_match(&self_, &haystack); Conv::conv(x) }
pub fn Regex__shortest_match_at(self_: regex::Regex, haystack: String, start: usize) -> Option<usize> { let x = regex::Regex::shortest_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn Regex__is_match_at(self_: regex::Regex, haystack: String, start: usize) -> bool { let x = regex::Regex::is_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn Regex__find_at(self_: regex::Regex, haystack: String, start: usize) -> Option<SnapMatch> { let x = regex::Regex::find_at(&self_, &haystack, start); Conv::conv(x) }
pub fn Regex__captures_read(self_: regex::Regex, locs: &mut regex::CaptureLocations, haystack: String) -> Option<SnapMatch> { let x = regex::Regex::captures_read(&self_, locs, &haystack); Conv::conv(x) }
pub fn Regex__captures_read_at(self_: regex::Regex, locs: &mut regex::CaptureLocations, haystack: String, start: usize) -> Option<SnapMatch> { let x = regex::Regex::captures_read_at(&self_, locs, &haystack, start); Conv::conv(x) }
pub fn Regex__as_str(self_: regex::Regex) -> String { let x = regex::Regex::as_str(&self_); Conv::conv(x) }
pub fn Regex__capture_names(self_: regex::Regex) -> Vec<Option<String>> { let x = regex::Regex::capture_names(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn Regex__captures_len(self_: regex::Regex) -> usize { let x = regex::Regex::captures_len(&self_); Conv::conv(x) }
pub fn Regex__static_captures_len(self_: regex::Regex) -> Option<usize> { let x = regex::Regex::static_captures_len(&self_); Conv::conv(x) }
pub fn Regex__capture_locations(self_: regex::Regex) -> regex::CaptureLocations { let x = regex::Regex::capture_locations(&self_); Conv::conv(x) }
pub fn RegexBuilder__new(pattern: String) -> regex::RegexBuilder { let x = regex::RegexBuilder::new(&pattern); Conv::conv(x) }
pub fn RegexBuilder__build(self_: regex::RegexBuilder) -> Result<regex::Regex, regex::Error> { regex::RegexBuilder::build(&self_).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexBuilder__unicode(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::unicode(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__case_insensitive(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::case_insensitive(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__multi_line(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::multi_line(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__dot_matches_new_line(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::dot_matches_new_line(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__crlf(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::crlf(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__line_terminator(self_: &mut regex::RegexBuilder, byte: u8) -> regex::RegexBuilder { let x = regex::RegexBuilder::line_terminator(self_, byte); Conv::conv(x) }
pub fn RegexBuilder__swap_greed(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::swap_greed(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__ignore_whitespace(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::ignore_whitespace(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__octal(self_: &mut regex::RegexBuilder, yes: bool) -> regex::RegexBuilder { let x = regex::RegexBuilder::octal(self_, yes); Conv::conv(x) }
pub fn RegexBuilder__size_limit(self_: &mut regex::RegexBuilder, bytes: usize) -> regex::RegexBuilder { let x = regex::RegexBuilder::size_limit(self_, bytes); Conv::conv(x) }
pub fn RegexBuilder__dfa_size_limit(self_: &mut regex::RegexBuilder, bytes: usize) -> regex::RegexBuilder { let x = regex::RegexBuilder::dfa_size_limit(self_, bytes); Conv::conv(x) }
pub fn RegexBuilder__nest_limit(self_: &mut regex::RegexBuilder, limit: u32) -> regex::RegexBuilder { let x = regex::RegexBuilder::nest_limit(self_, limit); Conv::conv(x) }
pub fn RegexSet__new__cand5(exprs: Vec<String>) -> Result<regex::RegexSet, regex::Error> { regex::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSet__new__cand6(exprs: Vec<String>) -> Result<regex::RegexSet, regex::Error> { regex::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSet__new__cand7(exprs: Vec<String>) -> Result<regex::RegexSet, regex::Error> { regex::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSet__new__cand8(exprs: Vec<String>) -> Result<regex::RegexSet, regex::Error> { regex::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSet__new__cand9(exprs: Vec<String>) -> Result<regex::RegexSet, regex::Error> { regex::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSet__empty() -> regex::RegexSet { let x = regex::RegexSet::empty(); Conv::conv(x) }
pub fn RegexSet__is_match(self_: regex::RegexSet, haystack: String) -> bool { let x = regex::RegexSet::is_match(&self_, &haystack); Conv::conv(x) }
pub fn RegexSet__is_match_at(self_: regex::RegexSet, haystack: String, start: usize) -> bool { let x = regex::RegexSet::is_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn RegexSet__matches(self_: regex::RegexSet, haystack: String) -> regex::SetMatches { let x = regex::RegexSet::matches(&self_, &haystack); Conv::conv(x) }
pub fn RegexSet__matches_at(self_: regex::RegexSet, haystack: String, start: usize) -> regex::SetMatches { let x = regex::RegexSet::matches_at(&self_, &haystack, start); Conv::conv(x) }
pub fn RegexSet__len(self_: regex::RegexSet) -> usize { let x = regex::RegexSet::len(&self_); Conv::conv(x) }
pub fn RegexSet__is_empty(self_: regex::RegexSet) -> bool { let x = regex::RegexSet::is_empty(&self_); Conv::conv(x) }
pub fn RegexSet__patterns(self_: regex::RegexSet) -> Vec<String> { let x = regex::RegexSet::patterns(&self_); Conv::conv(x) }
pub fn RegexSetBuilder__new__cand5(patterns: Vec<String>) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn RegexSetBuilder__new__cand6(patterns: Vec<String>) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn RegexSetBuilder__new__cand7(patterns: Vec<String>) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn RegexSetBuilder__new__cand8(patterns: Vec<String>) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn RegexSetBuilder__new__cand9(patterns: Vec<String>) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn RegexSetBuilder__build(self_: regex::RegexSetBuilder) -> Result<regex::RegexSet, regex::Error> { regex::RegexSetBuilder::build(&self_).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn RegexSetBuilder__unicode(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::unicode(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__case_insensitive(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::case_insensitive(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__multi_line(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::multi_line(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__dot_matches_new_line(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::dot_matches_new_line(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__crlf(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::crlf(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__line_terminator(self_: &mut regex::RegexSetBuilder, byte: u8) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::line_terminator(self_, byte); Conv::conv(x) }
pub fn RegexSetBuilder__swap_greed(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::swap_greed(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__ignore_whitespace(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::ignore_whitespace(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__octal(self_: &mut regex::RegexSetBuilder, yes: bool) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::octal(self_, yes); Conv::conv(x) }
pub fn RegexSetBuilder__size_limit(self_: &mut regex::RegexSetBuilder, bytes: usize) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::size_limit(self_, bytes); Conv::conv(x) }
pub fn RegexSetBuilder__dfa_size_limit(self_: &mut regex::RegexSetBuilder, bytes: usize) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::dfa_size_limit(self_, bytes); Conv::conv(x) }
pub fn RegexSetBuilder__nest_limit(self_: &mut regex::RegexSetBuilder, limit: u32) -> regex::RegexSetBuilder { let x = regex::RegexSetBuilder::nest_limit(self_, limit); Conv::conv(x) }
pub fn SetMatches__matched_any(self_: regex::SetMatches) -> bool { let x = regex::SetMatches::matched_any(&self_); Conv::conv(x) }
pub fn SetMatches__matched_all(self_: regex::SetMatches) -> bool { let x = regex::SetMatches::matched_all(&self_); Conv::conv(x) }
pub fn SetMatches__matched(self_: regex::SetMatches, index: usize) -> bool { let x = regex::SetMatches::matched(&self_, index); Conv::conv(x) }
pub fn SetMatches__len(self_: regex::SetMatches) -> usize { let x = regex::SetMatches::len(&self_); Conv::conv(x) }
pub fn SetMatches__iter(self_: regex::SetMatches) -> Vec<usize> { let x = regex::SetMatches::iter(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn bytes__CaptureLocations__get(self_: regex::bytes::CaptureLocations, i: usize) -> Option<(usize, usize)> { let x = regex::bytes::CaptureLocations::get(&self_, i); Conv::conv(x) }
pub fn bytes__CaptureLocations__len(self_: regex::bytes::CaptureLocations) -> usize { let x = regex::bytes::CaptureLocations::len(&self_); Conv::conv(x) }
pub fn bytes__Regex__new(re: String) -> Result<regex::bytes::Regex, regex::Error> { regex::bytes::Regex::new(&re).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__Regex__is_match(self_: regex::bytes::Regex, haystack: Vec<u8>) -> bool { let x = regex::bytes::Regex::is_match(&self_, &haystack); Conv::conv(x) }
pub fn bytes__Regex__find(self_: regex::bytes::Regex, haystack: Vec<u8>) -> Option<SnapBytesMatch> { let x = regex::bytes::Regex::find(&self_, &haystack); Conv::conv(x) }
pub fn bytes__Regex__find_iter(self_: regex::bytes::Regex, haystack: Vec<u8>) -> Vec<SnapBytesMatch> { let x = regex::bytes::Regex::find_iter(&self_, &haystack); x.into_iter().map(Conv::conv).collect() }
pub fn bytes__Regex__split(self_: regex::bytes::Regex, haystack: Vec<u8>) -> Vec<Vec<u8>> { let x = regex::bytes::Regex::split(&self_, &haystack); x.into_iter().map(Conv::conv).collect() }
pub fn bytes__Regex__splitn(self_: regex::bytes::Regex, haystack: Vec<u8>, limit: usize) -> Vec<Vec<u8>> { let x = regex::bytes::Regex::splitn(&self_, &haystack, limit); x.into_iter().map(Conv::conv).collect() }
pub fn bytes__Regex__shortest_match(self_: regex::bytes::Regex, haystack: Vec<u8>) -> Option<usize> { let x = regex::bytes::Regex::shortest_match(&self_, &haystack); Conv::conv(x) }
pub fn bytes__Regex__shortest_match_at(self_: regex::bytes::Regex, haystack: Vec<u8>, start: usize) -> Option<usize> { let x = regex::bytes::Regex::shortest_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn bytes__Regex__is_match_at(self_: regex::bytes::Regex, haystack: Vec<u8>, start: usize) -> bool { let x = regex::bytes::Regex::is_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn bytes__Regex__find_at(self_: regex::bytes::Regex, haystack: Vec<u8>, start: usize) -> Option<SnapBytesMatch> { let x = regex::bytes::Regex::find_at(&self_, &haystack, start); Conv::conv(x) }
pub fn bytes__Regex__captures_read(self_: regex::bytes::Regex, locs: &mut regex::bytes::CaptureLocations, haystack: Vec<u8>) -> Option<SnapBytesMatch> { let x = regex::bytes::Regex::captures_read(&self_, locs, &haystack); Conv::conv(x) }
pub fn bytes__Regex__captures_read_at(self_: regex::bytes::Regex, locs: &mut regex::bytes::CaptureLocations, haystack: Vec<u8>, start: usize) -> Option<SnapBytesMatch> { let x = regex::bytes::Regex::captures_read_at(&self_, locs, &haystack, start); Conv::conv(x) }
pub fn bytes__Regex__as_str(self_: regex::bytes::Regex) -> String { let x = regex::bytes::Regex::as_str(&self_); Conv::conv(x) }
pub fn bytes__Regex__capture_names(self_: regex::bytes::Regex) -> Vec<Option<String>> { let x = regex::bytes::Regex::capture_names(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn bytes__Regex__captures_len(self_: regex::bytes::Regex) -> usize { let x = regex::bytes::Regex::captures_len(&self_); Conv::conv(x) }
pub fn bytes__Regex__static_captures_len(self_: regex::bytes::Regex) -> Option<usize> { let x = regex::bytes::Regex::static_captures_len(&self_); Conv::conv(x) }
pub fn bytes__Regex__capture_locations(self_: regex::bytes::Regex) -> regex::bytes::CaptureLocations { let x = regex::bytes::Regex::capture_locations(&self_); Conv::conv(x) }
pub fn bytes__RegexBuilder__new(pattern: String) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::new(&pattern); Conv::conv(x) }
pub fn bytes__RegexBuilder__build(self_: regex::bytes::RegexBuilder) -> Result<regex::bytes::Regex, regex::Error> { regex::bytes::RegexBuilder::build(&self_).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexBuilder__unicode(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::unicode(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__case_insensitive(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::case_insensitive(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__multi_line(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::multi_line(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__dot_matches_new_line(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::dot_matches_new_line(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__crlf(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::crlf(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__line_terminator(self_: &mut regex::bytes::RegexBuilder, byte: u8) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::line_terminator(self_, byte); Conv::conv(x) }
pub fn bytes__RegexBuilder__swap_greed(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::swap_greed(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__ignore_whitespace(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::ignore_whitespace(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__octal(self_: &mut regex::bytes::RegexBuilder, yes: bool) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::octal(self_, yes); Conv::conv(x) }
pub fn bytes__RegexBuilder__size_limit(self_: &mut regex::bytes::RegexBuilder, bytes: usize) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::size_limit(self_, bytes); Conv::conv(x) }
pub fn bytes__RegexBuilder__dfa_size_limit(self_: &mut regex::bytes::RegexBuilder, bytes: usize) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::dfa_size_limit(self_, bytes); Conv::conv(x) }
pub fn bytes__RegexBuilder__nest_limit(self_: &mut regex::bytes::RegexBuilder, limit: u32) -> regex::bytes::RegexBuilder { let x = regex::bytes::RegexBuilder::nest_limit(self_, limit); Conv::conv(x) }
pub fn bytes__RegexSet__new__cand5(exprs: Vec<String>) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSet__new__cand6(exprs: Vec<String>) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSet__new__cand7(exprs: Vec<String>) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSet__new__cand8(exprs: Vec<String>) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSet__new__cand9(exprs: Vec<String>) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSet::new(exprs).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSet__empty() -> regex::bytes::RegexSet { let x = regex::bytes::RegexSet::empty(); Conv::conv(x) }
pub fn bytes__RegexSet__is_match(self_: regex::bytes::RegexSet, haystack: Vec<u8>) -> bool { let x = regex::bytes::RegexSet::is_match(&self_, &haystack); Conv::conv(x) }
pub fn bytes__RegexSet__is_match_at(self_: regex::bytes::RegexSet, haystack: Vec<u8>, start: usize) -> bool { let x = regex::bytes::RegexSet::is_match_at(&self_, &haystack, start); Conv::conv(x) }
pub fn bytes__RegexSet__matches(self_: regex::bytes::RegexSet, haystack: Vec<u8>) -> regex::bytes::SetMatches { let x = regex::bytes::RegexSet::matches(&self_, &haystack); Conv::conv(x) }
pub fn bytes__RegexSet__matches_at(self_: regex::bytes::RegexSet, haystack: Vec<u8>, start: usize) -> regex::bytes::SetMatches { let x = regex::bytes::RegexSet::matches_at(&self_, &haystack, start); Conv::conv(x) }
pub fn bytes__RegexSet__len(self_: regex::bytes::RegexSet) -> usize { let x = regex::bytes::RegexSet::len(&self_); Conv::conv(x) }
pub fn bytes__RegexSet__is_empty(self_: regex::bytes::RegexSet) -> bool { let x = regex::bytes::RegexSet::is_empty(&self_); Conv::conv(x) }
pub fn bytes__RegexSet__patterns(self_: regex::bytes::RegexSet) -> Vec<String> { let x = regex::bytes::RegexSet::patterns(&self_); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__new__cand5(patterns: Vec<String>) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__new__cand6(patterns: Vec<String>) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__new__cand7(patterns: Vec<String>) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__new__cand8(patterns: Vec<String>) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__new__cand9(patterns: Vec<String>) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::new(patterns); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__build(self_: regex::bytes::RegexSetBuilder) -> Result<regex::bytes::RegexSet, regex::Error> { regex::bytes::RegexSetBuilder::build(&self_).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn bytes__RegexSetBuilder__unicode(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::unicode(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__case_insensitive(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::case_insensitive(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__multi_line(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::multi_line(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__dot_matches_new_line(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::dot_matches_new_line(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__crlf(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::crlf(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__line_terminator(self_: &mut regex::bytes::RegexSetBuilder, byte: u8) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::line_terminator(self_, byte); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__swap_greed(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::swap_greed(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__ignore_whitespace(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::ignore_whitespace(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__octal(self_: &mut regex::bytes::RegexSetBuilder, yes: bool) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::octal(self_, yes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__size_limit(self_: &mut regex::bytes::RegexSetBuilder, bytes: usize) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::size_limit(self_, bytes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__dfa_size_limit(self_: &mut regex::bytes::RegexSetBuilder, bytes: usize) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::dfa_size_limit(self_, bytes); Conv::conv(x) }
pub fn bytes__RegexSetBuilder__nest_limit(self_: &mut regex::bytes::RegexSetBuilder, limit: u32) -> regex::bytes::RegexSetBuilder { let x = regex::bytes::RegexSetBuilder::nest_limit(self_, limit); Conv::conv(x) }
pub fn bytes__SetMatches__matched_any(self_: regex::bytes::SetMatches) -> bool { let x = regex::bytes::SetMatches::matched_any(&self_); Conv::conv(x) }
pub fn bytes__SetMatches__matched_all(self_: regex::bytes::SetMatches) -> bool { let x = regex::bytes::SetMatches::matched_all(&self_); Conv::conv(x) }
pub fn bytes__SetMatches__matched(self_: regex::bytes::SetMatches, index: usize) -> bool { let x = regex::bytes::SetMatches::matched(&self_, index); Conv::conv(x) }
pub fn bytes__SetMatches__len(self_: regex::bytes::SetMatches) -> usize { let x = regex::bytes::SetMatches::len(&self_); Conv::conv(x) }
pub fn bytes__SetMatches__iter(self_: regex::bytes::SetMatches) -> Vec<usize> { let x = regex::bytes::SetMatches::iter(&self_); x.into_iter().map(Conv::conv).collect() }

impl Conv<regex::CaptureLocations> for regex::CaptureLocations { fn conv(self) -> regex::CaptureLocations { self } }
impl Conv<regex::Error> for regex::Error { fn conv(self) -> regex::Error { self } }
impl Conv<regex::Regex> for regex::Regex { fn conv(self) -> regex::Regex { self } }
impl Conv<regex::RegexBuilder> for regex::RegexBuilder { fn conv(self) -> regex::RegexBuilder { self } }
impl Conv<regex::RegexSet> for regex::RegexSet { fn conv(self) -> regex::RegexSet { self } }
impl Conv<regex::RegexSetBuilder> for regex::RegexSetBuilder { fn conv(self) -> regex::RegexSetBuilder { self } }
impl Conv<regex::SetMatches> for regex::SetMatches { fn conv(self) -> regex::SetMatches { self } }
impl Conv<regex::bytes::CaptureLocations> for regex::bytes::CaptureLocations { fn conv(self) -> regex::bytes::CaptureLocations { self } }
impl Conv<regex::bytes::Regex> for regex::bytes::Regex { fn conv(self) -> regex::bytes::Regex { self } }
impl Conv<regex::bytes::RegexBuilder> for regex::bytes::RegexBuilder { fn conv(self) -> regex::bytes::RegexBuilder { self } }
impl Conv<regex::bytes::RegexSet> for regex::bytes::RegexSet { fn conv(self) -> regex::bytes::RegexSet { self } }
impl Conv<regex::bytes::RegexSetBuilder> for regex::bytes::RegexSetBuilder { fn conv(self) -> regex::bytes::RegexSetBuilder { self } }
impl Conv<regex::bytes::SetMatches> for regex::bytes::SetMatches { fn conv(self) -> regex::bytes::SetMatches { self } }
