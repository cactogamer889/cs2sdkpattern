fn main() {
    #[cfg(windows)]
    {
        let mut res = winresource::WindowsResource::new();
        res.set_icon("src/assets/icon.ico");
        if let Err(e) = res.compile() {
            eprintln!("warning: failed to embed icon: {e}");
        }
        println!("cargo:rerun-if-changed=src/assets/icon.ico");
    }
}
