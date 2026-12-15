use napi::bindgen_prelude::{Either, Error, Result};
use napi_derive::napi;
use rayon::prelude::*;

include!(concat!(env!("OUT_DIR"), "/engine.rs"));

#[napi]
pub fn count_tokens(input: Either<String, Vec<String>>, encoding: String) -> Result<f64> {
    let codec = parse_encoding(&encoding)
        .ok_or_else(|| Error::from_reason(format!("Unknown encoding: {encoding}")))?;
    let count = |text: &String| u64::from(codec.count(text.as_str()));
    let total: u64 = match input {
        Either::A(text) => count(&text),
        Either::B(texts) if texts.len() < 16 => texts.iter().map(count).sum(),
        Either::B(texts) => texts.par_iter().map(count).sum(),
    };
    Ok(total as f64)
}
