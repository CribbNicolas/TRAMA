#![allow(non_snake_case, clippy::all)]
use crate::conv::Conv;


pub fn from_slice__cand0(v: Vec<u8>) -> Result<serde_json::Value, serde_json::Error> { serde_json::from_slice::<serde_json::Value>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_slice__cand1(v: Vec<u8>) -> Result<String, serde_json::Error> { serde_json::from_slice::<String>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_slice__cand2(v: Vec<u8>) -> Result<Vec<String>, serde_json::Error> { serde_json::from_slice::<Vec<String>>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_slice__cand3(v: Vec<u8>) -> Result<Vec<u8>, serde_json::Error> { serde_json::from_slice::<Vec<u8>>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_slice__cand4(v: Vec<u8>) -> Result<i64, serde_json::Error> { serde_json::from_slice::<i64>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_slice__cand5(v: Vec<u8>) -> Result<bool, serde_json::Error> { serde_json::from_slice::<bool>(&v).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand0(s: String) -> Result<serde_json::Value, serde_json::Error> { serde_json::from_str::<serde_json::Value>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand1(s: String) -> Result<String, serde_json::Error> { serde_json::from_str::<String>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand2(s: String) -> Result<Vec<String>, serde_json::Error> { serde_json::from_str::<Vec<String>>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand3(s: String) -> Result<Vec<u8>, serde_json::Error> { serde_json::from_str::<Vec<u8>>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand4(s: String) -> Result<i64, serde_json::Error> { serde_json::from_str::<i64>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_str__cand5(s: String) -> Result<bool, serde_json::Error> { serde_json::from_str::<bool>(&s).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand0(value: serde_json::Value) -> Result<serde_json::Value, serde_json::Error> { serde_json::from_value::<serde_json::Value>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand1(value: serde_json::Value) -> Result<String, serde_json::Error> { serde_json::from_value::<String>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand2(value: serde_json::Value) -> Result<Vec<String>, serde_json::Error> { serde_json::from_value::<Vec<String>>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand3(value: serde_json::Value) -> Result<Vec<u8>, serde_json::Error> { serde_json::from_value::<Vec<u8>>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand4(value: serde_json::Value) -> Result<i64, serde_json::Error> { serde_json::from_value::<i64>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn from_value__cand5(value: serde_json::Value) -> Result<bool, serde_json::Error> { serde_json::from_value::<bool>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand0(value: serde_json::Value) -> Result<String, serde_json::Error> { serde_json::to_string::<serde_json::Value>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand1(value: String) -> Result<String, serde_json::Error> { serde_json::to_string::<String>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand2(value: Vec<String>) -> Result<String, serde_json::Error> { serde_json::to_string::<Vec<String>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand3(value: Vec<u8>) -> Result<String, serde_json::Error> { serde_json::to_string::<Vec<u8>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand4(value: i64) -> Result<String, serde_json::Error> { serde_json::to_string::<i64>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string__cand5(value: bool) -> Result<String, serde_json::Error> { serde_json::to_string::<bool>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand0(value: serde_json::Value) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<serde_json::Value>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand1(value: String) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<String>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand2(value: Vec<String>) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<Vec<String>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand3(value: Vec<u8>) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<Vec<u8>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand4(value: i64) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<i64>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_string_pretty__cand5(value: bool) -> Result<String, serde_json::Error> { serde_json::to_string_pretty::<bool>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand0(value: serde_json::Value) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<serde_json::Value>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand1(value: String) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<String>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand2(value: Vec<String>) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<Vec<String>>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand3(value: Vec<u8>) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<Vec<u8>>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand4(value: i64) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<i64>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_value__cand5(value: bool) -> Result<serde_json::Value, serde_json::Error> { serde_json::to_value::<bool>(value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand0(value: serde_json::Value) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<serde_json::Value>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand1(value: String) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<String>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand2(value: Vec<String>) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<Vec<String>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand3(value: Vec<u8>) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<Vec<u8>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand4(value: i64) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<i64>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec__cand5(value: bool) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec::<bool>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand0(value: serde_json::Value) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<serde_json::Value>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand1(value: String) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<String>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand2(value: Vec<String>) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<Vec<String>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand3(value: Vec<u8>) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<Vec<u8>>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand4(value: i64) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<i64>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_vec_pretty__cand5(value: bool) -> Result<Vec<u8>, serde_json::Error> { serde_json::to_vec_pretty::<bool>(&value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand18(writer: Vec<u8>, value: serde_json::Value) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, serde_json::Value>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand19(writer: Vec<u8>, value: String) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, String>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand20(writer: Vec<u8>, value: Vec<String>) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, Vec<String>>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand21(writer: Vec<u8>, value: Vec<u8>) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, Vec<u8>>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand22(writer: Vec<u8>, value: i64) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, i64>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer__cand23(writer: Vec<u8>, value: bool) -> Result<(), serde_json::Error> { serde_json::to_writer::<Vec<u8>, bool>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand18(writer: Vec<u8>, value: serde_json::Value) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, serde_json::Value>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand19(writer: Vec<u8>, value: String) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, String>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand20(writer: Vec<u8>, value: Vec<String>) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, Vec<String>>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand21(writer: Vec<u8>, value: Vec<u8>) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, Vec<u8>>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand22(writer: Vec<u8>, value: i64) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, i64>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn to_writer_pretty__cand23(writer: Vec<u8>, value: bool) -> Result<(), serde_json::Error> { serde_json::to_writer_pretty::<Vec<u8>, bool>(writer, &value).map(|x| Conv::conv(x)).map_err(Conv::conv) }
pub fn Error__line(self_: serde_json::Error) -> usize { let x = serde_json::Error::line(&self_); Conv::conv(x) }
pub fn Error__column(self_: serde_json::Error) -> usize { let x = serde_json::Error::column(&self_); Conv::conv(x) }
pub fn Error__classify(self_: serde_json::Error) -> serde_json::error::Category { let x = serde_json::Error::classify(&self_); Conv::conv(x) }
pub fn Error__is_io(self_: serde_json::Error) -> bool { let x = serde_json::Error::is_io(&self_); Conv::conv(x) }
pub fn Error__is_syntax(self_: serde_json::Error) -> bool { let x = serde_json::Error::is_syntax(&self_); Conv::conv(x) }
pub fn Error__is_data(self_: serde_json::Error) -> bool { let x = serde_json::Error::is_data(&self_); Conv::conv(x) }
pub fn Error__is_eof(self_: serde_json::Error) -> bool { let x = serde_json::Error::is_eof(&self_); Conv::conv(x) }
pub fn Map__new() -> serde_json::Map<String, serde_json::Value> { let x = serde_json::Map::new(); Conv::conv(x) }
pub fn Map__with_capacity(capacity: usize) -> serde_json::Map<String, serde_json::Value> { let x = serde_json::Map::with_capacity(capacity); Conv::conv(x) }
pub fn Map__clear(self_: &mut serde_json::Map<String, serde_json::Value>) -> () { let x = serde_json::Map::clear(self_); Conv::conv(x) }
pub fn Map__get__cand1(self_: serde_json::Map<String, serde_json::Value>, key: String) -> Option<serde_json::Value> { let x = serde_json::Map::get(&self_, &key); Conv::conv(x) }
pub fn Map__contains_key__cand1(self_: serde_json::Map<String, serde_json::Value>, key: String) -> bool { let x = serde_json::Map::contains_key(&self_, &key); Conv::conv(x) }
pub fn Map__get_mut__cand1(self_: &mut serde_json::Map<String, serde_json::Value>, key: String) -> Option<serde_json::Value> { let x = serde_json::Map::get_mut(self_, &key); Conv::conv(x) }
pub fn Map__get_key_value__cand1(self_: serde_json::Map<String, serde_json::Value>, key: String) -> Option<(String, serde_json::Value)> { let x = serde_json::Map::get_key_value(&self_, &key); Conv::conv(x) }
pub fn Map__insert(self_: &mut serde_json::Map<String, serde_json::Value>, k: String, v: serde_json::Value) -> Option<serde_json::Value> { let x = serde_json::Map::insert(self_, k, v); Conv::conv(x) }
pub fn Map__remove__cand1(self_: &mut serde_json::Map<String, serde_json::Value>, key: String) -> Option<serde_json::Value> { let x = serde_json::Map::remove(self_, &key); Conv::conv(x) }
pub fn Map__remove_entry__cand1(self_: &mut serde_json::Map<String, serde_json::Value>, key: String) -> Option<(String, serde_json::Value)> { let x = serde_json::Map::remove_entry(self_, &key); Conv::conv(x) }
pub fn Map__append(self_: &mut serde_json::Map<String, serde_json::Value>, other: &mut serde_json::Map<String, serde_json::Value>) -> () { let x = serde_json::Map::append(self_, other); Conv::conv(x) }
pub fn Map__len(self_: serde_json::Map<String, serde_json::Value>) -> usize { let x = serde_json::Map::len(&self_); Conv::conv(x) }
pub fn Map__is_empty(self_: serde_json::Map<String, serde_json::Value>) -> bool { let x = serde_json::Map::is_empty(&self_); Conv::conv(x) }
pub fn Map__iter(self_: serde_json::Map<String, serde_json::Value>) -> Vec<(String, serde_json::Value)> { let x = serde_json::Map::iter(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__iter_mut(self_: &mut serde_json::Map<String, serde_json::Value>) -> Vec<(String, serde_json::Value)> { let x = serde_json::Map::iter_mut(self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__keys(self_: serde_json::Map<String, serde_json::Value>) -> Vec<String> { let x = serde_json::Map::keys(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__values(self_: serde_json::Map<String, serde_json::Value>) -> Vec<serde_json::Value> { let x = serde_json::Map::values(&self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__values_mut(self_: &mut serde_json::Map<String, serde_json::Value>) -> Vec<serde_json::Value> { let x = serde_json::Map::values_mut(self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__into_values(self_: serde_json::Map<String, serde_json::Value>) -> Vec<serde_json::Value> { let x = serde_json::Map::into_values(self_); x.into_iter().map(Conv::conv).collect() }
pub fn Map__sort_keys(self_: &mut serde_json::Map<String, serde_json::Value>) -> () { let x = serde_json::Map::sort_keys(self_); Conv::conv(x) }
pub fn Number__is_i64(self_: serde_json::Number) -> bool { let x = serde_json::Number::is_i64(&self_); Conv::conv(x) }
pub fn Number__is_u64(self_: serde_json::Number) -> bool { let x = serde_json::Number::is_u64(&self_); Conv::conv(x) }
pub fn Number__is_f64(self_: serde_json::Number) -> bool { let x = serde_json::Number::is_f64(&self_); Conv::conv(x) }
pub fn Number__as_i64(self_: serde_json::Number) -> Option<i64> { let x = serde_json::Number::as_i64(&self_); Conv::conv(x) }
pub fn Number__as_u64(self_: serde_json::Number) -> Option<u64> { let x = serde_json::Number::as_u64(&self_); Conv::conv(x) }
pub fn Number__as_f64(self_: serde_json::Number) -> Option<f64> { let x = serde_json::Number::as_f64(&self_); Conv::conv(x) }
pub fn Number__from_f64(f: f64) -> Option<serde_json::Number> { let x = serde_json::Number::from_f64(f); Conv::conv(x) }
pub fn Value__get__cand1(self_: serde_json::Value, index: String) -> Option<serde_json::Value> { let x = serde_json::Value::get(&self_, index); Conv::conv(x) }
pub fn Value__get_mut__cand1(self_: &mut serde_json::Value, index: String) -> Option<serde_json::Value> { let x = serde_json::Value::get_mut(self_, index); Conv::conv(x) }
pub fn Value__is_object(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_object(&self_); Conv::conv(x) }
pub fn Value__as_object(self_: serde_json::Value) -> Option<serde_json::Map<String, serde_json::Value>> { let x = serde_json::Value::as_object(&self_); Conv::conv(x) }
pub fn Value__as_object_mut(self_: &mut serde_json::Value) -> Option<serde_json::Map<String, serde_json::Value>> { let x = serde_json::Value::as_object_mut(self_); Conv::conv(x) }
pub fn Value__is_array(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_array(&self_); Conv::conv(x) }
pub fn Value__as_array(self_: serde_json::Value) -> Option<Vec<serde_json::Value>> { let x = serde_json::Value::as_array(&self_); Conv::conv(x) }
pub fn Value__as_array_mut(self_: &mut serde_json::Value) -> Option<Vec<serde_json::Value>> { let x = serde_json::Value::as_array_mut(self_); Conv::conv(x) }
pub fn Value__is_string(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_string(&self_); Conv::conv(x) }
pub fn Value__as_str(self_: serde_json::Value) -> Option<String> { let x = serde_json::Value::as_str(&self_); Conv::conv(x) }
pub fn Value__is_number(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_number(&self_); Conv::conv(x) }
pub fn Value__as_number(self_: serde_json::Value) -> Option<serde_json::Number> { let x = serde_json::Value::as_number(&self_); Conv::conv(x) }
pub fn Value__is_i64(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_i64(&self_); Conv::conv(x) }
pub fn Value__is_u64(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_u64(&self_); Conv::conv(x) }
pub fn Value__is_f64(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_f64(&self_); Conv::conv(x) }
pub fn Value__as_i64(self_: serde_json::Value) -> Option<i64> { let x = serde_json::Value::as_i64(&self_); Conv::conv(x) }
pub fn Value__as_u64(self_: serde_json::Value) -> Option<u64> { let x = serde_json::Value::as_u64(&self_); Conv::conv(x) }
pub fn Value__as_f64(self_: serde_json::Value) -> Option<f64> { let x = serde_json::Value::as_f64(&self_); Conv::conv(x) }
pub fn Value__is_boolean(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_boolean(&self_); Conv::conv(x) }
pub fn Value__as_bool(self_: serde_json::Value) -> Option<bool> { let x = serde_json::Value::as_bool(&self_); Conv::conv(x) }
pub fn Value__is_null(self_: serde_json::Value) -> bool { let x = serde_json::Value::is_null(&self_); Conv::conv(x) }
pub fn Value__as_null(self_: serde_json::Value) -> Option<()> { let x = serde_json::Value::as_null(&self_); Conv::conv(x) }
pub fn Value__pointer(self_: serde_json::Value, pointer: String) -> Option<serde_json::Value> { let x = serde_json::Value::pointer(&self_, &pointer); Conv::conv(x) }
pub fn Value__pointer_mut(self_: &mut serde_json::Value, pointer: String) -> Option<serde_json::Value> { let x = serde_json::Value::pointer_mut(self_, &pointer); Conv::conv(x) }
pub fn Value__take(self_: &mut serde_json::Value) -> serde_json::Value { let x = serde_json::Value::take(self_); Conv::conv(x) }
pub fn Value__sort_all_objects(self_: &mut serde_json::Value) -> () { let x = serde_json::Value::sort_all_objects(self_); Conv::conv(x) }

impl Conv<serde_json::Error> for serde_json::Error { fn conv(self) -> serde_json::Error { self } }
impl Conv<serde_json::Map<String, serde_json::Value>> for serde_json::Map<String, serde_json::Value> { fn conv(self) -> serde_json::Map<String, serde_json::Value> { self } }
impl Conv<serde_json::Number> for serde_json::Number { fn conv(self) -> serde_json::Number { self } }
impl Conv<serde_json::Value> for serde_json::Value { fn conv(self) -> serde_json::Value { self } }
impl Conv<serde_json::error::Category> for serde_json::error::Category { fn conv(self) -> serde_json::error::Category { self } }
