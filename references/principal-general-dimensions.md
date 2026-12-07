# Four Non-Overlapping Principal System & Verification Pillars

Senior/principal engineers and elite open-source engineering disciplines evaluate codebases across **6 well-known canons**. To prevent duplicating checklists across files, every **per-codepath bug check** from those 6 canons is absorbed directly into **Lenses 1–6** ([orthogonal-lenses-and-implicit-smells.md](./orthogonal-lenses-and-implicit-smells.md)). This file covers ONLY the **4 non-overlapping macro, operational, testing, and CI pillars** applied during **Phase 1 (Triage)**, **Phase 4 (Closure)**, and **Phase 5 (Verification Gate)**.

---

## Crosswalk: Where All 6 Classic Principal & Open-Source Sources Live (Zero Duplication)

| Classic Engineering Canon | Code-Level Checks (Absorbed Into Lenses 1–6) | Macro / Verification Checks (Owned Here) |
| :--- | :--- | :--- |
| **1. TigerStyle / NASA JPL Power of 10** | `MAX_*` loop/retry/buffer/cache ceilings, fallible `try_reserve`, post-spike `shrink_to`, paired boundary assertions -> **Lens 6** | **Pillar 3**: Negative-space unit tests proving faulty/adversarial inputs hit caps and never hang or OOM |
| **2. Ousterhout / Google Engineering Practices** | Honest error/telemetry return types (`Option`/`Result`, no fabricated `0`/`"OK"`) -> **Lens 4** | **Pillar 1**: Deep-module boundaries, eliminating shallow wrappers & boolean traps, enforcing `<= 1,500`-line file ceiling |
| **3. Trail of Bits / CSO Security** | Input canonicalization, symlink/reparse TOCTOU, least-privilege API rights, evidence-only reachability -> **Lens 6** | **Pillar 4**: Platform binary/runtime hardening (Windows PE32+ `0xC160`+`CETCOMPAT`, Linux ELF `PIE`+`Full RELRO`+`NX`, macOS Mach-O Hardened Runtime, Web `CSP`+`SRI`), dependency allowlist, zero-PII diff gate |
| **4. AWS / Stripe Operational Readiness (ORR)** | Focus/cancel exits (**Lens 1**), hotplug ghost cleanup (**Lens 3**), sleep/wake counter discontinuities (**Lens 5**) | **Pillar 2**: Cold-start latency budgets & explicit resource-starvation degradation tiers<br>**Pillar 4**: Automated CI workflow gatekeepers |
| **5. `obra/superpowers` Systematic Verification** | *(Testing discipline, not a code-reading lens)* | **Pillar 3**: Interleaved out-of-order, reentrant & cancellation adversarial event-sequence tests |
| **6. `gstack` QA & Design Review** | *(Visual verification discipline, not a code-reading lens)* | **Pillar 4 (Conditional Add-Ons)**: Rendered UI visual proof at min-viewport/long-token/mixed-DPI (for UI apps) + `~1.8×` locale/IME proof (only when app has i18n) |

---

## Cross-Language Deterministic Toolbelt (0-Token Front & Back Gates)

Never burn LLM tokens doing work a deterministic tool proves in seconds. Run applicable families before Phase 2 (clearing noise) and ratchet enforceable bans into CI in Phase 5:

| Tool Family | Rust | TypeScript / JS | Python | Go | C / C++ | Role in Audit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Compiler & AST Linters** | `cargo clippy --all-targets -- -D warnings` + `[lints]` | `tsc --noEmit`, `eslint --max-warnings=0` / `biome` | `ruff check`, `mypy` / `pyright` | `golangci-lint`, `go vet` | `clang-tidy`, `-Werror` | Front-door noise wipe & back-door lint ratchet |
| **2. Dead-Code, Unused-Dep & Cycle Checkers** | `cargo-machete` / `cargo-udeps` | `knip`, `madge` / `dependency-cruiser` | `deptry`, `import-linter` | `depguard`, `staticcheck` | `include-what-you-use` | Surfaces shallow dead wrappers & circular module tangles before splitting |
| **3. Memory, UB & Concurrency Sanitizers** | `cargo +nightly miri`, `loom` | — | — | `go test -race` | `ASan`, `TSan`, `UBSan` | Mechanically proves `unsafe` provenance & lock-free interleavings |
| **4. Property-Based & Fuzz Engines** | `proptest`, `cargo-fuzz` | `fast-check` | `Hypothesis` | `go test -fuzz` | `libFuzzer` | Hammers Lens 5/6 parser bounds & Lens 1 random state-machine sequences |
| **5. Supply-Chain, Secret & Zero-PII Gates** | `cargo-deny`, `cargo-audit` | `npm audit`, `osv-scanner` | `pip-audit`, `osv-scanner` | `govulncheck` | `osv-scanner` | Enforces dependency allowlists + `gitleaks` / Zero-PII regex scan |
| **6. Binary, Bundle & Structural Ceilings** | PE/ELF verifier (`0xC160`+`CETCOMPAT`), `cargo-bloat` | `size-limit`, bundle analyzer | import-time profiler | binary symbol size check | `checksec` / PE check | Enforces hardening flags, size budgets & `<= 1,500`-line file ceilings |

---

## Pillar 1 — Deep Modules, Sub-Struct Split-Borrows & `<= 1,500`-Line Production Ceiling (Phase 1 & Phase 4)
*Distilled from John Ousterhout's "A Philosophy of Software Design" and Google Engineering Practices.*

- **Deep Modules Over Shallow Wrappers**: A great module hides substantial implementation complexity behind a narrow, hard-to-misuse interface. Flag shallow pass-through wrappers that merely echo signatures without owning an invariant, AND flag god-files that bundle unrelated subsystems together.
- **Production File Ceiling (`<= 1,500` Lines)**: Keep every production logic file `<= 1,500` lines (excluding pure static data tables and standalone test files). Oversized `3k–9k`-line files destroy cognitive locality and serialize parallel work across humans and agent teams.
- **Sub-Struct Split-Borrows Over Flat God-Structs**: Splitting method files alone is incomplete if a root state struct (`AppUi`, `Store`, `Engine`) still flattens `100+` unrelated fields into one layer. Group cohesive subsystem state into owned domain sub-structs (e.g., `PerfIdentityAnchors`, `SnapshotSyncTracker`, `AsyncEpochTracker`) to tighten ownership and unlock compiler split-borrows.
- **Eliminate Boolean-Parameter Traps**: Replace opaque flag combinations (`save(prefs, true, false)`) with typed enums or distinct named entrypoints so call sites remain self-documenting.
- **Zero-Breakage Decomposition Pattern**: When splitting a bloated module, preserve the parent module path and extract cohesive child submodules (`src/<mod>/<submod>.rs`) with narrow parent-scoped visibility (`pub(in crate::<mod>)`), keeping external callers and test anchors intact.

## Pillar 2 — Cold-Start Budgets & Explicit Degradation Tiers (Phase 1 & Phase 4)
*Distilled from AWS Well-Architected & Stripe Operational Readiness Reviews (ORR).*

- **Cold-Start & Critical-Path Budget**: Keep startup latency predictable by deferring slow or blocking discovery (hardware enumeration, external packs, network/COM probes) off the first-paint or first-request path.
- **Explicit Survival & Degradation Tiers**: Define and test concrete fallback tiers for resource starvation or degraded hosts — e.g., low commit / low memory mode (skipping non-essential allocations), missing GPU / headless software rendering fallback, software/GDI lifeboat UI, denied privileges, or offline network — so the app degrades cleanly instead of crashing or hanging.
- **Bounded Background Work**: Ensure background pollers throttle or pause appropriately when minimized, hidden, or idle, without starving cleanup sweeps (see Lens 6).

## Pillar 3 — Negative-Space & Adversarial Event-Sequence Testing (Phase 5)
*Distilled from TigerStyle negative-space testing and `obra/superpowers` systematic verification.*

- **Negative-Space Tests (Prove What Must NEVER Happen)**:
  - A faulty OS/driver returning `Ok` forever terminates cleanly at `MAX_ADAPTERS` / `MAX_PAGES`.
  - A window-bomb or process-spike fixture stays capped at `MAX_WINDOWS_PER_PROCESS` / `MAX_PROCESS_INFO_BYTES` and reclaims buffer capacity afterward.
  - Oversized or malformed external inputs fail fast without panic or partial corruption.
- **Adversarial Interleaved Event Sequences (Not Just Isolated Happy Paths)**:
  - Click A -> async starts -> click B -> async A returns late -> verify B's UI/state is untouched.
  - Open modal -> open nested dropdown -> press `Esc` -> verify only the top layer dismisses.
  - Start drag/resize -> focus lost / right-click / shortcut key -> verify gesture cancels with zero stuck capture.
  - Start action on row `#3` -> underlying list re-sorts or entity exits -> verify action aborts safely instead of mutating the new row `#3`.
- **Deterministic Isolated Contracts**: Prefer isolated child processes, ephemeral registry/temp dirs, and injected clocks/channels over brittle wall-clock sleeps (`sleep(900ms)`).

## Pillar 4 — Boundary Payload Proof, Hardened Build Hygiene & Linter/CI Ratchet (Phase 5)
*Distilled from `gstack` QA/Design Review, Trail of Bits release hygiene, and Stripe ORR — layered so backend/CLI, single-language UI, and localized apps each run only what applies to them.*

### Universal Core (100% of Projects — Backend, CLI, Libraries & UI)
- **Extreme Payload Boundaries**: Verify `0`-item empty states, `MAX_*` cardinality caps, long unbreakable tokens/paths (`260+` chars, Unicode, spaces), and malformed boundary inputs without panics, silent truncation, or hangs.
- **Hardened Build, Dependency & Privacy Hygiene**:
  - Verify target-platform binary or runtime security mitigations:
    - **Windows PE32+**: ASLR/DEP/CFG `DllCharacteristics == 0xC160` + Shadow Stack `CETCOMPAT` (`0x0001`).
    - **Linux ELF**: `PIE` + `Full RELRO` + non-executable stack (`NX`) + stack canary (`checksec`).
    - **macOS Mach-O**: Hardened Runtime (`codesign --verify`) + Library Validation.
    - **Web Frontends**: Strict Content Security Policy (`CSP`), Subresource Integrity (`SRI`), and secure cookie attributes.
  - Enforce the repository's dependency allowlist (e.g., zero unintended third-party crates/packages).
  - Run an automated Zero-PII scan across the repository and diff to guarantee `0` local user paths, tokens, or secrets leak.
- **Deterministic Linter & CI Ratchet (Never LLM-as-Linter)**:
  - Never waste LLM audit passes checking syntax/style rules a deterministic linter owns. Instead, **ratchet** newly established architectural invariants into compiler/linter config (`[lints]`, `eslint`, `ruff`, custom lint rules) so regressions fail deterministically in seconds.
  - Lock strict lints (`-D warnings`), full tests, release hardening checks, dependency allowlist, zero-PII scan, module line-ceiling checks (`<= 1,500` lines), and smoke tests into automated CI (e.g., `.github/workflows/ci.yml` + verifier script) on every push and PR.

### Conditional Add-On A — Rendered Visual Boundary Proof *(Apply ONLY If Project Has a UI)*
- **Stress Extreme Geometry & Tokens**: Render headless screenshots at minimum viewport dimensions (e.g., `640×420` desktop, `360px` mobile), extreme data density (e.g., `256` CPU cores, `10,000` rows), long unbreakable user strings (`120+`-char filenames, process names, URLs), and high-DPI / browser zoom scaling (`96` / `120` / `144` / `192` DPI or `200%` zoom).
- **Mandatory Visual Inspection**: Passing unit tests cannot see overlapping labels, clipped buttons, or blank frames — even in English-only apps. Inspect every generated screenshot directly before sign-off.

### Conditional Add-On B — Multi-Locale & IME Stress Proof *(Apply ONLY If App Supports i18n / Localization)*
- **Worst-Case String Expansion**: Test notoriously long UI locales (German `de-DE`, Russian `ru-RU`, French `fr-FR` at `~1.8×` English width) alongside minimum viewport dimensions to catch truncated labels or button collisions.
- **Side-Channel Localization Leak Audit**: Audit secondary feedback surfaces (status-bar toasts, async error banners, modal results, tray/CLI notifications) — main screens are often translated while side-channel toasts still emit hardcoded English or raw `String` errors bypassing the localization catalog.
- **CJK, IME Preedit & RTL**: Verify CJK font fallback + IME composition positioning/cancellation (`zh-TW`, `ja-JP`) and RTL layout mirroring where supported.
