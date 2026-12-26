//! An `Intersect` link of a body or a face can say how its section is read (`section`: `sampled`, or
//! `unsettled` until it is next read; absent: exact). Sections are cut from the exact faces since
//! 0.69.0, which gives other curves than the fit to the display mesh before it, and offsets and
//! profiles saved with the old curves failed (#40999). Each such link of a design saved by 0.68.0 or
//! older is marked `sampled` as the design is read and keeps its curves. In a design saved since,
//! a link that holds only lines, arcs and circles is `unsettled`: its next reading tells.
//! The marks are set by the original format's number (`crate::project::mark_sampled_sections`), so
//! there is no step here. The last release warns about the newer format number, ignores the mark and
//! reads the section exactly, as it does in every older design.
