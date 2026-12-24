//! Prints what the planar boolean makes of outlines with very short segments.
extern crate solidcraft_kernel_solidcore as solidcraft_kernel;
use solidcore_record::{Loop2, Region2, Seg2, Vec2};
use solidcraft_geom::prelude::*;
use solidcraft_kernel::{BoolOp, planar_regions_boolean};
struct R(u64);
impl R {
    fn u(&mut self) -> f64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 11) as f64 / (1u64 << 53) as f64
    }
    fn r(&mut self, a: f64, b: f64) -> f64 {
        a + (b - a) * self.u()
    }
    fn n(&mut self, n: usize) -> usize {
        ((self.u() * n as f64) as usize).min(n - 1)
    }
}
fn area(l: &Loop2) -> f64 {
    let mut s = 0.0;
    for g in &l.segs {
        let n = if matches!(g, Seg2::Line { .. }) { 1 } else { 400 };
        for i in 0..n {
            let (p, q) = (g.point_at(i as f64 / n as f64), g.point_at((i + 1) as f64 / n as f64));
            s += (p.x * q.y - q.x * p.y) / 2.0;
        }
    }
    s.abs()
}
fn whole(r: &[Region2]) -> f64 {
    r.iter().map(|r| area(&r.outer) - r.holes.iter().map(area).sum::<f64>()).sum()
}
fn rect(x0: f64, y0: f64, x1: f64, y1: f64) -> Region2 {
    Region2 { outer: Loop2::polygon(&[Vec2::new(x0, y0), Vec2::new(x1, y0), Vec2::new(x1, y1), Vec2::new(x0, y1)]), holes: vec![] }
}
fn outline(q: &mut R, s: f64) -> (Loop2, String) {
    let n = 3 + q.n(5);
    let mix = q.n(4);
    let mut v = vec![];
    for k in 0..n {
        let a = std::f64::consts::TAU * (k as f64 + q.r(-0.25, 0.25)) / n as f64;
        let d = s * q.r(0.65, 1.0);
        v.push(Vec2::new(d * a.cos(), d * a.sin()));
    }
    let mut at: Vec<Vec<Vec2>> = v.iter().map(|p| vec![*p]).collect();
    let mut tag = String::new();
    let hits = 1 + q.n(2);
    let mut steps = vec![0; n];
    for _ in 0..hits {
        steps[q.n(n)] = [1, 1, 1, 2, 3][q.n(5)];
    }
    for k in 0..n {
        for _ in 0..steps[k] {
            let e = 10f64.powf(q.r(-8.5, -4.5));
            let a = if q.u() < 0.5 { q.r(0.0, 6.28) } else { q.n(4) as f64 * std::f64::consts::FRAC_PI_2 };
            let o = *at[k].last().unwrap();
            at[k].push(Vec2::new(o.x + e * a.cos(), o.y + e * a.sin()));
        }
    }
    let kinds: Vec<usize> = (0..n).map(|_| match mix { 0 => 0, 1 => q.n(2), 2 => 2 * q.n(2), _ => q.n(3) }).collect();
    let mut segs = vec![];
    for k in 0..n {
        for w in at[k].windows(2) {
            segs.push(Seg2::Line { a: w[0], b: w[1] });
        }
        if steps[k] > 0 {
            tag += &format!("{}{}{} ", "las".as_bytes()[kinds[(k + n - 1) % n]] as char, steps[k], "las".as_bytes()[kinds[k]] as char);
        }
        let (a, b) = (*at[k].last().unwrap(), at[(k + 1) % n][0]);
        let d = Vec2::new(b.x - a.x, b.y - a.y);
        let h = q.r(0.03, 0.17) * if q.u() < 0.5 { 1.0 } else { -1.0 };
        segs.push(match kinds[k] {
            0 => Seg2::Line { a, b },
            1 => {
                // the chord's middle, `h` chords off it on the right for h > 0: the arc's top
                let c = (d.x * d.x + d.y * d.y).sqrt();
                let f = h.abs() * c;
                let radius = (c * c / 4.0 + f * f) / (2.0 * f);
                let side = h.signum();
                let (nx, ny) = (d.y / c * side, -d.x / c * side);
                let m = Vec2::new((a.x + b.x) / 2.0, (a.y + b.y) / 2.0);
                let center = Vec2::new(m.x - nx * (radius - f), m.y - ny * (radius - f));
                let start = (a.y - center.y).atan2(a.x - center.x);
                let end = (b.y - center.y).atan2(b.x - center.x);
                let mut sweep = end - start;
                while sweep > std::f64::consts::PI { sweep -= std::f64::consts::TAU; }
                while sweep < -std::f64::consts::PI { sweep += std::f64::consts::TAU; }
                Seg2::Arc { center, radius, start, sweep }
            }
            _ => Seg2::Cubic { p0: a, p1: Vec2::new(a.x + d.x / 3.0 + d.y * h, a.y + d.y / 3.0 - d.x * h), p2: Vec2::new(a.x + d.x / 1.5 + d.y * h / 2.0, a.y + d.y / 1.5 - d.x * h / 2.0), p3: b },
        });
    }
    (Loop2 { segs }, tag)
}
#[test]
fn short_steps() {
    std::thread::scope(|sc| {
        for t in 0..8u64 {
            sc.spawn(move || {
                for i in (t..2400).step_by(8) {
                    let mut q = R(0x9E37_79B9_7F4A_7C15u64.wrapping_mul(i + 1));
                    q.u();
                    let s = [2.0, 10.0, 40.0][q.n(3)];
                    let (l, tag) = outline(&mut q, s);
                    let a = area(&l);
                    let o = Region2 { outer: l.clone(), holes: vec![] };
                    let big = rect(-3.0 * s, -3.0 * s, 3.0 * s, 3.0 * s);
                    let half = rect(0.1 * s, -3.0 * s, 3.0 * s, 3.0 * s);
                    let ring = Region2 { outer: big.outer.clone(), holes: vec![l.reversed()] };
                    let far = rect(5.0 * s, 0.0, 6.0 * s, s);
                    let b = 36.0 * s * s;
                    let tol = [1e-7, 1e-7, 1e-6, 1e-4][q.n(4)];
                    let o = std::slice::from_ref(&o);
                    let run = |x: &[Region2], y: &[Region2], op, want: Option<f64>| match planar_regions_boolean(x, y, op, tol) {
                        Ok(r) => {
                            let w = whole(&r);
                            format!("{}:{:.4}{}", r.len(), w, want.map_or("", |z| if (w - z).abs() < 1e-2 { "=" } else { "!" }))
                        }
                        Err(e) => format!("E{}", e.to_string().replace(' ', "_")),
                    };
                    let out = [
                        run(o, &[big.clone()], BoolOp::Intersect, Some(a)),
                        run(&[big.clone()], o, BoolOp::Cut, Some(b - a)),
                        run(o, &[half.clone()], BoolOp::Intersect, None),
                        run(o, &[half.clone()], BoolOp::Union, None),
                        run(&[ring.clone()], &[half], BoolOp::Intersect, None),
                        run(o, &[far], BoolOp::Union, Some(a + s * s)),
                    ];
                    let st: Vec<String> = l.segs.iter().map(|g| { let (a, b) = (g.point_at(0.0), g.point_at(1.0)); let d = ((a.x - b.x).powi(2) + (a.y - b.y).powi(2)).sqrt(); if d < 1e-4 { format!("{d:.1e}") } else { "-".into() } }).collect();
                    println!("CASE {i} {tol} {tag}[{}]| {}", st.join(","), out.join(" "));
                }
            });
        }
    });
}
