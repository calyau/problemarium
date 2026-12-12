#![deny(unsafe_code, unsafe_op_in_unsafe_fn)]
#[forbid(unsafe_code)]
mod ordinary;
mod spawn;
pub fn marker() { ordinary::marker(); }
