//! cs2-sdk-viewer — standalone desktop app for the SDK.
//!
//! Serves the `include/` dump output over a local HTTP server and renders it
//! in a WebView2 window. The page polls the server, so re-running the dumper
//! (which regenerates `include/`) updates the view live.
//!
//! Usage:
//!   cs2-sdk-viewer                  # serve <cwd>/include (or target/release/include)
//!   cs2-sdk-viewer <output-dir>     # serve a specific dump output
//!   cs2-sdk-viewer --port 8080

use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::thread;

use anyhow::{Context, Result};
use tao::event::{Event, WindowEvent};
use tao::event_loop::{ControlFlow, EventLoop};
use tao::window::WindowBuilder;
use wry::WebViewBuilder;

#[path = "../csgocompariso/mod.rs"]
mod csgocompariso;

/// The hosted site's template, compiled into the binary. The page switches to
/// live-fetch mode when it loads with `EMBEDDED = null`.
const TEMPLATE: &str = include_str!("../site/template.html");

/// Data endpoints the template fetches (relative to the include root).
const DATA_ENDPOINTS: &[(&str, &str)] = &[
    ("patterns/patterns.json", "application/json"),
    ("offsets/offsets.json", "application/json"),
    ("protobufs/protobufs.json", "application/json"),
    ("buttons.json", "application/json"),
    ("manifest.json", "application/json"),
    ("convars/convars.json", "application/json"),
    ("gameevents/gameevents.json", "application/json"),
    ("interfaces/vtables.json", "application/json"),
    ("schemas/schemas.json", "application/json"),
    ("entities/entities.json", "application/json"),
    ("weapons/weapons.json", "application/json"),
    ("engine/engine_structs.json", "application/json"),
    ("functions.json", "application/json"),
];

fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let (mut output, port, headless, comparison_override) = parse_args(&args);

    // Default output: <cwd>/target/release/include first, then <cwd>/include.
    if output.is_relative() {
        let cwd = std::env::current_dir()?;
        let target_include = cwd.join("target/release").join(&output);
        if target_include.join("manifest.json").exists() {
            output = target_include;
        } else {
            let cwd_include = cwd.join(&output);
            if cwd_include.join("manifest.json").exists() {
                output = cwd_include;
            }
        }
    }
    if !output.join("manifest.json").exists() {
        eprintln!(
            "no manifest.json in {} — run cs2-sdk first",
            output.display()
        );
        std::process::exit(1);
    }

    let root = Arc::new(output.canonicalize()?);

    // Comparison json location: explicit --comparison flag, else the project's
    // comparison/ dir when a project root exists (local dev), else next to data.
    let comparison_path = match comparison_override {
        Some(path) => path,
        None => match find_project_root(&root) {
            Some(project_root) => {
                let release_include = project_root.join("target/release/include");
                let comparison_input = if release_include.join("manifest.json").is_file() {
                    release_include
                } else {
                    root.as_ref().to_path_buf()
                };
                // The comparison pass crawls the whole fatality CSGO source tree,
                // which is slow on every launch. Only rebuild it in the background
                // when the fatality source is actually available (never headless —
                // in Docker we just serve whatever comparison.json already exists).
                let csgo_root = project_root
                    .parent()
                    .map(|p| p.join("sources/CSGO/fatality-source-fixed"));
                if !headless && csgo_root.map_or(false, |p| p.is_dir()) {
                    let project_root = project_root.clone();
                    let comparison_input = comparison_input.clone();
                    thread::spawn(move || {
                        let _ = csgocompariso::refresh(&project_root, &comparison_input);
                    });
                }
                project_root.join("src/comparison/comparison.json")
            }
            None => root
                .parent()
                .map(|p| p.join("src/comparison/comparison.json"))
                .unwrap_or_else(|| root.join("../src/comparison/comparison.json")),
        },
    };

    // Local HTTP server for live data. Headless (Docker/tunnel) binds 0.0.0.0.
    let bind_addr = if headless {
        ("0.0.0.0", port)
    } else {
        ("127.0.0.1", port)
    };
    let listener = TcpListener::bind(bind_addr).context("failed to bind local server")?;
    let addr = listener.local_addr()?;
    let serve_root = root.clone();
    thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            let root = serve_root.clone();
            let comparison = comparison_path.clone();
            thread::spawn(move || {
                let _ = handle_connection(stream, &root, &comparison);
            });
        }
    });

    let url = format!("http://{}", addr);

    if headless {
        // Server-only mode: no window, no event loop. Serve forever.
        println!("headless: serving {} at {}", root.display(), url);
        loop {
            thread::sleep(std::time::Duration::from_secs(3600));
        }
    }

    let event_loop = EventLoop::new();
    let window = WindowBuilder::new()
        .with_title("CS2 Universal SDK — Viewer")
        .with_inner_size(tao::dpi::LogicalSize::new(1280.0, 800.0))
        .build(&event_loop)?;

    #[cfg(target_os = "windows")]
    let _webview = WebViewBuilder::new()
        .with_url(&url)
        .with_new_window_req_handler(|url| {
            let _ = std::process::Command::new("cmd")
                .args(["/c", "start", "", &url])
                .spawn();
            true
        })
        .build(&window)
        .with_context(|| format!("failed to load {}", url))?;

    #[cfg(not(target_os = "windows"))]
    let _webview = {
        use tao::platform::unix::WindowExtUnix;
        use wry::WebViewBuilderExtUnix;
        let vbox = window
            .default_vbox()
            .ok_or_else(|| anyhow::anyhow!("no vbox available"))?;
        WebViewBuilder::new()
            .with_url(&url)
            .with_new_window_req_handler(|url| {
                let _ = std::process::Command::new("xdg-open").arg(&url).spawn();
                true
            })
            .build_gtk(vbox)
            .with_context(|| format!("failed to load {}", url))?
    };

    println!("serving {} at {}", root.display(), url);

    event_loop.run(move |event, _, control_flow| {
        *control_flow = ControlFlow::Wait;
        if let Event::WindowEvent {
            event: WindowEvent::CloseRequested,
            ..
        } = event
        {
            *control_flow = ControlFlow::Exit;
        }
    });
}

fn parse_args(args: &[String]) -> (PathBuf, u16, bool, Option<PathBuf>) {
    let mut output = PathBuf::from("include");
    let mut port: u16 = 8734;
    let mut headless = false;
    let mut comparison: Option<PathBuf> = None;
    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--port" => {
                if let Some(p) = args.get(i + 1).and_then(|s| s.parse().ok()) {
                    port = p;
                    i += 1;
                }
            }
            "--comparison" => {
                if let Some(p) = args.get(i + 1) {
                    comparison = Some(PathBuf::from(p));
                    i += 1;
                }
            }
            "--data" => {
                if let Some(p) = args.get(i + 1) {
                    output = PathBuf::from(p);
                    i += 1;
                }
            }
            "--headless" | "--serve" => headless = true,
            a if a.starts_with('-') => {}
            a => output = PathBuf::from(a),
        }
        i += 1;
    }
    (output, port, headless, comparison)
}

/// Serve one HTTP request. The page is the template with `EMBEDDED = null`
/// (live fetch mode); everything under `/data/` is read from the include root
/// on every request so a fresh dump is picked up immediately.
fn find_project_root(start: &Path) -> Option<PathBuf> {
    start
        .ancestors()
        .find(|path| path.join("Cargo.toml").is_file())
        .map(Path::to_path_buf)
}

fn handle_connection(
    mut stream: std::net::TcpStream,
    root: &Path,
    comparison: &Path,
) -> std::io::Result<()> {
    let mut buf = [0u8; 4096];
    let n = stream.read(&mut buf)?;
    let req = String::from_utf8_lossy(&buf[..n]);
    let request_line = req.lines().next().unwrap_or("GET / HTTP/1.1");
    let mut parts = request_line.split_whitespace();
    let _method = parts.next().unwrap_or("GET");
    let path = parts.next().unwrap_or("/");

    let (status, body, ctype) = match path {
        "/" | "/index.html" => {
            // live mode: no embedded data
            let html = TEMPLATE.replace("const EMBEDDED = __DATA__;", "const EMBEDDED = null;");
            ("200 OK", html.into_bytes(), "text/html; charset=utf-8")
        }
        "/log" => {
            let log = root.join("cs2-sdk.log");
            let body = std::fs::read(&log).unwrap_or_default();
            ("200 OK", body, "text/plain; charset=utf-8")
        }
        "/comparison.json" | "/data/comparison.json" => {
            let body = std::fs::read(comparison).unwrap_or_default();
            ("200 OK", body, "application/json")
        }
        _ if path.starts_with("/data/") => {
            let rel = path.trim_start_matches("/data/").replace('\\', "/");
            if let Some((endpoint, ctype)) = DATA_ENDPOINTS
                .iter()
                .find(|(endpoint, _)| endpoint.replace('\\', "/") == rel)
            {
                let target = root.join(endpoint);
                let body = std::fs::read(&target).unwrap_or_default();
                ("200 OK", body, *ctype)
            } else {
                ("404 Not Found", b"not found".to_vec(), "text/plain")
            }
        }
        _ => ("404 Not Found", b"not found".to_vec(), "text/plain"),
    };

    let header = format!(
        "HTTP/1.1 {}\r\nContent-Type: {}\r\nContent-Length: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n",
        status,
        ctype,
        body.len()
    );
    let _ = stream.write_all(header.as_bytes());
    let _ = stream.write_all(&body);
    let _ = stream.flush();
    Ok(())
}
