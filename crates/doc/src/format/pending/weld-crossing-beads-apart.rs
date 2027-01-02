//! Nothing new is saved. With Merge crossing beads off, two beads of one weld that run into each other are bodies of their
//! own everywhere, each with the metal they share. They used to come out as one body round some corners and across narrow
//! gaps, with that metal in it once, so such a weld saved by an older build can weigh more when it is built again. A design
//! without this change that shows one says so once as it opens (`tell_rebuilt_welds` in `format.rs`; no step is needed),
//! until it is saved again. The last release opens a design with this change with a warning about the newer format number,
//! and builds its beads its own way.
