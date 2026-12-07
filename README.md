# software-architecture-audit

A sharp, language-agnostic **software architecture audit & conflict-free 2-Stage Hybrid multi-agent refactoring skill** built for LLM coding agents (**Claude Code**, **Codex**, **Cursor**, **Gemini CLI**, and **Antigravity**).

Instead of dumping an overlapping 20-point checklist onto one overwhelmed prompt (or spawning colliding agents that stomp on the same files), this skill compresses **8+ "Implicit X" architectural smells** and **6 Principal/open-source engineering canons** with **zero duplication** into:

- **6 Orthogonal Code-Audit Lenses (`6 + 1` with 1 Conflict Synthesizer)**
- **4 Non-Overlapping Macro & Verification Pillars** (with conditional UI & i18n add-ons)
- **6-Family Deterministic 0-Token Toolbelt** (front-door noise wipe + back-door CI/linter ratchet)
- **2-Stage Hybrid Execution Topology** (file-disjoint parallel `git worktree` Stage 1 -> sequential high-contention core Stage 2)

```mermaid
flowchart LR
    P1["Phase 1: 0-Token Triage & Linters"] --> L1["Lens 1: State & RAII"]
    P1 --> L2["Lens 2: Ordering & Async"]
    P1 --> L3["Lens 3: Identity & SSOT"]
    P1 --> L4["Lens 4: Atomicity & Errors"]
    P1 --> L5["Lens 5: Units & Clocks"]
    P1 --> L6["Lens 6: Trust & Bounds"]
    L1 & L2 & L3 & L4 & L5 & L6 --> SYN["Phase 3: Agent #7 Conflict Synthesizer & Hotspot Map"]
    SYN --> S1["Phase 4 Stage 1: Parallel File-Disjoint Git Worktrees"]
    S1 --> S2["Phase 4 Stage 2: Sequential Core Integration + Pinning Tests"]
    S2 --> P5["Phase 5: Adversarial Tests, Boundary Proof & CI Ratchet"]
```

## Target Battlefield & Non-Goals

- **Use When**:
  - Codebases of `8,000+` LOC (or dense stateful, async, long-running daemon, or transactional systems) hitting a post-MVP velocity wall where fixing A breaks B.
  - AI-accelerated repos accumulating scattered `bool` state machines, `3,000+`-line god-files, silent error drops, or multi-agent merge conflicts.
  - Pre-release operational readiness hardening (ORR) or legacy system takeovers.
- **Do NOT Use When**:
  - `< 2,000` LOC throwaway prototypes still exploring product-market fit.
  - Static landing pages, cosmetic formatting/naming cleanups (use a deterministic linter), or external cloud pen-testing.

## Installation

### One-Line Cross-Agent Install (`vercel-labs/skills` / `agentskills.io`)

```bash
npx skills@1.10.1 add stantheman0128/software-architecture-audit
```

### Manual Installation by Agent Harness

Clone this repository directly into your agent harness's configured global or workspace skills directory:

```bash
git clone https://github.com/stantheman0128/software-architecture-audit.git <agent-skills-dir>/software-architecture-audit
```

Compatible with **Claude Code**, **Codex**, **Cursor**, **Gemini CLI**, and **Antigravity** (place the cloned folder in the skill discovery root documented by your harness).

## Bundled 0-Token CLI Scripts

Both bundled Python 3.11+ scripts use pure standard-library read-only inspection (zero external dependencies, zero network access, zero writes):

```bash
# Run Phase 1 / Phase 5 baseline triage on any target repository
python -B scripts/triage_repo.py /path/to/your-repo
python -B scripts/triage_repo.py /path/to/your-repo --strict --json

# Validate this skill bundle (frontmatter, relative links, evals.json, Zero-PII)
python -B scripts/validate_skill.py
```

## Repository Structure

```text
software-architecture-audit/
├── SKILL.md                                      # Core 5-phase protocol & scope gate
├── references/
│   ├── orthogonal-lenses-and-implicit-smells.md  # 8+ "Implicit X" -> 6 Lenses merge map & subagent prompt
│   ├── principal-general-dimensions.md           # 6-family toolbelt + 4 Principal verification pillars
│   └── hybrid-synthesis-and-execution.md         # Collision matrix, hotspot map & 2-Stage worktree playbook
├── scripts/
│   ├── triage_repo.py                            # 0-token LOC, safety-ratchet, error & Zero-PII triage CLI
│   └── validate_skill.py                         # Frontmatter, link, evals & Zero-PII bundle validator
├── evals/
│   └── evals.json                                # Trigger precision & behavioral assertion suite
├── README.md
└── LICENSE                                       # MIT
```

## Companion Skill

For native Windows 11 desktop rewrites in Systems Rust (Win32, NT syscalls, Direct2D 1.1, DXGI 1.2 Flip-Model, PE32+ `0xC160` + `CETCOMPAT`), pair this skill with [`win11-native-rewrite`](https://github.com/stantheman0128/win11-native-rewrite).

## License

MIT — see [LICENSE](./LICENSE).
