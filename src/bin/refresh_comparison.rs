//! Rebuild src/comparison/comparison.json (+ csgo/cs2 snapshots) without
//! launching the viewer UI.
//!
//! Usage: cargo run --release --bin refresh_comparison

#[path = "../csgocompariso/mod.rs"]
mod csgocompariso;

fn main() {
    let root = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let cs2_root = root.join("target/release/include");
    match csgocompariso::refresh(&root, &cs2_root) {
        Ok(path) => println!("refreshed {}", path.display()),
        Err(error) => {
            eprintln!("refresh failed: {error:#}");
            std::process::exit(1);
        }
    }
}
