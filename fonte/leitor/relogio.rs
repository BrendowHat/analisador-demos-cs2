//! Relógio nulo: o navegador não oferece std::time::Instant em wasm32-unknown-unknown.
#[derive(Clone, Copy)]
pub struct Instant;
impl Instant { pub fn now() -> Self { Instant } pub fn elapsed(&self) -> std::time::Duration { std::time::Duration::ZERO } }
