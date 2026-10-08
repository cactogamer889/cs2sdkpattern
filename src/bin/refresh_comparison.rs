//! refresh_comparison — regenerate `src/comparison/comparison.json`.
//!
//! Reads the CURRENT release dump (`target/release/include`, i.e. whatever
//! `cs2-sdk` last wrote) plus the fatality CSGO source, so the comparison is
//! never built against a stale dump.
//!
//! Usage:
//!   cargo run --release --bin refresh_comparison
//!   cargo run --release --bin refresh_comparison -- <dump-dir>

#[path = "../csgocompariso/mod.rs"]
mod csgocompariso;

use std::path::PathBuf;

fn main() -> anyhow::Result<()> {
    let project_root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let dump = match std::env::args().nth(1) {
        Some(arg) => PathBuf::from(arg),
        None => project_root.join("target/release/include"),
    };
    anyhow::ensure!(
        dump.join("manifest.json").is_file(),
        "no manifest.json in {} — run cs2-sdk first",
        dump.display()
    );
    let path = csgocompariso::refresh(&project_root, &dump)?;
    println!("comparison written: {}", path.display());
    Ok(())
}
