//! Where the runs of one fillet, each a bead of its own with square ends, meet: round an outside corner,
//! which only one bead over both runs closes, or in an inside one, where the two cross and are joined
//! afterwards ([`super::crossings_joined`]). One weld has both (#24180 B12-1: an angle's foot; B18-5: a
//! rib's end and its upright).

use super::{MOST_JOINTS_ALONE, TOUCH, distance_within, dot, joint_faces, vadd, vscale, vsub, vunit};
use crate::weld_fillet::{Fillet, FilletNotice, FilletPick};
use solidcraft_kernel::Body;

/// How beads built apart meet ([`meeting`]).
pub(super) struct Meeting {
    /// The pairs that meet at an outside corner.
    pub corners: Vec<[usize; 2]>,
    /// Whether any two cross in an inside corner.
    pub crosses: bool,
    /// The pairs of `corners` that only touch there, their roots ending apart: told where crossing beads stay apart
    /// ([`meeting_apart`]).
    pub touches: Vec<[usize; 2]>,
}

/// How `beads` meet. At an outside corner an end of an edge of one lies on the other, and neither runs
/// into the other there; in an inside corner they overlap (a gusset's foot and its edge on a post,
/// crossing webs' feet).
pub(super) fn meeting(beads: &[&Body]) -> Meeting {
    let corners: Vec<Vec<[f64; 3]>> = beads.iter().map(|bead| edge_ends(bead)).collect();
    let middle = |i: usize| {
        let k = corners[i].len().max(1) as f64;
        corners[i].iter().fold([0.0; 3], |s, p| vadd(s, vscale(*p, 1.0 / k)))
    };
    // a corner of `i` lying on `j`, a step from it into `i`: inside `j` where they overlap
    let overlap = |i: usize, j: usize, v: [f64; 3]| {
        let to = vsub(middle(i), v);
        let step = (0.05 * dot(to, to).sqrt()).min(0.5);
        vunit(to).is_some_and(|d| beads[j].contains(vadd(v, vscale(d, step)).into()))
    };
    let (mut touching, mut crossing): (Vec<[usize; 2]>, Vec<[usize; 2]>) = (Vec::new(), Vec::new());
    for (i, ends) in corners.iter().enumerate() {
        for (k, &v) in ends.iter().enumerate() {
            // (a corner is the end of each edge there: asked once)
            if ends[..k].contains(&v) {
                continue;
            }
            for (j, b) in beads.iter().enumerate() {
                let pair = [i.min(j), i.max(j)];
                if j == i || crossing.contains(&pair) || distance_within(b, v, TOUCH) > TOUCH {
                    continue;
                }
                let pairs = if overlap(i, j, v) { &mut crossing } else { &mut touching };
                if !pairs.contains(&pair) {
                    pairs.push(pair);
                }
            }
        }
    }
    touching.retain(|pair| !crossing.contains(pair));
    Meeting { corners: touching, crosses: !crossing.is_empty(), touches: Vec::new() }
}

/// [`meeting`] of beads that stay bodies of their own where they cross, each with the joint it lies in. Two cross wherever
/// they share metal, by the measure that splits them afterwards ([`super::beads_cross`]): beads side by side across a gap
/// run into each other all along, with no end of the one on the other. They meet round a corner where their roots end at
/// one point; an end of the one may also only touch the other, on the block across the gap.
pub(super) fn meeting_apart(beads: &[(&FilletPick, &Body)], parts: &[(&str, &Body)]) -> Meeting {
    let mut met = meeting(&beads.iter().map(|(_, bead)| *bead).collect::<Vec<_>>());
    for (j, (_, b)) in beads.iter().enumerate() {
        for (i, (_, a)) in beads[..j].iter().enumerate() {
            if super::beads_cross(a, b) {
                met.corners.retain(|pair| *pair != [i, j]);
                met.crosses = true;
            }
        }
    }
    // the ends of a bead's edges on both parts of its joint
    let root_ends = |(joint, bead): &(&FilletPick, &Body)| -> Vec<[f64; 3]> {
        let Some((_, on)) = joint_faces(joint, parts) else { return Vec::new() };
        let ends = edge_ends(bead).into_iter();
        ends.filter(|&v| on.iter().all(|&(part, _, _)| distance_within(parts[part].1, v, TOUCH) <= TOUCH)).collect()
    };
    let roots: Vec<Vec<[f64; 3]>> = beads.iter().map(root_ends).collect();
    let at_one_point = |a: &[f64; 3], b: &[f64; 3]| {
        let off = vsub(*a, *b);
        dot(off, off).sqrt() <= TOUCH
    };
    let round_a_corner = |&[a, b]: &[usize; 2]| roots[a].iter().any(|v| roots[b].iter().any(|w| at_one_point(v, w)));
    met.touches = met.corners.iter().filter(|pair| !round_a_corner(pair)).copied().collect();
    met
}

/// Where the edges of `bead` end.
fn edge_ends(bead: &Body) -> Vec<[f64; 3]> {
    let edges = bead.edge_faces_and_points();
    edges.iter().flat_map(|(_, points)| points.first().into_iter().chain(points.last())).map(|v| [v.x, v.y, v.z]).collect()
}

/// Makes the rows of `pair` in `row`, each bead's by its first one, one.
fn unite(row: &mut [usize], [a, b]: [usize; 2]) {
    let (keep, gone) = (row[a].min(row[b]), row[a].max(row[b]));
    row.iter_mut().filter(|r| **r == gone).for_each(|r| *r = keep);
}

/// The fillet on `joints` as one bead for each row of them that meets round outside corners, all in one
/// [`Fillet`]. A joint alone in its row keeps its prism (`prisms`, in the joints' order, of all but the
/// `undone`), any other bead is `build`'s. `None` where one does not build, where all the joints are one
/// row (`build` had them already), and for more than [`MOST_JOINTS_ALONE`], but where crossing beads are asked
/// apart: then with the parts they lie on ([`meeting_apart`]).
pub(super) fn rows(
    joints: &[FilletPick],
    undone: &[FilletPick],
    prisms: &[Body],
    apart: Option<&[(&str, &Body)]>,
    build: impl Fn(&[FilletPick]) -> Option<Fillet>,
) -> Option<Fillet> {
    if joints.len() < 2 || (joints.len() > MOST_JOINTS_ALONE && apart.is_none()) {
        return None;
    }
    let mut prisms = prisms.iter();
    let (mut beads, mut fillets) = (Vec::new(), Vec::new());
    for joint in joints {
        let fillet = if undone.contains(joint) { Some(build(std::slice::from_ref(joint))?) } else { None };
        beads.push(match &fillet {
            Some(fillet) => fillet.body.clone(),
            None => prisms.next()?.clone(),
        });
        fillets.push(fillet);
    }
    let met = match apart {
        Some(parts) => meeting_apart(&joints.iter().zip(&beads).collect::<Vec<_>>(), parts),
        None => meeting(&beads.iter().collect::<Vec<_>>()),
    };
    // each joint's row, by its first joint
    let mut row: Vec<usize> = (0..joints.len()).collect();
    met.corners.iter().filter(|pair| !met.touches.contains(pair)).for_each(|&pair| unite(&mut row, pair));
    // what each row is laid as, at its first joint: the builder's bead, or the prism of a joint alone
    let mut laid: Vec<Option<Laid>> = joints.iter().map(|_| None).collect();
    loop {
        if row.iter().all(|&r| r == 0) {
            return None;
        }
        for k in 0..joints.len() {
            // (in the row of a joint before it, or laid already)
            if row[k] != k || laid[k].is_some() {
                continue;
            }
            let own: Vec<usize> = (0..joints.len()).filter(|&i| row[i] == k).collect();
            let fillet = if own.len() == 1 { fillets[k].take() } else { Some(build(&own.iter().map(|&i| joints[i]).collect::<Vec<_>>())?) };
            laid[k] = Some(match fillet {
                Some(mut fillet) => {
                    fillet.notices.iter_mut().for_each(|n| number(n, &own));
                    Laid::Built(Box::new(fillet))
                }
                None => Laid::Prism(beads[k].clone()),
            });
        }
        // two rows that only touch are one, unless they cross as they are laid (their corners run on past the prisms)
        let cross = |a: usize, b: usize| {
            let (Some(a), Some(b)) = (&laid[a], &laid[b]) else { return false };
            a.bodies().any(|a| b.bodies().any(|b| super::beads_cross(a, b)))
        };
        let Some(&pair) = met.touches.iter().find(|[a, b]| row[*a] != row[*b] && !cross(row[*a], row[*b])) else { break };
        pair.into_iter().for_each(|i| laid[row[i]] = None);
        unite(&mut row, pair);
    }
    let (mut built, mut alone): (Vec<Fillet>, Vec<Body>) = (Vec::new(), Vec::new());
    for laid in laid.into_iter().flatten() {
        match laid {
            Laid::Built(fillet) => built.push(*fillet),
            Laid::Prism(bead) => alone.push(bead),
        }
    }
    let mut built = built.into_iter();
    let mut all = built.next()?;
    for more in built {
        all.more.push(more.body);
        all.more.extend(more.more);
        all.notices.extend(more.notices);
        all.corners.extend(more.corners);
    }
    all.more.extend(alone);
    if apart.is_some() {
        // a bead that a part across it cuts in pieces: each a body of its own, as where the joints are built together
        let mut pieces = std::iter::once(all.body).chain(all.more).flat_map(|bead| match bead.lumps() {
            Ok(pieces) if pieces.len() > 1 => pieces,
            _ => vec![bead],
        });
        all.body = pieces.next()?;
        all.more = pieces.collect();
    }
    // (the prisms' paths are not measured here)
    all.length = None;
    Some(all)
}

/// What one row of [`rows`] is laid as.
enum Laid {
    Built(Box<Fillet>),
    Prism(Body),
}

impl Laid {
    fn bodies(&self) -> impl Iterator<Item = &Body> {
        let (first, more) = match self {
            Self::Built(fillet) => (&fillet.body, fillet.more.as_slice()),
            Self::Prism(bead) => (bead, &[][..]),
        };
        std::iter::once(first).chain(more)
    }
}

/// Names in `notice` of a row's bead the joint as the whole weld counts it: `own`, the row's joints.
pub(super) fn number(notice: &mut FilletNotice, own: &[usize]) {
    use FilletNotice as N;
    if let N::OtherSideIsAnotherEdge { joint }
    | N::ConvexityPastStandard { joint, .. }
    | N::ToeAngleUnderStandard { joint, .. }
    | N::AngleOutsideStandard { joint, .. }
    | N::AngleOutsidePreparation { joint, .. }
    | N::BranchPastPrequalified { joint, .. }
    | N::StopsPastFilletAngle { joint, .. }
    | N::StopsWhereLegLeavesFace { joint, .. }
    | N::StopsAtPartEnd { joint, .. }
    | N::StopsAtGap { joint, .. }
    | N::HoleUnderToe { joint, .. }
    | N::ToeNotProved { joint, .. }
    | N::RowPastJoint { joint, .. }
    | N::ThroatUnderMinimum { joint, .. }
    | N::ThroatThinner { joint, .. }
    | N::ThroatAcrossGap { joint, .. }
    | N::LegUnderMinimum { joint, .. }
    | N::LegPastEdge { joint, .. }
    | N::ConcavityPastStandard { joint, .. } = notice
        && let Some(&k) = own.get(joint.saturating_sub(1))
    {
        *joint = k + 1;
    }
}

/// A joint's two points and what each lies on ([`joint_faces`]).
type Joint = ([[f64; 3]; 2], [(usize, usize, [f64; 3]); 2]);

/// Whether `picks` name two joints or more and a wall among them leans, for [`super::foot::along`]. It
/// takes them as they are: their order says which part z1 lies on.
pub(super) fn under_leaning_walls(picks: &[FilletPick], parts: &[(&str, &Body)]) -> bool {
    let on: Option<Vec<Joint>> = picks.iter().map(|pick| joint_faces(pick, parts)).collect();
    picks.len() > 1 && on.is_some_and(|on| on.iter().any(|(_, [a, b])| dot(a.2, b.2).abs() > 1e-6))
}
