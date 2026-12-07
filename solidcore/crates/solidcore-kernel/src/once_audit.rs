//! AUDIT ONLY, never pushed (check-once workstream, 2026-12-06): counts how many times each
//! proof or check runs on the same input. Set `SC_ONCE_AUDIT=<file>`; the table is rewritten
//! there every 300 ms (name, calls, distinct inputs, repeat calls, total s, repeat s, top repeat).
//! The input key is the 128-bit digest of the inputs' debug text (every double written exactly),
//! or of their content where a hook passes a content digest instead.

use std::collections::HashMap;
use std::fmt::Debug;
use std::sync::{Mutex, OnceLock};
use std::time::Instant;

use crate::geom::content::{ContentId, Digest};

#[derive(Default)]
struct Row {
    calls: u64,
    ns: u128,
    repeat_calls: u64,
    repeat_ns: u128,
    inputs: HashMap<ContentId, u64>,
}

struct State {
    rows: HashMap<String, Row>,
    last_write: Instant,
}

fn path() -> Option<&'static str> {
    static PATH: OnceLock<Option<String>> = OnceLock::new();
    PATH.get_or_init(|| std::env::var("SC_ONCE_AUDIT").ok())
        .as_deref()
}

fn state() -> &'static Mutex<State> {
    static S: OnceLock<Mutex<State>> = OnceLock::new();
    S.get_or_init(|| {
        Mutex::new(State {
            rows: HashMap::new(),
            last_write: Instant::now(),
        })
    })
}

/// Whether the audit is on.
#[must_use]
pub fn on() -> bool {
    path().is_some()
}

/// One running call; its time is kept when it drops.
pub struct Guard {
    name: String,
    key: ContentId,
    start: Instant,
}

/// The digest of the inputs' debug text.
#[must_use]
pub fn key_of(parts: &[&dyn Debug]) -> ContentId {
    let mut d = Digest::new();
    for p in parts {
        let _ = std::fmt::write(&mut d, format_args!("{p:?}\u{1}"));
    }
    d.finish()
}

/// Starts timing a call of `name` on the inputs `parts`; `None` when the audit is off.
#[must_use]
pub fn enter(name: &str, parts: &[&dyn Debug]) -> Option<Guard> {
    if !on() {
        return None;
    }
    let key = key_of(parts);
    Some(Guard {
        name: name.to_owned(),
        key,
        start: Instant::now(),
    })
}

/// As [`enter`], with the key already worked out.
#[must_use]
pub fn enter_key(name: &str, key: ContentId) -> Option<Guard> {
    if !on() {
        return None;
    }
    Some(Guard {
        name: name.to_owned(),
        key,
        start: Instant::now(),
    })
}

impl Drop for Guard {
    fn drop(&mut self) {
        let ns = self.start.elapsed().as_nanos();
        let mut s = state().lock().unwrap_or_else(std::sync::PoisonError::into_inner);
        let row = s.rows.entry(std::mem::take(&mut self.name)).or_default();
        row.calls += 1;
        row.ns += ns;
        let seen = row.inputs.entry(self.key).or_insert(0);
        if *seen > 0 {
            row.repeat_calls += 1;
            row.repeat_ns += ns;
        }
        *seen += 1;
        if s.last_write.elapsed().as_millis() > 300 {
            s.last_write = Instant::now();
            write(&s);
        }
    }
}

fn write(s: &State) {
    let Some(p) = path() else { return };
    let mut rows: Vec<_> = s.rows.iter().collect();
    rows.sort_by(|a, b| b.1.repeat_ns.cmp(&a.1.repeat_ns));
    let mut out = String::from("name\tcalls\tdistinct\trepeat_calls\ttotal_s\trepeat_s\tmax_same\n");
    for (name, r) in rows {
        let max_same = r.inputs.values().copied().max().unwrap_or(0);
        out.push_str(&format!(
            "{name}\t{}\t{}\t{}\t{:.3}\t{:.3}\t{max_same}\n",
            r.calls,
            r.inputs.len(),
            r.repeat_calls,
            r.ns as f64 * 1e-9,
            r.repeat_ns as f64 * 1e-9,
        ));
    }
    let tmp = format!("{p}.tmp");
    if std::fs::write(&tmp, out).is_ok() {
        let _ = std::fs::rename(tmp, p);
    }
}

/// Writes the table now.
pub fn flush() {
    if on() {
        write(&state().lock().unwrap_or_else(std::sync::PoisonError::into_inner));
    }
}

/// The digest of a body's geometry: every face's surface and every edge's curve and interval,
/// in list order (audit only).
#[must_use]
pub fn body_key(b: &crate::topology::Brep) -> ContentId {
    let mut d = Digest::new();
    for &f in b.face_list() {
        if let Ok(face) = b.face(f) {
            d.hashed(&key_mixed(&[&face.surface], &[]));
        }
    }
    for &e in b.edge_list() {
        if let Ok(edge) = b.edge(e) {
            d.hashed(&key_mixed(&[&edge.curve, &edge.interval], &[]));
        }
    }
    let _ = std::fmt::write(&mut d, format_args!("{:?}", b.tolerance()));
    d.finish()
}

/// A value keyed by its content digest where it has one, else by its debug text.
pub trait Keyed: crate::geom::content::Content + Debug {}
impl<T: crate::geom::content::Content + Debug + ?Sized> Keyed for T {}

/// The key of `parts` (content first, debug text where a part has no digest) and `extra`.
#[must_use]
pub fn key_mixed(parts: &[&dyn Keyed], extra: &[&dyn Debug]) -> ContentId {
    let mut d = Digest::new();
    for p in parts {
        let mut c = Digest::new();
        if p.content(&mut c).is_some() {
            d.tag(1);
            d.hashed(&c.finish());
        } else {
            d.tag(2);
            let _ = std::fmt::write(&mut d, format_args!("{p:?}"));
        }
    }
    for e in extra {
        let _ = std::fmt::write(&mut d, format_args!("{e:?}\u{1}"));
    }
    d.finish()
}

/// As [`enter`], keyed by [`key_mixed`].
#[must_use]
pub fn enter_mixed(name: &str, parts: &[&dyn Keyed], extra: &[&dyn Debug]) -> Option<Guard> {
    if !on() {
        return None;
    }
    enter_key(name, key_mixed(parts, extra))
}
