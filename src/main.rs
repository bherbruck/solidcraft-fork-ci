// Opens the real Open dialog with one filter first, prints the file chosen. args: old|new creo|all <folder>
fn patterns(e: &str, new: bool) -> Vec<String> {
    let n = if new && ["prt", "asm"].contains(&e) { 9 } else { 0 };
    std::iter::once(e.to_string()).chain((1..=n).map(|d| format!("{e}.{d}*"))).collect()
}
fn variants(exts: &[&str], new: bool) -> Vec<String> {
    let mut all: Vec<String> = vec![];
    for e in exts { for p in patterns(e, new) { for v in [p.to_ascii_lowercase(), p.to_ascii_uppercase()] { if !all.contains(&v) { all.push(v) } } } }
    all
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let new = a[1] == "new";
    let all = ["sc","scpart","scasm","scdrawing","json","step","stp","igs","iges","fcstd","3dm","prt","asm","kicad_pcb","kicad_pro","stl","3mf","obj","glb","gltf","usd","usda","usdc","usdz","ply","pcd","e57","xyz","pts","asc","urdf","sdf","xml","dxf","svg"];
    let (creo, every) = (variants(&["prt","asm"], new), variants(&all, new));
    let d = rfd::FileDialog::new().set_title("dlgtest").set_directory(&a[3]);
    let d = if a[2] == "creo" { d.add_filter("Creo", &creo).add_filter("Everything", &every) } else { d.add_filter("Everything", &every).add_filter("Creo", &creo) };
    println!("filter length {}", every.iter().map(|e| e.len() + 3).sum::<usize>());
    println!("CHOSEN {:?}", d.add_filter("All files", &["*"]).pick_file());
}
