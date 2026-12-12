#![forbid(unsafe_code)]

use std::env;
use std::process::Command;

fn main() {
    println!("cargo::rerun-if-env-changed=RUSTC");
    let rustc = env::var_os("RUSTC").unwrap_or_else(|| "rustc".into());
    let output = Command::new(rustc)
        .arg("--version")
        .output()
        .expect("Cargo's selected rustc must report its version");
    assert!(
        output.status.success(),
        "Cargo's selected rustc --version failed"
    );
    let version = String::from_utf8(output.stdout)
        .expect("rustc version output is UTF-8")
        .trim()
        .to_owned();
    println!("cargo::rustc-env=BUILD_RUSTC_VERSION={version}");
}
