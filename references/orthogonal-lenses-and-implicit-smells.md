# The 6 Orthogonal Code-Audit Lenses (Merging All 8+ "Implicit X" Smells)

LLMs excel when given **one sharp invariant to disprove across a codebase**, and degrade when asked to "find all bugs." Spawning `8 + 1` or `14 + 1` agents for every named smell backfires because tightly coupled smells mutate the exact same structs, event loops, and boundaries — flooding the Synthesizer with colliding edits.

Instead, we merge **all 8 classic `"Implicit X"` architectural smells** (plus closely coupled resource/reentrancy sub-smells and code-level checks from TigerStyle, Trail of Bits, and Ousterhout) into **6 Orthogonal Lenses** grouped strictly by **shared invariant**.

> **Why "Implicit Environmental Stability" (#7) is NOT a 7th Agent**
> External disruptions (focus loss, hardware/network hotplug, sleep/wake jumps) break three completely different invariants in three different subsystems. Giving a 7th agent "Environmental Stability" causes guaranteed 3-way collisions with Lenses 1, 3, and 5. Routing each disruption mechanism directly to its invariant owner eliminates overlap while keeping 100% coverage:
> - **Mid-gesture focus loss / `WM_CANCELMODE` / modal interrupt** -> **Lens 1** (State Machine `cancel()` & RAII exit)
> - **Hardware / NIC / GPU / disk hotplug & ghost devices** -> **Lens 3** (Stable Identity & Single Source of Truth)
> - **Sleep / resume clock jumps & hardware counter wraps/resets** -> **Lens 5** (Coordinate Frames, Units & Clock Continuity)

---

## Canonical Merge Table: 8+ "Implicit X" Smells & Code-Level Principal Checks -> 6 Lenses

| Canonical Lens | Primary Invariant | Merged Implicit Smells & Absorbed General Checks | Typical Failure Symptoms |
| :--- | :--- | :--- | :--- |
| **Lens 1**<br>Explicit State Machines & RAII Lifecycles | Exactly one valid state; deterministic cleanup on every exit or interrupt | • **#1 Implicit State Machine**<br>• **Implicit Resource Lifecycle** (paired acquire/release)<br>• **#7a Environmental Stability (Interrupts)**: focus loss, `WM_CANCELMODE`, tab/route abort | Mutually exclusive `bool`/`Option` flags (`dragging && resizing`, `modal && menu`); manual push/pop, timer, handle, or IME context leaking on early return or focus loss. |
| **Lens 2**<br>Temporal Ordering, Async Epochs & Reentrancy | Monotonic causality across preconditions, async replies & nested callbacks | • **#3 Implicit Preconditions / Temporal Coupling**<br>• **#5a Implicit Async Ordering** (stale worker races)<br>• **Implicit Reentrancy / Borrow** | Calling B before A breaks silently (e.g., IME preedit after `SelectAll`); late background worker response clobbers newer modal/selection when missing a `req_id` epoch guard; nested OS/UI callback mutating borrowed state. |
| **Lens 3**<br>Stable Identity & Single Source of Truth | Entities & derived views never drift across sort, filter, or hotplug | • **#2 Implicit Dual Source of Truth**<br>• **Implicit Identity** (volatile indices/PIDs)<br>• **#7b Environmental Stability (Hotplug)**: NIC/GPU/disk arrival/removal | Storing `idx` + `key` twice; selecting by raw array index (`usize`) or recyclable `pid`/slot; hit-test layout missing a `generation` epoch; paint vs. hit-test geometry diverging; empty hotplug list leaving ghost devices alive. |
| **Lens 4**<br>Transaction Atomicity & Honest Failure Semantics | Mutations commit atomically or roll back; failures are never swallowed or fabricated | • **#4 Implicit Failure & Non-Transactional Mutation**<br>• **Ousterhout Honest Return Types** (absorbed from General #2) | `let _ =` swallowing user-triggered save/OS-action errors; in-place `CREATE_ALWAYS`/truncate destroying valid config files mid-write; multi-step change leaving `step_a` mutated when `step_b` fails; returning fake `0`/`"OK"` when denied. |
| **Lens 5**<br>Coordinate Frames, Units & Clock Continuity | Dimensional & monotonic consistency across displays, locales & power states | • **#6 Implicit Units & Coordinate Frames**<br>• **#7c Environmental Stability (Clock/Counter Jumps)**: sleep/wake `dt` spikes, counter wrap/reset | Mixing physical `px` vs. logical `DIP`, wrong-monitor restore DPI, UTF-8 byte length (`s.len() * 5.6`) vs. shaped text width, inverted `right < left` clip rects at narrow viewports; sleep/wake QPC spikes or unsigned counter wrap corrupting rate graphs. |
| **Lens 6**<br>Trust Boundaries, Schema Contracts & TigerStyle Bounds | Every external input is canonicalized; every loop, buffer & cache has a hard ceiling | • **#8 Implicit Input Trust & ABI/Schema Contracts**<br>• **#5b Implicit Lifetimes & Unbounded Caches**<br>• **TigerStyle Explicit Bounds** (absorbed from General #1)<br>• **Trail of Bits Path/TOCTOU Guards** (absorbed from General #3) | Mixed-slash UNC/device paths (`\/`, `\??\`) or symlink/reparse TOCTOU; duplicate/out-of-range config or plugin keys; unverified FFI/ABI flags; unbounded `for i in 0..` / `u32::MAX` buffers; secondary maps (`prev_ws`, `ETW_BYTES_BY_PID`) growing forever without dead-key pruning or post-spike `shrink_to`. |

---

## Lens-by-Lens Audit Playbook & Canonical Fixes

### Lens 1 — Explicit State Machines & RAII Lifecycles
- **Hunt for**:
  - 3+ booleans or `Option<T>` fields tracking gestures, focus, modals, or connection phases (`is_dragging`, `is_resizing`, `pressed_target`, `active_panel`).
  - Paired acquire/release calls (`PushClip`/`PopClip`, `SetTimer`/`KillTimer`, `Lock`/`Unlock`, `Open`/`Close`, IME contexts) without RAII guards (`Drop` / `defer` / `try-finally`).
  - Unhandled OS/platform interruption exits (`WM_KILLFOCUS`, `WM_CANCELMODE`, `WM_CAPTURECHANGED`, tab switch, route change, standby hide) leaving stuck capture, ghost IME composition, or running timers behind.
- **Canonical Fix**:
  - Collapse mutually exclusive gesture/phase fields into a single algebraic `enum` (e.g., `enum PointerGesture { Idle, DragScroll, ResizeCol { ... }, Pressed { ... } }`) with one centralized `cancel()` transition invoked on every interruption.
  - Move ephemeral menu/modal sidecar targets inside the active enum variant so closing the overlay destroys them automatically.
  - Wrap every paired OS/graphics/lock resource in a `#[must_use]` RAII guard.

### Lens 2 — Temporal Ordering, Async Epochs & Reentrancy
- **Hunt for**:
  - Implicit call-order prerequisites ("caller must clear selection before starting IME preedit", "must initialize X before calling Y") with no type or single-entrypoint enforcement.
  - Async requests (RPC, DB query, worker thread, diagnostic scan) whose responses write directly into shared state without matching a monotonic `req_id` or `generation: u64`.
  - Unbounded or uncancelled in-flight work when the user clicks rapidly or dismisses a dialog.
  - Reentrant callbacks (OS message loops, modal dialogs, event emitters) invoked while holding a mutable borrow (`RefCell::borrow_mut`) or non-reentrant mutex.
- **Canonical Fix**:
  - Enforce ordering through explicit transition methods or typestate wrappers so callers cannot skip preconditions.
  - Stamp every async request with a monotonic `req_id: u64`; check `req_id == active_req_id` both inside the worker (early exit) and on delivery (discard or demote stale replies to non-clobbering notifications).
  - Decouple reentrant calls via asynchronous posting (`PostMessage` / microtask / channel) strictly outside mutable borrows, and coalesce duplicate periodic timer bursts.

### Lens 3 — Stable Identity & Single Source of Truth
- **Hunt for**:
  - Dual storage of the same state (`selected_idx` + `selected_key`, magic `u8` sort column, separate paint vs. hit-test vs. hover geometry formulas).
  - Selections, context menus, or pending confirmations holding `usize` row indices or recyclable IDs (`pid`, `nic_index`, `disk_index`, `gpu_index`) across async snapshots or device hotplug.
  - Hit-test validation omitting a layout/generation epoch (`startup_generation`, `presented_layout`), allowing clicks to land on a different entity after a re-sort.
  - Hotplug handlers guarding updates with `if !live_devices.is_empty()` — permanently leaving ghost devices/signals when the last interface disappears (e.g., Airplane Mode).
- **Canonical Fix**:
  - Anchor every stateful reference to a stable composite identity (e.g., `(pid, create_time_100ns)`, hardware `LUID`, device serial/interface index, immutable primary key) and re-resolve indices on each snapshot.
  - Extract a single pure `*_layout()` function shared identically by paint, hit-test, and hover, stamped with a monotonic layout generation.
  - Represent "enumerated and found zero devices" (`Some(vec![])`) distinctly from "enumeration failed/skipped" (`None`) so hotplug removal clears stale entries cleanly.

### Lens 4 — Transaction Atomicity & Honest Failure Semantics
- **Hunt for**:
  - Interactive user actions (Save Settings, Toggle Integration, Service/Process control) silencing persistence or OS errors via `let _ = ...` / `.ok()`.
  - In-place file writes (`CREATE_ALWAYS` / `truncate` + `write`) that destroy existing valid configs or outputs on disk-full or crash.
  - Multi-step mutations (`step_a()` then `step_b()`) or silent OS downgrades (e.g., `Realtime` -> `High` priority) where failure leaves `step_a()` mutated without rollback.
  - Batch operations (`for target in targets { op(target)?; }`) that abort on the first failure without attempting remaining targets or reporting partial progress.
  - Dishonest APIs fabricating `0` or `"OK"` when measurement/privilege fails instead of returning `Option<T>` / `Result<T, E>`.
  - Stringly-typed error boundaries (`Result<T, String>`) that erase structured failure kinds, forcing fragile substring matching and leaking raw English strings into localized UIs.
- **Canonical Fix**:
  - Write to a unique sibling temp file (with no-follow/reparse guards), flush, and atomically replace; clean up the temp file via RAII on any error.
  - Snapshot prior state before multi-step mutations and roll back `step_a()` if `step_b()` fails; distinguish all-or-nothing operations from best-effort batches (`(succeeded_count, first_error)`).
  - Model domain failures with a typed error `enum` (`Display` + `Error` + boundary localizer) and surface failures honestly to callers and UI users (`Option`/`Result` -> explicit `N/A` / `—` / localized error toast).

### Lens 5 — Coordinate Frames, Units & Clock Continuity
- **Hunt for**:
  - Using current-monitor DPI to unscale coordinates belonging to another monitor (e.g., `rcNormalPosition` when maximized/minimized on a mixed-DPI display) or scaling persisted DIPs twice.
  - Estimating rendered text width via byte/char count (`s.len() * 5.6`) instead of font metrics — breaking on long unbreakable tokens (filenames, URLs, emails, process paths), high-DPI zoom, and, in localized apps, `~1.8×` German/Russian or CJK strings.
  - Unclamped clip, cell, or grid rectangles that invert (`right < left` or `bottom < top`) or produce NaN/infinite values at minimum viewports or high core counts.
  - Subtracting monotonic clocks or hardware performance counters without guarding against sleep/resume discontinuities (`WM_POWERBROADCAST`), pause gaps, clock skew, or unsigned wrap.
- **Canonical Fix**:
  - Name units explicitly in types or identifiers (`_px`, `_dip`, `_100ns`, `_bytes`) and resolve monitor-specific DPI for restored window bounds.
  - Measure text with the real shaping engine (DirectWrite / Canvas / HarfBuzz) and clamp all clip/cell rectangles to finite, non-inverted bounds (`right >= left`, `bottom >= top`).
  - Propagate explicit discontinuity epochs (`note_discontinuity()`) after sleep/resume/pause and use `checked_sub` on raw counters to re-prime baselines instead of emitting fake spikes.

### Lens 6 — Trust Boundaries, Schema Contracts & TigerStyle Bounds
- **Hunt for**:
  - **Input, Path & Provenance Safety (Trail of Bits / Strict Provenance)**: Mixed-slash paths (`\/`, `/\`), NT device prefixes (`\??\`, `\\?\`), UNC shares, path traversal (`..`), symlink/reparse-point TOCTOU, unvalidated env-var expansion amplification, unverified FFI/ABI struct flags (`Aperture`, `NameLen` truncation), overlapping typed slices aliasing padded FFI struct headers (Strict Provenance / Tree Borrows UB), and undocumented `unsafe` blocks lacking explicit `// SAFETY:` invariant proofs.
  - **Schema Contracts**: Persisted configs or external packs introducing duplicate keys, missing mandatory invariants, or negative/out-of-range ordinals.
  - **Unbounded Loops, Buffers & Caches (TigerStyle)**: Any `for i in 0..`, `while !ptr.is_null()`, retry loop, pagination cursor, `u32::MAX` buffer growth, infallible `Vec::with_capacity` on untrusted lengths, or secondary cache (`prev_ws`, `ETW_BYTES_BY_PID`, `app_history_map`, `icon_cache`) that never prunes dead keys or never reclaims post-spike capacity.
- **Canonical Fix**:
  - Canonicalize all external/persisted data at the boundary (`normalize_*()`), open files with no-follow flags (`FILE_FLAG_OPEN_REPARSE_POINT` / `O_NOFOLLOW`), validate attributes on the open handle, and enforce least-privilege API rights.
  - Isolate FFI buffer slices to strictly disjoint byte ranges (`[0..headers_end)` vs. `[headers_end..bytes)`), lock pure-safe modules with `#![forbid(unsafe_code)]`, and ratchet `#![deny(clippy::undocumented_unsafe_blocks)]` with concrete `// SAFETY:` invariant comments on memory/FFI boundary modules.
  - Enforce explicit compile-time upper-bound constants (`MAX_*`) on every loop, retry, pagination, buffer, and cache; use fallible allocations (`try_reserve_exact`), paired read/write assertions, periodic dead-key pruning (including while minimized/paused), and post-spike `shrink_to(...)`.

---

## Reusable Subagent Prompt Template (Read-Only Single Lens)

```text
You are a read-only Single-Lens Architecture Auditor locked strictly to:
LENS: <Lens Name & Primary Invariant>
SCOPE: <Target directories / files>

Rules:
1. Inspect ONLY defects violating this lens's invariant.
2. Never act as a syntax/style linter — deterministic linters handle formatting, naming, unused imports, and trivial lints. Focus 100% on reachable runtime or architectural invariant violations.
3. For every candidate defect, perform a FALSIFICATION CHECK: trace callers and upstream guards to confirm the bug is actually reachable. Drop any candidate that is already prevented.
4. Return a concise structured list where each item has:
   - ID & Severity (P1 / P2 / P3)
   - Exact File:Line range
   - Broken Invariant & Concrete Trigger Sequence
   - Minimal, idiomatic fix design (naming shared types/helpers)
5. Do NOT edit any files.
```
