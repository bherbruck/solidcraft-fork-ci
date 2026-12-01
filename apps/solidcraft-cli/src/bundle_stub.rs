//! The `solidcraft-cli` each desktop package installs beside the app.
//!
//! A package holds one copy of the engine: this small program starts the app's own executable as
//! the CLI (`SolidCraft --cli …`), so the package does not carry a second, nearly identical binary
//! (`packaging/*/package.*`). The CLI-only downloads and the Python client get the real CLI on
//! every platform.
//!
//! On Windows the app is a window program (no console of its own), so this launcher stays running:
//! it starts `solidcraft.exe --cli …` with the same standard input, output and error, lets Ctrl+C
//! reach the app (which shares this console; see `cli_console` in the app) instead of ending this
//! launcher first, ends the app if the launcher is ended (a job object), and exits with the app's
//! exit code. The app loads its window libraries (OpenGL, DWM, themes, UI Automation) only when it
//! opens a window, so this works on Windows Server Core, which has none of them.
#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]
// Denied, not forbidden: the Windows launcher's console and job calls (`windows` below) have no
// safe API.
#![deny(unsafe_code)]

use std::process::ExitCode;

/// The app's executable beside this program.
#[cfg(unix)]
const APP: &str = if cfg!(target_os = "macos") { "SolidCraft" } else { "solidcraft" };

/// The app's executable beside this program. `current_exe` can name the PATH symlink a package
/// installed rather than the launcher itself, so resolve the link first and then look beside the
/// real launcher; a direct launch from inside the package resolves to itself.
#[cfg(unix)]
fn app_beside_this_program() -> Option<std::path::PathBuf> {
    let exe = std::env::current_exe().ok()?;
    let exe = std::fs::canonicalize(&exe).unwrap_or(exe);
    let app = exe.parent()?.join(APP);
    app.is_file().then_some(app)
}

#[cfg(unix)]
fn main() -> ExitCode {
    use std::io::Write as _;
    use std::os::unix::process::CommandExt as _;

    let Some(app) = app_beside_this_program() else {
        let _ = writeln!(std::io::stderr(), "solidcraft-cli: SolidCraft is not beside this program ({APP}); install the package again");
        return ExitCode::FAILURE;
    };
    // `exec` replaces this process, so the CLI keeps its standard input, output and signals.
    let error = std::process::Command::new(&app).arg("--cli").args(std::env::args_os().skip(1)).exec();
    let _ = writeln!(std::io::stderr(), "solidcraft-cli: cannot start {}: {error}", app.display());
    ExitCode::FAILURE
}

#[cfg(windows)]
fn main() -> ExitCode {
    use std::io::Write as _;

    let app = std::env::current_exe().ok().and_then(|exe| Some(exe.parent()?.join("solidcraft.exe"))).filter(|app| app.is_file());
    let Some(app) = app else {
        let _ = writeln!(std::io::stderr(), "solidcraft-cli: SolidCraft is not beside this program (solidcraft.exe); install SolidCraft again");
        return ExitCode::FAILURE;
    };
    windows::leave_ctrl_c_to_the_app();
    let mut child = match std::process::Command::new(&app).arg("--cli").args(std::env::args_os().skip(1)).spawn() {
        Ok(child) => child,
        Err(error) => {
            let _ = writeln!(std::io::stderr(), "solidcraft-cli: cannot start {}: {error}", app.display());
            return ExitCode::FAILURE;
        }
    };
    windows::end_with_this_process(&child);
    match child.wait() {
        // The app's own code, also an NTSTATUS such as STATUS_CONTROL_C_EXIT after Ctrl+C.
        Ok(status) => std::process::exit(status.code().unwrap_or(1)),
        Err(error) => {
            let _ = writeln!(std::io::stderr(), "solidcraft-cli: lost {}: {error}", app.display());
            ExitCode::FAILURE
        }
    }
}

#[cfg(windows)]
#[allow(unsafe_code)]
mod windows {
    use std::os::windows::io::AsRawHandle as _;
    use windows_sys::Win32::Foundation::{FALSE, TRUE};
    use windows_sys::core::BOOL;
    use windows_sys::Win32::System::Console::{CTRL_BREAK_EVENT, CTRL_C_EVENT, SetConsoleCtrlHandler};
    use windows_sys::Win32::System::JobObjects::{
        AssignProcessToJobObject, CreateJobObjectW, JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE, JOBOBJECT_EXTENDED_LIMIT_INFORMATION,
        JobObjectExtendedLimitInformation, SetInformationJobObject,
    };

    /// Ctrl+C and Ctrl+Break go to every program on the console: the app (attached to it) ends
    /// on its own, and this launcher waits for it to pass its exit code on. A closing console still
    /// ends the launcher, and the job object then ends the app.
    unsafe extern "system" fn handler(event: u32) -> BOOL {
        if event == CTRL_C_EVENT || event == CTRL_BREAK_EVENT { TRUE } else { FALSE }
    }

    pub fn leave_ctrl_c_to_the_app() {
        // SAFETY: registers a handler with the signature the API expects; it touches no state.
        unsafe {
            SetConsoleCtrlHandler(Some(handler), TRUE);
        }
    }

    /// Put the app in a job that ends it when this launcher ends, however that happens (an MCP
    /// client closing its server, Task Manager), so no engine is left running without a caller.
    /// The job handle stays open until this process exits.
    pub fn end_with_this_process(child: &std::process::Child) {
        // SAFETY: plain Win32 calls on a fresh job handle and the child's live process handle;
        // the limit struct is zeroed and then filled with the one flag, as the API documents.
        unsafe {
            let job = CreateJobObjectW(std::ptr::null(), std::ptr::null());
            if job.is_null() {
                return;
            }
            let mut limits: JOBOBJECT_EXTENDED_LIMIT_INFORMATION = std::mem::zeroed();
            limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
            let size = std::mem::size_of::<JOBOBJECT_EXTENDED_LIMIT_INFORMATION>() as u32;
            if SetInformationJobObject(job, JobObjectExtendedLimitInformation, (&raw const limits).cast(), size) != 0 {
                AssignProcessToJobObject(job, child.as_raw_handle());
            }
        }
    }
}

/// Other platforms build this bin for the workspace, but no package ships it there.
#[cfg(not(any(unix, windows)))]
fn main() -> ExitCode {
    use std::io::Write as _;
    let _ = writeln!(std::io::stderr(), "solidcraft-cli: this launcher starts the SolidCraft app's CLI on Windows, macOS, Linux and FreeBSD");
    ExitCode::FAILURE
}
