"""Adds timing prints (no behaviour change but a wait for the GPU at each frame's end) to a solidcraft checkout."""
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
US = "std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_micros()).unwrap_or(0)"
def edit(path, pattern, repl):
    p = root / path; s = p.read_text(encoding="utf-8")
    s, n = re.subn(pattern, lambda m: repl(m), s, count=1)
    assert n == 1, (path, pattern); p.write_text(s, encoding="utf-8", newline="\n")
edit("crates/window-gpu/src/painter.rs",
     r"        if let Some\(vsync_sec\) = painted \{\n(?=            return vsync_sec;)",
     lambda m: m.group(0) + "            if let Some((device, _)) = &device {\n                let _ = device.poll(wgpu::PollType::Wait { submission_index: None, timeout: None });\n            }\n"
       f'            eprintln!("PROBE frame {{}} {{}}", {US}, vsync_sec * 1000.0);\n')
edit("crates/ui-egui/src/lib.rs", r"        self\.frame_ms = now_ms\(\) - t0;\n",
     lambda m: m.group(0) + f'        eprintln!("PROBE update {{}} {{}}", {US}, self.frame_ms);\n')
edit("crates/ui-egui/src/drawing_sheet_page.rs",
     r"        marks\.paint_(?:except|with)\(&painter, &at, visible, colours, ppp as f32, &page\.pictures, &live[^\n]*\);\n",
     lambda m: m.group(0) + f'        eprintln!("PROBE sheet {{}} {{}} {{}} {{:?}}", {US}, marks.generation, marks.groups.len(), at.screen(Vec2::ZERO));\n')
print("probe added to", root)
