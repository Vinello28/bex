use std::path::PathBuf;

fn main() {
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("linux") {
        let manifest_dir =
            PathBuf::from(std::env::var_os("CARGO_MANIFEST_DIR").expect("CARGO_MANIFEST_DIR"));
        let version_script = manifest_dir.join("linux-exports.map");
        println!("cargo:rerun-if-changed=linux-exports.map");
        println!(
            "cargo:rustc-link-arg-bin=bex-latex-studio=-Wl,--version-script={}",
            version_script.display()
        );
    }
    tauri_build::build()
}
