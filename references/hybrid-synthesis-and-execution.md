# Conflict Synthesis & 2-Stage Hybrid Execution Playbook

Parallel agents accelerate read-only discovery and file-disjoint implementation, but **blind parallelism on high-contention files causes merge conflicts and conflicting state invariants**. The **2-Stage Hybrid Topology** gets maximum speed without architecture drift.

---

## Step 1 — Conflict & Architecture Synthesis (Agent #7)

After all `6` Single-Lens read-only agents return their evidence-backed findings, run a single Synthesizer pass to produce:

### 1. Canonical Issue Table & Trade-Off Separation
Assign one canonical ID (`C-01..C-N`) per verified defect, deduplicating any finding reported by multiple lenses, AND explicitly separate **Actionable Structural Debt** from **Intentional Product-Boundary Trade-Offs (Do Not Break)**:

```markdown
| ID | Priority | Source Lens(es) | File(s) | Broken Invariant | Unified Fix |
| :--- | :---: | :--- | :--- | :--- | :--- |
| C-01 | P1 | Lens 1, Lens 2 | `src/ui.rs` | Scattered gesture flags + focus loss | Replace with `PointerGesture` enum + `cancel_pointer_gesture()` |
```

- **Intentional Product-Boundary Trade-Offs (Document & Leave Alone)**: Whenever a finding reflects a deliberate product constraint (e.g., custom GPU canvas trading off native widget accessibility trees for `< 0.3 ms` rendering, or fat-LTO speed trading off binary size), record it in a separate **Intentional Trade-Offs** table instead of scheduling a destructive "fix."

### 2. Cross-Lens Collision Matrix
Explicitly list every file or shared type touched by `>= 2` items and declare the winning unified design BEFORE anyone edits code:

```markdown
| Shared File / Type | Colliding IDs | Conflict Risk | Unified Resolution |
| :--- | :--- | :--- | :--- |
| `src/ui.rs` (`AppUi`) | C-01, C-02, C-04 | Overlapping edits to click/key/modal transitions | Execute sequentially in Stage 2A after Stage 1 merges |
| `src/actions.rs` | C-07, C-17, C-20 | Same module, disjoint functions | Bundle into single Stage 1 work package `WP-A` |
```

### 3. Visual Collision & Hotspot Map
Render the Collision Matrix visually so human Tech Leads and execution workers immediately see *why* Stage 1 packages run in parallel while Stage 2 bottlenecks must serialize:

```mermaid
flowchart LR
    L1[Lens 1: State] --> UI["HOTSPOT: src/ui.rs (Stage 2A/2B)"]
    L2[Lens 2: Async] --> UI
    L5[Lens 5: Units/DPI] --> UI
    L4[Lens 4: Atomic] --> WPA["Disjoint: WP-A src/actions.rs (Stage 1)"]
    L3[Lens 3: Identity] --> WPB["Disjoint: WP-B src/telemetry.rs (Stage 1)"]
    L6[Lens 6: Schema/Bounds] --> WPC["Disjoint: WP-C src/config.rs (Stage 1)"]
```

- **Default**: Embed the compact Mermaid contention map directly in the synthesis plan artifact.
- **Optional Stakeholder Mode**: When pitching major tech-debt refactors to a broader team or leadership, generate a self-contained single-file HTML architecture dashboard (cards with before/after diagrams, severity badges, and file contention heatmaps) so non-author reviewers can approve scope quickly.

### 4. Work-Package Partitioning Rule
- **Stage 1 (Parallel Worktrees)**: Every work package (`WP-A`, `WP-B`, `WP-C`, ...) MUST have **100% disjoint owned files** (zero shared source or test files across sibling Stage 1 packages).
- **Stage 2 (Sequential Integration)**: Any file touched by multiple cross-cutting concerns (typically root UI state, event loop, router, or shared layout engine) is held back for sequential execution on the main integration branch **after** Stage 1 passes its merge gate.
  - Split large Stage 2 work into **Stage 2A** (state machines, async epochs, event loop) and **Stage 2B** (coordinate frames, DPI, layout bounds, i18n) with a compile/test commit gate between them.

---

## Step 2 — Behavior-Pinning Pre-Refactor Gate & Stage 1 Parallel Worktree Execution

### Behavior-Pinning Pre-Refactor Gate (Mandatory on Low-Coverage / Legacy Seams)
Before refactoring any implicit state machine, transaction boundary, or oversized module:
1. Check whether the target seam already has behavioral tests locking its observable contracts.
2. **If coverage is missing or thin**: Do NOT refactor production code yet. First write and commit a standalone pinning test suite (`test(pin): lock observable behavior for <module/seam>`) and confirm it passes against the untouched code.
3. Only after pinning tests are green (and committed separately) proceed to structural refactoring — guaranteeing zero silent contract regressions even in undocumented legacy repositories.

### Stage 1 Parallel Worktree Execution & Clean Merge

1. Create an integration branch from `main` (e.g., `refactor/single-lens-audit`).
2. Exclude `.worktrees/` locally via `.git/info/exclude` (never pollute tracked `.gitignore` with temporary worktree paths).
3. Create one `git worktree` per Stage 1 package:
   ```text
   git worktree add .worktrees/wp-a -b audit/wp-a refactor/single-lens-audit
   git worktree add .worktrees/wp-b -b audit/wp-b refactor/single-lens-audit
   git worktree add .worktrees/wp-c -b audit/wp-c refactor/single-lens-audit
   ```
4. Launch one worker per worktree with an explicit **Owned Files** allowlist and mandatory verification command (`lint + targeted tests + commit` inside its worktree).
5. Merge all Stage 1 branches sequentially into the integration branch (guaranteed zero-conflict because file ownership was disjoint):
   - Remove all temporary worktrees (`git worktree remove`) and temporary `audit/wp-*` branches (`git branch -d`).
   - Run the **Stage 1 Merge Gate** (full strict lint + full test suite) before starting Stage 2.

---

## Step 3 — Stage 2 Sequential Integration & Deep-Module Follow-Up

1. Verify the **Behavior-Pinning Pre-Refactor Gate** is satisfied for high-contention Stage 2 seams (`ui.rs`, `main.rs`, router/event loop); add a standalone `test(pin): ...` commit first if existing coverage is sparse.
2. Execute **Stage 2A** on the integration branch -> run strict lint + full test suite -> commit.
3. Execute **Stage 2B** on the integration branch -> run strict lint + full test suite -> commit.
4. If triage flagged oversized production files (`> 1,500` lines) or missing CI gates:
   - Either keep them in a **stacked follow-up PR** (`base: <audit-branch>`, `head: refactor/general-engineering-hardening`) so code reviewers see clean, reviewable diffs (behavioral fixes in PR #1, structural module splits + CI in PR #2).
   - When decomposing oversized Rust modules, keep the parent `.rs` file at its existing path and extract cohesive child submodules (`src/<mod>/<submod>.rs`) using `pub(in crate::<mod>)` visibility so zero `#[path = "..."]` test anchors or external callers break.

---

## Step 4 — Final Release, Security & CI Verification Checklist

- [ ] Strict linter passes with **0 warnings** (`-D warnings`).
- [ ] Full unit, contract, and adversarial sequence test suite passes **100%** with new regression tests for every `P1`/`P2` item.
- [ ] Release build succeeds and passes platform binary hardening checks (e.g., PE32+ `0xC160` + `CETCOMPAT`, or language-equivalent security flags).
- [ ] Dependency allowlist check passes (zero unintended third-party crates/packages).
- [ ] Privacy/PII diff scan reports **0 hits** across repository diff and any newly authored skills/docs.
- [ ] Visual/UX proof screenshots captured and directly inspected across extreme locales and minimum viewports (for UI applications).
- [ ] Automated CI workflow (`.github/workflows/ci.yml`) locks these gates for all future PRs.
