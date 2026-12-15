use std::{env, fs, path::PathBuf};

fn main() {
    napi_build::setup();
    println!("cargo:rerun-if-env-changed=UTOK_GCC_DIR");
    let lib = if let Some(gcc) = env::var_os("UTOK_GCC_DIR") {
        PathBuf::from(gcc).join("libgcc_eh.a")
    } else {
        let output = std::process::Command::new("cc").arg("-print-file-name=libgcc_eh.a")
            .output().expect("query GCC runtime");
        PathBuf::from(std::str::from_utf8(&output.stdout).unwrap().trim())
    };
    assert!(lib.is_file(), "libgcc_eh.a is required for static unwinding");
    println!("cargo:rustc-link-search=native={}", lib.parent().unwrap().display());
    println!("cargo:rustc-link-lib=static=gcc_eh");
    let root = PathBuf::from(env::var_os("UTOK_SOURCE").expect("Use npm run build to prepare utok"));
    println!("cargo:rerun-if-env-changed=UTOK_SOURCE");
    println!("cargo:rerun-if-changed={}", root.display());
    println!("cargo:rerun-if-changed=encodings.tsv");
    let mut code = format!(
        "#[allow(dead_code)] #[path={:?}] mod utils;\n#[allow(dead_code, unused_imports)] #[path={:?}] mod utok;\n",
        root.join("src/utils.rs"), root.join("src/utok/mod.rs")
    );
    code.push_str("fn parse_encoding(name: &str) -> Option<utok::Encoding> { Some(match name {\n");
    for line in include_str!("encodings.tsv").lines() {
        let (name, variant) = line.split_once('\t').expect("encoding name and variant");
        code.push_str(&format!("{name:?} => utok::Encoding::{variant},\n"));
    }
    code.push_str("_ => return None, }) }\n");
    let out = PathBuf::from(env::var_os("OUT_DIR").unwrap());
    fs::write(out.join("engine.rs"), code).unwrap();
}
