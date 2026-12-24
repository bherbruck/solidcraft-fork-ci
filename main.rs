#![allow(dead_code)]
mod open_with;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a[1] == "raw" {
        // An argument exactly as written, to compare other ways to say it.
        use std::os::windows::process::CommandExt;
        println!("RAW {}", a[2]);
        let _ = std::process::Command::new("explorer").raw_arg(&a[2]).creation_flags(0x08000000).spawn().and_then(|mut c| c.wait());
    } else {
        open_with::show_in_folder(&a[2]);
        std::thread::sleep(std::time::Duration::from_secs(8));
    }
}
