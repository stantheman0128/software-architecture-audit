---
name: software-architecture-audit
description: >-
  Language-agnostic software architecture audit and conflict-free 2-Stage Hybrid
  multi-agent refactoring skill (6 Orthogonal Lenses + 4 Principal Verification
  Pillars + 0-token Deterministic Toolbelt). Use when auditing 8,000+ LOC or
  dense stateful/async codebases, hunting implicit state machines, async races,
  dual sources of truth, partial mutations, coordinate/clock drift, or unbounded
  caches, or orchestrating parallel worktree refactors. Do not use for <2,000 LOC
  throwaway prototypes, cosmetic style formatting, or external cloud pen-testing.
license: MIT
compatibility: Works across Claude Code, Codex, Cursor, Gemini CLI, and Antigravity. Optional Python 3.11+ for scripts/triage_repo.py.
metadata:
  author: stantheman0128
  version: "1.1.1"
allowed-tools: Read Grep Glob Bash(git:*) Bash(python:*)
---

# Software Architecture Audit & 2-Stage Hybrid Execution

A sharp, language-agnostic **architecture surgery & multi-agent refactoring protocol** designed specifically for LLM-assisted engineering. It collapses overlapping audit checklists with **zero duplication** into **6 Orthogonal Code-Audit Lenses (`6 + 1` with 1 Conflict Synthesizer)** plus **4 Non-Overlapping System & Verification Pillars**, executed via a **2-Stage Hybrid Topology**.

## Positioning: Target Battlefield & Scope Gate

- **Use When**:
  - Codebases of `8,000+` LOC (or dense stateful, async, long-running daemon, or transactional systems) hitting a post-MVP `1 -> 10` velocity wall where fixing A breaks B.
  - AI-accelerated / vibe-coded repos that accumulated scattered `bool` state machines, `3,000+`-line god-files, silent error drops, or multi-agent merge collisions.
  - Pre-release hardening (ORR), cross-language rewrites, or legacy system takeovers.
- **Do NOT Use When**:
  - `< 2,000` LOC throwaway prototypes still hunting PMF (don't drive an armored tank to buy groceries).
  - Static landing pages, simple stateless CRUD, or one-off data scripts.
  - Routine syntax, formatting, or naming cleanup — run a deterministic linter directly instead.
- **Product-Boundary Trade-Offs (Intentional Non-Goals of This Skill)**:
  - Trades off **speed on `< 2,000`-LOC prototypes** for deep invariant certainty on `8,000+`-LOC systems.
  - Trades off **full external pen-testing / cloud infra / OWASP supply-chain audits** (pair with dedicated security/CSO audits) to specialize in internal codebase invariants, state/concurrency safety, and conflict-free multi-agent execution.
  - Trades off **subjective UI visual taste / brand styling** to focus strictly on measurable geometry, DPI, and overflow invariants.
  - Trades off **cosmetic formatting & AST lints** (delegated 100% to the 6-family Deterministic Toolbelt).

## Non-Negotiable Audit Rules

1. **Invariant Grouping Over Smell Fragmentation (`6 Lenses + 4 Pillars`, Zero Overlap)**: Never spawn separate agents for tightly coupled smells (`8 + 1` or `14 + 1`). Collapse all 8+ `"Implicit X"` smells plus code-level TigerStyle bounds, Trail of Bits trust boundaries, and Ousterhout honest error semantics into **6 orthogonal code-audit lenses** (`6 + 1` with 1 Synthesizer), reserving the **4 Principal Pillars** for macro architecture, degradation, testing, and CI gates.
2. **Deterministic Linter First & Last — Never LLM-as-Linter**: Never waste an LLM lens on formatting, unused imports, or AST rules a deterministic linter checks in 2 seconds at 0 tokens. Run the repo's strictest deterministic linter *before* auditing to clear baseline noise (Phase 1), and lock repeatable architectural bans into compiler/linter `[lints]` and CI scripts at closure (Phase 5).
3. **Evidence-Only Findings**: Every reported defect MUST include exact `file:line` references, a concrete failure trigger sequence, and the broken invariant. Drop speculative or stylistic complaints.
4. **Read-Only Audit, Synthesized Plan, File-Disjoint Execution**: Never let parallel audit agents edit code directly. Deduplicate and resolve cross-lens collisions in a single synthesis pass before editing.
5. **Pin Legacy Behavior Before Refactoring & Keep Modules Deep (`<= 1,500` Lines)**: On low-coverage legacy seams, commit standalone behavior-pinning tests *before* mutating structure. Decompose mixed-responsibility god-files along Ousterhout deep-module boundaries (`<= 1,500` lines/file).

---

## Five-Phase End-to-End Procedure

### Phase 1 — Baseline Deterministic Toolbelt & Architecture Triage (Pillars 1 & 2)
Inspect the repository read-only against [principal-general-dimensions.md](./references/principal-general-dimensions.md) (Deterministic Toolbelt + Pillars 1–2):
1. **0-Token Automated Triage & Scope/Token-Cost Gate First**: Run `python -B scripts/triage_repo.py <repo_root>` for instant baseline measurements (`total_loc`, production file line ceilings `<= 1,500`, `unsafe` vs. `// SAFETY:` & `#![forbid(unsafe_code)]`, `Result<_, String>` / `let _ =`, `MAX_*` ceilings, CI presence, Zero-PII, and **`scope_verdict`**):
   - **`OVERKILL_WARNING`** (`< 2,000` LOC, zero oversized god-files, low `unsafe`/FFI density): **Do NOT silently spawn 6 subagents, and do NOT hard-block a user who explicitly insists.** Pause before Phase 2, show the measured LOC and file count, warn candidly that launching the full `6 + 1` multi-agent audit + worktree pipeline on a small codebase will burn heavy tokens for marginal gain (an armored tanker truck for a corner-store errand), and recommend running a deterministic linter plus a compact single-pass spot check instead. **If the user explicitly confirms or insists on running the full audit anyway, honor their choice and proceed.**
   - **`LITE_SINGLE_PASS`** (`2,000–7,999` LOC without `> 1,500`-line god-files): Default to a focused single-agent pass across the 2–3 highest-risk lenses without multi-worktree ceremony unless the user explicitly asks for full `6 + 1`.
   - **`FULL_6_PLUS_1`** (`>= 8,000` LOC, any production file `> 1,500` lines, or high FFI/`unsafe`/stateful concurrency density): Proceed directly into Phase 2 (`6 + 1` parallel single-lens audit).
2. **Deterministic Toolbelt Pass**: Run applicable 0-token tools from the **6-Family Deterministic Toolbelt** (compiler/AST linter with warnings denied, dead-code/unused-dep/cycle detector, sanitizer if available) and inspect `[lints]` strictness so LLM lenses focus exclusively on runtime & architectural invariants.
3. **Architecture & Risk Inventory**: Map high-contention shared files vs. file-disjoint domain modules, plus cold-start paths, resource-starvation degradation tiers, test coverage on critical seams, and automated CI gates.

### Phase 2 — `6 + 1` Parallel Read-Only Single-Lens Audit
Launch up to **6 read-only research subagents in parallel**, each locked strictly to ONE canonical orthogonal lens from [orthogonal-lenses-and-implicit-smells.md](./references/orthogonal-lenses-and-implicit-smells.md):

1. **Lens 1 — Explicit State Machines & RAII Lifecycles** (*Implicit State Machine* + *Implicit Resource Lifecycle* + *OS/UI Interruption Exits*)
2. **Lens 2 — Temporal Ordering, Async Epochs & Reentrancy** (*Implicit Preconditions/Temporal Coupling* + *Implicit Async Ordering* + *Implicit Reentrancy*)
3. **Lens 3 — Stable Identity & Single Source of Truth** (*Implicit Identity* + *Implicit Dual Source of Truth* + *Hotplug Topology Drift*)
4. **Lens 4 — Transaction Atomicity & Honest Failure Semantics** (*Implicit Silent Failure* + *Implicit Non-Transactional Partial Mutation* + *Ousterhout Honest Return Types*)
5. **Lens 5 — Coordinate Frames, Units & Clock Continuity** (*Implicit Units/Coordinate Frames* + *Sleep/Wake Clock & Counter Discontinuities*)
6. **Lens 6 — Trust Boundaries, Schema Contracts & TigerStyle Bounds** (*Implicit Input Trust & Schema/ABI Contracts* + *Implicit Unbounded Growth / TigerStyle `MAX_*` Bounds* + *Trail of Bits Path/TOCTOU Guards*)

- **Host-Agnostic Execution Mapping**:
  - *Claude Code*: Launch parallel read-only `Task` / `Explore` subagents (one per lens).
  - *Codex / Cursor / Antigravity*: Launch parallel read-only research subagents (one per lens).
  - *Single-Agent Fallback*: When subagents are unavailable, execute the 6 lenses sequentially as separate read-only audit passes before synthesizing in Phase 3.
  - For Stage 1 code changes, always isolate parallel coding workers in standard `git worktree add` checkouts (never rely on harness-specific slash commands).

Require every lens agent to run a falsification pass on its own candidates before returning structured findings.

### Phase 3 — Conflict Synthesis & Visual Hotspot Map (Agent #7)
Feed all 6 lens reports into a single **Conflict & Architecture Synthesizer** following [hybrid-synthesis-and-execution.md](./references/hybrid-synthesis-and-execution.md):
1. **Deduplicate & Cross-Check**: Collapse overlapping findings into canonical IDs (`C-01..C-N`) verified directly against source files.
2. **Build the Collision Matrix & Visual Hotspot Map**: Resolve multi-lens collisions into ONE unified design per shared struct/handler and emit a visual contention map (Mermaid flowchart by default; optional standalone interactive HTML dashboard for team/stakeholder alignment).
3. **Prioritize, Separate Trade-Offs & Partition**: Separate **Actionable Structural Debt** (`P1` / `P2` / `P3`) from **Intentional Product-Boundary Trade-Offs (Do Not Break)**, then partition file-disjoint backend packages (**Stage 1**) from high-contention core files (**Stage 2**).

### Phase 4 — 2-Stage Hybrid Execution (With Behavior-Pinning Gate)
Execute the synthesized plan on a dedicated feature branch (never directly on `main`):
1. **Behavior-Pinning Pre-Refactor Gate**: For any target state machine, transaction, or oversized module lacking behavioral test coverage, write and commit standalone `test(pin): ...` regression tests *first* and verify green before changing production structure.
2. **Stage 1 (Parallel Isolated Worktrees)**: Spawn 1 worker per file-disjoint work package in isolated `git worktree` checkouts. Merge cleanly into the integration branch, remove temporary worktrees/branches, and pass the **Stage 1 Compile, Lint & Test Gate**.
3. **Stage 2 (Sequential High-Contention Core)**: Execute tightly coupled state-machine, event-loop, and geometry/layout packages sequentially (Stage 2A behavioral invariants -> Stage 2B coordinate/layout polish).
4. **Macro Structural & Readiness Closure (Pillars 1 & 2)**: Close remaining Ousterhout deep-module splits (`<= 1,500` lines/file), degradation tiers, and CI gates (typically as a stacked follow-up PR).

### Phase 5 — Multi-Axis Hard Verification & Linter/CI Ratchet (Pillars 3 & 4)
Run and record every applicable gate from [principal-general-dimensions.md](./references/principal-general-dimensions.md) (Pillars 3–4) before merging:
1. **Negative-Space & Adversarial Sequence Tests (Pillar 3)**: Prove hard `MAX_*` caps, out-of-order async replies, reentrancy, and interruption recovery.
2. **Extreme Payload Proof + Conditional UI/i18n Proof (Pillar 4)**: Test `0`/empty, `MAX_*`, and long unbreakable inputs on all projects; **if UI app**, visually inspect rendered screenshots at minimum viewport, dense data, long tokens, and zoom/DPI; **if localized (`i18n`)**, add `~1.8×` locale expansion (`de-DE`/`ru-RU`) and CJK/IME preedit checks.
3. **Hardened Build Hygiene & Deterministic Toolbelt / CI Ratchet (Pillar 4)**: Promote enforceable architectural bans into compiler/linter `[lints]` (`#![forbid(unsafe_code)]`, `#![deny(clippy::undocumented_unsafe_blocks)]`, custom lint rules), run `python -B scripts/triage_repo.py <repo_root> --strict` plus supply-chain/secret/binary hardening checks, and lock all gates + `<= 1,500`-line module ceilings into automated CI (`.github/workflows/ci.yml`).

---

## Reference Index

- [orthogonal-lenses-and-implicit-smells.md](./references/orthogonal-lenses-and-implicit-smells.md): Explicit merge map collapsing all 8+ `"Implicit X"` smells + code-level bounds/trust/error checks into **6 Orthogonal Lenses**, detailed playbooks, and the reusable read-only subagent prompt template.
- [principal-general-dimensions.md](./references/principal-general-dimensions.md): Crosswalk showing where all 6 classic Principal & Open-Source canons live with zero duplication, plus deep checklists for the **4 Non-Overlapping Macro & Verification Pillars** (including Conditional UI / i18n add-ons and Linter/CI Ratchet).
- [hybrid-synthesis-and-execution.md](./references/hybrid-synthesis-and-execution.md): Conflict Synthesizer collision matrix & visual hotspot map template, Behavior-Pinning Pre-Refactor Gate, Stage 1 worktree vs. Stage 2 sequential rules, and stacked-PR / CI verification templates.
- [triage_repo.py](./scripts/triage_repo.py): Deterministic 0-token read-only Python CLI for Phase 1 & Phase 5 line-ceiling, safety-boundary, error-signature, and Zero-PII baseline triage.
- [evals.json](./evals/evals.json): `skill-creator` trigger precision (`should_trigger` / `should_not_trigger`) and behavioral assertion suite.
