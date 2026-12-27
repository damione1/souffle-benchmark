// Mêmes options de liaison que app/build.rs (elles ne se transmettent pas aux programmes qui utilisent la bibliothèque).
fn main() {
    if let Ok(o) = std::process::Command::new("clang").arg("--print-resource-dir").output() {
        let d = String::from_utf8_lossy(&o.stdout).trim().to_string();
        println!("cargo:rustc-link-search=native={d}/lib/darwin");
        println!("cargo:rustc-link-lib=static=clang_rt.osx");
    }
    println!("cargo:rustc-link-arg=-Wl,-rpath,/usr/lib/swift");
    println!("cargo:rustc-link-arg=-Wl,-weak_framework,Speech");
}
