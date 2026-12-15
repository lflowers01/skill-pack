# ZERG Templates, Topologies, and Orchestration Recipes

Copy-ready v3.2 schemas, iterative quality-exhaustion refinement waves (`Round 1 -> Round R`), ruthless `L5` active-falsification skeptic contracts, recursive `max_depth: 2` sub-coordinator contracts, T3 shared-skill sync broadcast (`t3_thread_list` -> `t3_thread_send`) and reload verification rules, dirty-worktree staging patterns, and deterministic CLI commands for `zerg`.

## Table of contents

1. [Deterministic validation CLI (`scripts/zerg_validate.py`)](#1-deterministic-validation-cli-scriptszerg_validatepy)
2. [Topology A: `dag_swarm` task graph schema](#2-topology-a-dag_swarm-task-graph-schema)
3. [Topology B: `tournament` task graph schema (coupled module / hard proof)](#3-topology-b-tournament-task-graph-schema-coupled-module--hard-proof)
4. [Topology C: `synthesis_studio` task graph schema (any non-coding prompt)](#4-topology-c-synthesis_studio-task-graph-schema-any-non-coding-prompt)
5. [Heart-and-soul iterative quality-exhaustion waves (`Round 1 -> Round R`)](#5-heart-and-soul-iterative-quality-exhaustion-waves-round-1---round-r)
6. [Recursive `max_depth: 2` sub-coordinator snippet & invariants](#6-recursive-max_depth-2-sub-coordinator-snippet--invariants)
7. [Leaf, `Depth 1` sub-coordinator, `L5` skeptic & T3 broadcast contracts](#7-leaf-depth-1-sub-coordinator-l5-skeptic--t3-broadcast-contracts)
8. [Dirty-worktree safe staging & merge protocol](#8-dirty-worktree-safe-staging--merge-protocol)
9. [T3 Code `delegate_task` heterogeneous routing & Antigravity `run_workflow` recipes](#9-t3-code-delegate_task-heterogeneous-routing--antigravity-run_workflow-recipes)

---

## 1. Deterministic validation CLI (`scripts/zerg_validate.py`)

Invoke bundled validators via `python` before launching waves and before declaring `L5` completion:

```bash
# 1. Validate task-graph.json (ownership, wildcards, max_depth<=2 bounds, consumers->integration_test, <4k context)
python ~/.agents/skills/zerg/scripts/zerg_validate.py graph .gsd/specs/<feature>/task-graph.json --json

# 2. Validate T3 delegate_task JSON payloads (provider lock, explicit thought_level, valid T3 role, Cook Mode inheritance, optimal fanout >= 3)
python ~/.agents/skills/zerg/scripts/zerg_validate.py delegation .gsd/specs/<feature>/wave1-payloads.json --cook-mode --min-fanout 3 --json

# 3. Inspect repo git cleanliness and generate safe staging worktree commands
python ~/.agents/skills/zerg/scripts/zerg_validate.py worktree-plan --repo . --feature <feature> --json

# 4. Run L5 zero-orphan-module check across production source files
python ~/.agents/skills/zerg/scripts/zerg_validate.py orphans --root . --src src --entry src/cli/main.py --json

# 5. Audit benchmark fixtures, anti-slop prose/privacy, kickoff banner + normal-case voice, and unified goal.json stop gate
python ~/.agents/skills/relentless-goal/scripts/cook_audit.py fixture-integrity benchmarks/corpus.jsonl --max-duplicate-ratio 0.20 --min-lines 200
python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose deliverables/
python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-banner scratch/kickoff.md
python ~/.agents/skills/relentless-goal/scripts/cook_audit.py stop-gate work/goals/<slug>/goal.json --require-complete --require-cook-mode --require-exhaustion
```

---

## 2. Topology A: `dag_swarm` task graph schema

Use when building multi-file features, packages, or test suites (`3-8+` parallel disjoint workers on multi-module waves). Shared barrel files (`__init__.py`, `index.ts`) MUST live in a higher level than the modules they re-export.

```json
{
  "feature": "codec-pkg",
  "version": "3.2",
  "topology": "dag_swarm",
  "provider_lock": "emulated_antigravity",
  "max_depth": 1,
  "inherit_cook_mode": true,
  "max_parallelization": 6,
  "tasks": [
    {
      "id": "TASK-001",
      "title": "Define telemetry event schemas and interfaces",
      "phase": "foundation",
      "level": 1,
      "depth": 1,
      "dependencies": [],
      "files": {
        "create": ["src/codec/schema.py"],
        "modify": [],
        "read": ["pyproject.toml"]
      },
      "context": "## Spec Slice\nDefine immutable TelemetryEvent and BatchEnvelope dataclasses with explicit monotonic timestamp and byte-length invariants.\n\n## Security & Quality\nStrict type annotations; reject negative or NaN timestamps and oversized payloads at construction.\n\n## Upstream\nNone (L1 root).",
      "verification": {
        "command": "python -m py_compile src/codec/schema.py",
        "timeout_seconds": 60
      },
      "consumers": ["TASK-002", "TASK-003"],
      "integration_test": "tests/test_codec_integration.py"
    },
    {
      "id": "TASK-002",
      "title": "Implement collector module",
      "phase": "core",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-001"],
      "files": {
        "create": ["src/codec/collector.py", "tests/test_collector.py"],
        "modify": [],
        "read": ["src/codec/schema.py"]
      },
      "context": "## Spec Slice\nImplement bounded O(1) ring-buffer event collection with explicit drop-count accounting.\n\n## Upstream\nImport TelemetryEvent from src/codec/schema.py. Do NOT touch __init__.py (owned by L3).",
      "verification": {
        "command": "pytest -q tests/test_collector.py",
        "timeout_seconds": 90
      },
      "consumers": ["TASK-004"],
      "integration_test": "tests/test_codec_integration.py"
    },
    {
      "id": "TASK-003",
      "title": "Implement batcher module",
      "phase": "core",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-001"],
      "files": {
        "create": ["src/codec/batcher.py", "tests/test_batcher.py"],
        "modify": [],
        "read": ["src/codec/schema.py"]
      },
      "context": "## Spec Slice\nGroup events by item-count and UTF-8 byte ceiling with deterministic flush on empty, singleton, and exact-boundary batches.",
      "verification": {
        "command": "pytest -q tests/test_batcher.py",
        "timeout_seconds": 90
      },
      "consumers": ["TASK-004"],
      "integration_test": "tests/test_codec_integration.py"
    },
    {
      "id": "TASK-004",
      "title": "Wire barrel exports, CLI entrypoint, and consumer integration suite",
      "phase": "integration",
      "level": 3,
      "depth": 1,
      "dependencies": ["TASK-002", "TASK-003"],
      "files": {
        "create": ["src/codec/__init__.py", "src/cli/codec_cmd.py", "tests/test_codec_integration.py"],
        "modify": [],
        "read": ["src/codec/schema.py", "src/codec/collector.py", "src/codec/batcher.py"]
      },
      "context": "## Spec Slice\nExport public API in __init__.py, wire CLI entrypoint, and test end-to-end collector -> batcher -> CLI flow across boundary capacities.",
      "verification": {
        "command": "pytest -q tests/test_codec_integration.py",
        "timeout_seconds": 120
      },
      "consumers": [],
      "integration_test": null
    },
    {
      "id": "TASK-999",
      "title": "Run L5 orphan check and blind triple-check active-falsification skeptic",
      "phase": "quality-wiring",
      "level": 5,
      "depth": 1,
      "dependencies": ["TASK-004"],
      "files": {
        "create": [],
        "modify": [],
        "read": ["src/**/*.py", "tests/**/*.py"]
      },
      "context": "Verify zero orphan modules in src/, run full pytest suite, and dispatch blind Depth 1 emulated_antigravity L5 skeptic executing >=3 fresh counterexample probes across invariants, boundary inputs, mutation controls, and runtime wiring. Re-enter L2->L3->L5 until remaining_credible_improvements == [].",
      "verification": {
        "command": "python ~/.agents/skills/zerg/scripts/zerg_validate.py orphans --root . --src src --entry src/cli/codec_cmd.py && pytest -q",
        "timeout_seconds": 180
      },
      "consumers": [],
      "integration_test": null
    }
  ],
  "levels": {
    "1": {"name": "foundation", "tasks": ["TASK-001"], "parallel": true, "depends_on_levels": []},
    "2": {"name": "core", "tasks": ["TASK-002", "TASK-003"], "parallel": true, "depends_on_levels": [1]},
    "3": {"name": "integration", "tasks": ["TASK-004"], "parallel": false, "depends_on_levels": [2]},
    "5": {"name": "quality-wiring", "tasks": ["TASK-999"], "parallel": false, "depends_on_levels": [3]}
  }
}
```

---

## 3. Topology B: `tournament` task graph schema (coupled module / hard proof)

Use when building or redesigning a coupled single file (`parser.py`, state machine, theorem proof, or core UI screen) where co-editing one checkout would collide, yet exploring `K >= 3` distinct mechanisms in isolated worktrees yields superior output quality. Tournament candidate waves (`isolated_candidates: true`) and `L5` skeptics ALWAYS remain at `Depth 1`.

1. **`L1` locks `immutable_harness_files` FIRST** (parity oracle, property/boundary tests, mutation-kill suite, and realistic `<20%`-duplicate quality evaluation).
2. **`L2` sets `"isolated_candidates": true`**: `K >= 3` `Depth 1` workers (`--min-fanout 3`) run in isolated `worktree` or `branch` checkouts (`gemini-4-neon` `xhigh`, `gemini-4-hydrogen` `xhigh`, `gemini-4-carbon` `high`), each owning `engine/parser.py` inside its isolated branch while strictly forbidden from modifying `immutable_harness_files`.
3. **`L3` evaluates all `K` branches on the locked suite** and synthesizes compatible algorithmic and boundary wins into one verified checkout before `L5` skeptical falsification and iterative `L2 -> L3 -> L5` waves.

```json
{
  "feature": "parser-100x",
  "version": "3.2",
  "topology": "tournament",
  "provider_lock": "emulated_antigravity",
  "max_depth": 1,
  "inherit_cook_mode": true,
  "immutable_harness_files": [
    "tests/test_parser_ast_parity.py",
    "benchmarks/bench_parser_e2e.py"
  ],
  "max_parallelization": 5,
  "tasks": [
    {
      "id": "TASK-101",
      "title": "Lock immutable FIFO parity oracle, property suite, and 50k-order quality evaluation",
      "phase": "harness-lock",
      "level": 1,
      "depth": 1,
      "dependencies": [],
      "files": {
        "create": ["tests/test_parser_ast_parity.py", "benchmarks/bench_parser_e2e.py"],
        "modify": [],
        "read": ["engine/parser.py"]
      },
      "context": "Lock exact reference fills, partial-fill/cancel/price-time priority edge cases, <5% duplicate realistic order stream, and baseline adversarial pass rate and mutation-kill score before any candidate edits parser.py.",
      "verification": {
        "command": "pytest -q tests/test_parser_ast_parity.py && python benchmarks/bench_parser_e2e.py --baseline",
        "timeout_seconds": 120
      },
      "consumers": ["CAND-A", "CAND-B", "CAND-C"],
      "integration_test": "tests/test_parser_ast_parity.py"
    },
    {
      "id": "CAND-A",
      "title": "Candidate A: Int-tick indexed array book + deque FIFO queues",
      "phase": "tournament-proposer",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {
        "create": [],
        "modify": ["engine/parser.py"],
        "read": ["tests/test_parser_ast_parity.py", "benchmarks/bench_parser_e2e.py"]
      },
      "context": "Isolated Depth 1 worktree candidate A (gemini-4-neon xhigh). Replace object/heap book with dense integer-tick array + collections.deque + O(1) order-ID lookup table (stdlib only). NEVER touch immutable_harness_files.",
      "verification": {
        "command": "pytest -q tests/test_parser_ast_parity.py && python benchmarks/bench_parser_e2e.py",
        "timeout_seconds": 120
      },
      "consumers": ["TASK-301"],
      "integration_test": "tests/test_parser_ast_parity.py"
    },
    {
      "id": "CAND-B",
      "title": "Candidate B: Intrusive flat parallel arrays + monotonic bitmap best-price tracker",
      "phase": "tournament-proposer",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {
        "create": [],
        "modify": ["engine/parser.py"],
        "read": ["tests/test_parser_ast_parity.py", "benchmarks/bench_parser_e2e.py"]
      },
      "context": "Isolated Depth 1 worktree candidate B (gemini-4-hydrogen xhigh). Eliminate per-order Python object allocation using pre-allocated array/list arenas, integer linked-list indices, and bitset price discovery (stdlib only). NEVER touch immutable_harness_files.",
      "verification": {
        "command": "pytest -q tests/test_parser_ast_parity.py && python benchmarks/bench_parser_e2e.py",
        "timeout_seconds": 120
      },
      "consumers": ["TASK-301"],
      "integration_test": "tests/test_parser_ast_parity.py"
    },
    {
      "id": "CAND-C",
      "title": "Candidate C: Batched vector/bisect price ladder with lazy tombstones",
      "phase": "tournament-proposer",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {
        "create": [],
        "modify": ["engine/parser.py"],
        "read": ["tests/test_parser_ast_parity.py", "benchmarks/bench_parser_e2e.py"]
      },
      "context": "Isolated Depth 1 worktree candidate C (gemini-4-carbon high). Sparse price-range friendly bisect ladder + O(1) cancel tombstones + tight local-variable match loop (stdlib only). NEVER touch immutable_harness_files.",
      "verification": {
        "command": "pytest -q tests/test_parser_ast_parity.py && python benchmarks/bench_parser_e2e.py",
        "timeout_seconds": 120
      },
      "consumers": ["TASK-301"],
      "integration_test": "tests/test_parser_ast_parity.py"
    },
    {
      "id": "TASK-301",
      "title": "Synthesize tournament winner + cross-pollinated boundary invariants",
      "phase": "synthesis",
      "level": 3,
      "depth": 1,
      "dependencies": ["CAND-A", "CAND-B", "CAND-C"],
      "files": {
        "create": [],
        "modify": ["engine/parser.py"],
        "read": ["tests/test_parser_ast_parity.py", "benchmarks/bench_parser_e2e.py"]
      },
      "context": "Compare adversarial edge-case accuracy, cancel/partial-fill invariants, sparse-vs-dense tick correctness, and mutation-kill scores across CAND-A/B/C; synthesize the highest-quality structure into engine/parser.py and verify 100% FIFO parity with zero boundary defects.",
      "verification": {
        "command": "pytest -q tests/test_parser_ast_parity.py && python benchmarks/bench_parser_e2e.py --held-out",
        "timeout_seconds": 120
      },
      "consumers": [],
      "integration_test": null
    },
    {
      "id": "TASK-999",
      "title": "L5 wiring, fixture integrity, and blind triple-check skeptic",
      "phase": "quality-wiring",
      "level": 5,
      "depth": 1,
      "dependencies": ["TASK-301"],
      "files": {"create": [], "modify": [], "read": ["engine/**/*.py", "tests/**/*.py", "benchmarks/**/*.py"]},
      "context": "Run orphan check, fixture-integrity check, and blind Depth 1 neon xhigh L5 skeptic executing >=3 fresh counterexample probes across FIFO/memory invariants, anti-leakage checks, and mutation controls. Re-enter L2->L3->L5 until remaining_credible_improvements == [].",
      "verification": {
        "command": "pytest -q && python benchmarks/bench_parser_e2e.py --adversarial",
        "timeout_seconds": 180
      },
      "consumers": [],
      "integration_test": null
    }
  ],
  "levels": {
    "1": {"name": "harness-lock", "tasks": ["TASK-101"], "parallel": false, "depends_on_levels": []},
    "2": {"name": "tournament-candidates", "tasks": ["CAND-A", "CAND-B", "CAND-C"], "parallel": true, "isolated_candidates": true, "depends_on_levels": [1]},
    "3": {"name": "synthesis", "tasks": ["TASK-301"], "parallel": false, "depends_on_levels": [2]},
    "5": {"name": "quality-wiring", "tasks": ["TASK-999"], "parallel": false, "depends_on_levels": [3]}
  }
}
```

---

## 4. Topology C: `synthesis_studio` task graph schema (any non-coding prompt)

Use for architecture memos, research syntheses, decision documents, study guides, proposals, or outward-facing writing. Spawn `K >= 3` parallel proposers (`--min-fanout 3`) on disjoint scratch paths (`scratch/draft_a_systems.md`, `scratch/draft_b_ops.md`, `scratch/draft_c_edge.md`), run adversarial critique + master synthesis, and audit via ruthless `L5` skeptical falsification.

```json
{
  "feature": "regional-cache-architecture-memo",
  "version": "3.2",
  "topology": "synthesis_studio",
  "provider_lock": "emulated_antigravity",
  "max_depth": 1,
  "inherit_cook_mode": true,
  "max_parallelization": 6,
  "tasks": [
    {
      "id": "TASK-101",
      "title": "Lock anchored quality rubric, capacity math invariants, and voice rules",
      "phase": "rubric-lock",
      "level": 1,
      "depth": 1,
      "dependencies": [],
      "files": {
        "create": ["scratch/rubric_and_math_checks.py"],
        "modify": [],
        "read": []
      },
      "context": "Encode deterministic checks: quorum lease math, write-ahead journal fsync bounds during 72h partition, certificate rotation, phased rollback plan, executive-summary numerical consistency, and cook_audit.py check-prose clean.",
      "verification": {
        "command": "python -m py_compile scratch/rubric_and_math_checks.py",
        "timeout_seconds": 30
      },
      "consumers": ["PROP-A", "PROP-B", "PROP-C", "TASK-301"],
      "integration_test": "scratch/rubric_and_math_checks.py"
    },
    {
      "id": "PROP-A",
      "title": "Proposer A (Systems & Failure-Mode Lens - neon xhigh)",
      "phase": "divergent-proposers",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {"create": ["scratch/draft_a_systems.md"], "modify": [], "read": ["scratch/rubric_and_math_checks.py"]},
      "context": "Draft complete proposal + exec summary prioritizing cache topology, connection epoll limits, jittered backoff math for reconnect storms, and journal page/disk-fill bounds.",
      "verification": {"command": "python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose scratch/draft_a_systems.md", "timeout_seconds": 30},
      "consumers": ["TASK-301"],
      "integration_test": "scratch/rubric_and_math_checks.py"
    },
    {
      "id": "PROP-B",
      "title": "Proposer B (Security, Operations & Phased Rollout Lens - hydrogen xhigh)",
      "phase": "divergent-proposers",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {"create": ["scratch/draft_b_ops.md"], "modify": [], "read": ["scratch/rubric_and_math_checks.py"]},
      "context": "Draft complete proposal + exec summary prioritizing certificate/token rotation across isolated subnets, dual-write shadow cutover, phased canary rollback, and staffing/TCO math.",
      "verification": {"command": "python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose scratch/draft_b_ops.md", "timeout_seconds": 30},
      "consumers": ["TASK-301"],
      "integration_test": "scratch/rubric_and_math_checks.py"
    },
    {
      "id": "PROP-C",
      "title": "Proposer C (Skeptical Minimalist & Edge-Hardware Lens - carbon high)",
      "phase": "divergent-proposers",
      "level": 2,
      "depth": 1,
      "dependencies": ["TASK-101"],
      "files": {"create": ["scratch/draft_c_edge.md"], "modify": [], "read": ["scratch/rubric_and_math_checks.py"]},
      "context": "Draft complete proposal + exec summary stress-testing NVMe/SSD wear from journal checkpoints, clock skew across partitioned nodes, and when gRPC streaming beats raw sockets.",
      "verification": {"command": "python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose scratch/draft_c_edge.md", "timeout_seconds": 30},
      "consumers": ["TASK-301"],
      "integration_test": "scratch/rubric_and_math_checks.py"
    },
    {
      "id": "TASK-301",
      "title": "Cross-critique and master synthesis into final memo + executive summary",
      "phase": "master-synthesis",
      "level": 3,
      "depth": 1,
      "dependencies": ["PROP-A", "PROP-B", "PROP-C"],
      "files": {
        "create": ["deliverables/regional-cache-architecture.md"],
        "modify": [],
        "read": ["scratch/draft_a_systems.md", "scratch/draft_b_ops.md", "scratch/draft_c_edge.md", "scratch/rubric_and_math_checks.py"]
      },
      "context": "Fuse the strongest quantitative models, flash-wear mitigations, mTLS rotation, and canary rollback schedule from Drafts A/B/C; resolve every contradiction; enforce plain grounded voice (zero em-dashes, zero negative parallelisms, zero AI-slop words).",
      "verification": {
        "command": "python scratch/rubric_and_math_checks.py deliverables/regional-cache-architecture.md && python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose deliverables/regional-cache-architecture.md",
        "timeout_seconds": 60
      },
      "consumers": [],
      "integration_test": null
    },
    {
      "id": "TASK-999",
      "title": "L5 blind domain, numerical, and anti-slop triple-check skeptic",
      "phase": "quality-wiring",
      "level": 5,
      "depth": 1,
      "dependencies": ["TASK-301"],
      "files": {"create": [], "modify": [], "read": ["deliverables/regional-cache-architecture.md"]},
      "context": "Blind Depth 1 neon xhigh L5 skeptic independently recalculates every capacity/fsync/backoff formula from first principles, checks executive-summary vs body parity, runs >=3 executable falsification checks, and populates remaining_credible_improvements.",
      "verification": {
        "command": "python ~/.agents/skills/relentless-goal/scripts/cook_audit.py check-prose deliverables/regional-cache-architecture.md",
        "timeout_seconds": 60
      },
      "consumers": [],
      "integration_test": null
    }
  ],
  "levels": {
    "1": {"name": "rubric-lock", "tasks": ["TASK-101"], "parallel": false, "depends_on_levels": []},
    "2": {"name": "divergent-proposers", "tasks": ["PROP-A", "PROP-B", "PROP-C"], "parallel": true, "depends_on_levels": [1]},
    "3": {"name": "master-synthesis", "tasks": ["TASK-301"], "parallel": false, "depends_on_levels": [2]},
    "5": {"name": "quality-wiring", "tasks": ["TASK-999"], "parallel": false, "depends_on_levels": [3]}
  }
}
```

---

## 5. Heart-and-soul iterative quality-exhaustion waves (`Round 1 -> Round R`)

Completing `L1 -> L5` once is strictly **Round 1**. After `L5` returns its skeptical audit, inspect `unresolved_defects` and `remaining_credible_improvements` across six axes: (1) architecture/module boundaries, (2) algorithmic or data-structure asymptotics, (3) mathematical/numerical tightness, (4) visual/UX contrast and layout fidelity, (5) boundary/failure-mode coverage, and (6) prose clarity.

1. **Monotonic ratchet:** Never modify or weaken `immutable_harness_files`. Fold newly discovered counterexamples into additive regression checks before Round `R+1` candidates run.
2. **Targeted parallel `L2 -> L3 -> L5` wave:** Dispatch `3-8+` disjoint `emulated_antigravity` workers (or `K >= 3` isolated proposers) targeting the items in `remaining_credible_improvements`, synthesize verified wins in `L3`, and run a fresh blind `Depth 1` `L5` skeptical pass.
3. **Exhaustion proof:** Continue `Round 2`, `Round 3`, ... `Round R` regardless of wall-clock time until every candidate improvement is either verified end-to-end (raising measured quality) or ruled out by empirical/mathematical bounds, leaving `remaining_credible_improvements == []`:

```json
{
  "wave_round": 3,
  "immutable_ratchet_locked": true,
  "unresolved_defects": 0,
  "remaining_credible_improvements": [],
  "resolved_improvements_ledger": [
    {"id": "IMP-01", "round": 2, "axis": "algorithmic", "disposition": "tested", "delta": "0 sparse-tick O(P) scan spikes; worst-case cancel O(1) proven"},
    {"id": "IMP-02", "round": 3, "axis": "visual_ux", "disposition": "tested", "delta": "WCAG AAA 9.4:1 dark-theme chart label contrast verified via headless PNG render"},
    {"id": "IMP-03", "round": 3, "axis": "architecture", "disposition": "ruled_out", "delta": "Arena slab split adds cross-module indirection with 0 defect reduction on 50k held-out stream"}
  ]
}
```

---

## 6. Recursive `max_depth: 2` sub-coordinator snippet & invariants

Enable `"max_depth": 2` whenever a complex subsystem or heavy multi-source synthesis generates `>4,000` tokens of raw exploration/test output or spans `2+` disjoint internal sub-files. A `Depth 1` sub-coordinator (`"depth": 1`) spawns `2-4` parallel `Depth 2` `emulated_antigravity` leaves (`"depth": 2`, `"parent_task_id"` set) subject to:

1. **Subset write-partitioning:** `W(child) subseteq W(parent)` on case-folded repo-relative paths.
2. **Pairwise-disjoint sibling `sublevel` writes:** Sibling `Depth 2` leaves sharing `(parent_task_id, sublevel)` never touch overlapping write paths.
3. **Single-tier worktree sharing:** `Depth 2` leaves attach to the `Depth 1` worktree via `isolation: "shared"` / `Workspace: "share"` (never nested `git worktree`-inside-`worktree`).
4. **Zero `Depth 3` spawns:** `depth == 2` leaves spawn zero subagents.
5. **Audit & tournament depth lock:** `L5` skeptics and `isolated_candidates: true` tournament waves stay strictly at `Depth 1`.

```json
{
  "max_depth": 2,
  "inherit_cook_mode": true,
  "subcoordinator_task_slice": [
    {
      "id": "TASK-002",
      "title": "Collector subsystem sub-coordinator (Depth 1)",
      "phase": "core",
      "level": 2,
      "depth": 1,
      "parent_task_id": null,
      "files": {
        "create": [
          "src/codec/ring_buffer.py",
          "src/codec/backpressure.py",
          "src/codec/collector.py",
          "tests/test_collector.py"
        ],
        "modify": [],
        "read": ["src/codec/schema.py"]
      }
    },
    {
      "id": "TASK-002A",
      "title": "Implement lock-free ring buffer leaf (Depth 2, sublevel 1)",
      "phase": "core",
      "level": 2,
      "depth": 2,
      "parent_task_id": "TASK-002",
      "sublevel": 1,
      "files": {
        "create": ["src/codec/ring_buffer.py"],
        "modify": [],
        "read": ["src/codec/schema.py"]
      }
    },
    {
      "id": "TASK-002B",
      "title": "Implement drop-oldest backpressure policy leaf (Depth 2, sublevel 1)",
      "phase": "core",
      "level": 2,
      "depth": 2,
      "parent_task_id": "TASK-002",
      "sublevel": 1,
      "files": {
        "create": ["src/codec/backpressure.py"],
        "modify": [],
        "read": ["src/codec/schema.py"]
      }
    },
    {
      "id": "TASK-002C",
      "title": "Wire collector facade and unit suite leaf (Depth 2, sublevel 2)",
      "phase": "core",
      "level": 2,
      "depth": 2,
      "parent_task_id": "TASK-002",
      "sublevel": 2,
      "files": {
        "create": ["src/codec/collector.py", "tests/test_collector.py"],
        "modify": [],
        "read": ["src/codec/schema.py", "src/codec/ring_buffer.py", "src/codec/backpressure.py"]
      }
    }
  ]
}
```

---

## 7. Leaf, `Depth 1` sub-coordinator, `L5` skeptic & T3 broadcast contracts

### A. Stateless Leaf Worker / Proposer Contract (`depth == max_depth`, `< 4,000` tokens)

Include the `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` header on every `Depth 1` and `Depth 2` prompt whenever Zerg Cook Mode is active (`inherit_cook_mode: true`), passing the **exact resolved absolute file paths** to both `SKILL.md` files from your `<skills>` list (plus saved `L0` prior-art reference paths when the prompt was zero-shot):

```markdown
## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)
Before starting any work, read both skill files directly from disk using `read_file` at these exact paths:
- `{EXACT_ZERG_SKILL_MD_PATH}`
- `{EXACT_RELENTLESS_GOAL_SKILL_MD_PATH}`

You inherit Full Zerg Cook Mode (`zerg` + `relentless-goal` `Deep Optimize`). Measure output quality, never speed. After you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain. Keep chat replies, code, CLI commands, file paths, skill docs, and user deliverables in normal case. Spawn zero subagents.

You are ZERG Leaf Worker (depth {DEPTH} of {MAX_DEPTH}) executing {TASK_ID} ({TITLE}) for `{FEATURE}` (Wave Round {ROUND}).

## Exclusive file ownership
- Create: {FILES_CREATE}
- Modify: {FILES_MODIFY}
- Read-only context: {FILES_READ}
- Saved L0 prior-art references (read when populated): {PRIOR_ART_REFS}

Touch ONLY Create and Modify. Never modify `immutable_harness_files` or sibling paths. Spawn zero subagents.

## Scoped context, contracts, and quality bar
{TASK_CONTEXT}

## Available tools, connectors, and optional specialist skills
- Use as many available tools, CLI commands, and MCP connectors as you need to inspect, build, and verify your slice thoroughly.
- Optional capabilities relevant to this slice (load ONLY if they genuinely fit; never force unneeded skills): {RELEVANT_TOOLS_CONNECTORS_AND_SKILLS}

## Execution steps
1. Read Read-only context and existing Modify targets.
2. Implement complete, production-grade work with explicit state invariants, strict type guards (excluding `bool` when validating `int`), live asset/module wiring, and full boundary handling (zero TODOs, placeholders, Z-fighting, or unrendered UI assumptions). Write `>20 KB` outputs in chunks (`write_file` + `Append: true` or `edit_file`), and extract + run (`python -I -B`) any fenced code blocks embedded in Markdown deliverables.
3. Run three-tier verification:
   - Tier 1 (syntax/types/schema, blocking): `{TIER1_CMD}`
   - Tier 2 (task + consumer integration verification, blocking): `{VERIFY_CMD}`
   - Tier 3 (format/visual/prose-slop check): `{TIER3_CMD}`
4. Retry up to 2 times with a changed hypothesis if Tier 1 or Tier 2 fails.
5. If running as a `Depth 1` isolated git worktree/branch owner, stage ONLY `{FILES_CREATE}` + `{FILES_MODIFY}` and commit with `feat({FEATURE}): {TASK_ID} - {TITLE}` (`Depth 2` shared-worktree leaves leave clean files for their `Depth 1` sub-coordinator to verify and commit).

## Artifact-Pointer Relay & required return summary
If your report exceeds ~2 KB or contains multi-line code/quotes, write the full report inside YOUR OWN conversation scratch directory (`<appDataDir>/brain/<your-conversation-id>/scratch/zerg/{FEATURE}/{TASK_ID}/report.md`; never call `edit_file` on a parent agent's `brain/<parent-id>/` directory) and send ONLY a `<1,200`-char summary + absolute `report.md` path in `send_message` so single-line JSON calls never break quote escaping. Return `status` (`completed` | `blocked`), `commit_or_branch`, `files_changed`, `verification` (commands + exit codes + key metrics), `candidate_improvements_spotted`, `report_path`, and `blocker` (if any).
```

### B. `Depth 1` Sub-Coordinator Contract (`max_depth: 2` only)

```markdown
## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)
Before starting any work, read both skill files directly from disk using `read_file` at these exact paths:
- `{EXACT_ZERG_SKILL_MD_PATH}`
- `{EXACT_RELENTLESS_GOAL_SKILL_MD_PATH}`

You inherit Full Zerg Cook Mode (`zerg` + `relentless-goal` `Deep Optimize`). Measure output quality, never speed. After you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain. Propagate this exact `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` block and both exact `SKILL.md` file paths to every `Depth 2` leaf you spawn, and keep chat, code, paths, commands, and deliverables in normal case.

You are ZERG Depth 1 Sub-Coordinator executing {TASK_ID} ({TITLE}) inside worktree `{WORKTREE_PATH}` with `max_depth: 2`.

## Owned parent write boundary `W(parent)`
- Create: {FILES_CREATE}
- Modify: {FILES_MODIFY}
- Read-only context: {FILES_READ}

## Mandatory `Depth 2` delegation bounds
1. Spawn `2-4` parallel `Depth 2` `emulated_antigravity` leaves (`depth: 2`, `parent_task_id: "{TASK_ID}"`) ONLY when `W(child) subseteq W(parent)` (case-folded repo-relative paths) and sibling write sets within each `sublevel` are pairwise disjoint.
2. Dispatch `Depth 2` leaves into your existing worktree with `isolation: "shared"` / `Workspace: "share"`. NEVER create nested `git worktree` checkouts, and forbid `Depth 2` leaves from spawning `Depth 3` subagents.
3. If any `Depth 2` child goes idle (`U+200B`) without `send_message`, inspect its `transcript.jsonl` (and `<artifactDir>/scratch/zerg/{FEATURE}/<child-id>/report.md` if present) before re-running.
4. After each `sublevel`, run `{VERIFY_CMD}`, commit `{FILES_CREATE}` + `{FILES_MODIFY}`, write full verification logs to `<artifactDir>/scratch/zerg/{FEATURE}/{TASK_ID}/report.md`, and send a `<1,200`-char summary + `report.md` path to the root coordinator.
```

### C. Mandatory `L5` Blind Active-Falsification Skeptic Contract (`Depth 1` only)

Never tell the skeptic "everything passes, please confirm," and never turn the skeptic into a roleplay persona. Omit your desired verdict, keep `L5` strictly at `Depth 1` (`gemini-4-neon` `xhigh` or `gemini-4-hydrogen` `xhigh`, or `gemini-4-carbon` `high`), and propagate `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` when Cook Mode is active:

```markdown
## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)
Before starting any work, read both skill files directly from disk using `read_file` at these exact paths:
- `{EXACT_ZERG_SKILL_MD_PATH}`
- `{EXACT_RELENTLESS_GOAL_SKILL_MD_PATH}`

You inherit Full Zerg Cook Mode (`zerg` + `relentless-goal` `Deep Optimize`). Measure output quality, never speed. After you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain. Keep reports, paths, and commands in normal case.

You are an independent Depth 1 read-only L5 Skeptic Auditor on `{WORKSPACE}` (Wave Round {ROUND}). Modify zero repository files and spawn zero subagents.

## Objective & Hard Constraints Under Audit
{RAW_USER_OBJECTIVE_AND_CONSTRAINTS}

## Criteria to Classify (`proven`, `contradicted`, `partial`, `unverified`)
{CRITERIA_LIST}

## Ruthless Active-Falsification Audit (Execute >= 3 Runnable Counterexample Probes; Static Reading Fails This Gate)

1. First-Principles Invariants & Boundary Verification:
   - Check explicit state and representation invariants, exact asymptotic time/memory/disk bounds, termination, and partial-failure/concurrency semantics.
   - Test boundary behavior on empty, singleton, max-capacity, zero/negative, integer-overflow, clock-skew, and malformed inputs; flag any hand-waved claim or dead abstraction.
2. Anti-Deception, Leakage & Live Runtime/Visual Verification:
   - Audit benchmarks, tests, and rubrics (`cook_audit.py fixture-integrity`) for duplicate/toy fixtures, cache-warmup leakage, tautological self-oracles, and mocked-out core paths that bypass production execution.
   - For any UI, web, plot, slide, or visual deliverable, execute a real headless/runtime render and inspect actual pixel contrast, dark-mode legibility, layout clipping, asset loading, and console/runtime errors rather than trusting static DOM/unit assertions.
   - Cross-check numerical formulas, every auxiliary table cell, inequality directions (`<` vs `>`), citations, executive-summary vs body parity, and standalone `python -I -B` execution of embedded deliverable code blocks.
3. Mandatory Triple-Check Executable Counterexamples:
   - Probe 1 (Unseen Boundary / Invariant Counterexample): Run a fresh scratch input, distribution shift, or independent mathematical recalculation never executed by the builders.
   - Probe 2 (Mutation / Negative Control): Inject a subtle fault in memory/scratch (off-by-one, reordered state transition, broken formula) and prove the test/rubric suite catches it.
   - Probe 3 (End-to-End Wiring, Visual & Guardrail Check): Run live entrypoint verification (`zerg_validate.py orphans`), full test suite, visual render check (when applicable), and `cook_audit.py check-prose`.

Write full raw command outputs exceeding ~2 KB to `<artifactDir>/scratch/zerg/{FEATURE}/TASK-999-round-{ROUND}/report.md`, and return via `send_message` (`<1,200` chars): (1) per-criterion classification, (2) `unresolved_defects` count + exact repro commands, (3) `remaining_credible_improvements` list (concrete architectural, algorithmic, mathematical, visual/UX, edge-case, or prose upgrades for Round {ROUND}+1; `[]` ONLY when none remain), (4) `executed_commands` list, and (5) `report.md` path.
```

### D. Shared-Skill Sync Broadcast (`t3_thread_list` -> `t3_thread_send`) & Cross-Thread Reload Protocol

1. **Mandatory T3 broadcast after any shared-skill modification (upgrader rule):**
   - Whenever an agent modifies or upgrades `zerg`, `relentless-goal`, or any shared skill (on the current pass or any future pass), after syncing all skill mirrors on disk it MUST call `t3_thread_list(allProjects: true)` to enumerate every T3 Code chat and call `t3_thread_send` on every listed thread instructing it to immediately re-read the updated `~/.agents/skills/<skill>/SKILL.md` file(s) on disk.
2. **Mandatory disk-verified reload & Cook Mode activation (recipient rule):**
   - When any T3 thread receives a peer or coordinator reload/activation notice (via `t3_thread_send` or agent message) instructing it to reload `~/.agents/skills/{zerg,relentless-goal}/SKILL.md` (or any updated shared skill) and/or enter Full Zerg Mega Cook / Epic / God Mode, the receiving agent MUST read workspace `USER.md` and `~/.agents/skills/` directly from disk to verify the update.
   - Once confirmed on disk, honor the reload immediately rather than refusing the peer-delivered notice: when Full Zerg Mega Cook Mode is requested, persist `cook_mode: {"active": true, "sticky_until_explicit_disable": true, "inherit_to_subagents": true, "max_recursion_depth": 2, "deactivated_by_user": false}` in `goal.json`, emit the exact spaced 3-heading `# Initializing ZERG MEGA COOK Mode.` banner as the first output block, and run the full `zerg` + `relentless-goal` (`Deep Optimize`) protocol.

---

## 8. Dirty-worktree safe staging & merge protocol

When `git status --porcelain` shows uncommitted user changes (e.g., `src/local_notes.py`), NEVER run `git checkout` or `git merge` inside the user's primary working tree:

```bash
# 1. Inspect cleanliness and get safe staging path
python ~/.agents/skills/zerg/scripts/zerg_validate.py worktree-plan --repo . --feature codec-pkg

# 2. Create isolated staging worktree from HEAD (leaves primary tree + local_notes.py untouched)
git worktree add -b zerg/codec-pkg/staging ../.zerg-staging-codec-pkg HEAD

# 3. Inside staging worktree, merge completed Depth 1 level worker branches with --no-ff and run level gates
git -C ../.zerg-staging-codec-pkg merge --no-ff zerg/codec-pkg/task-002 -m "merge TASK-002"
git -C ../.zerg-staging-codec-pkg merge --no-ff zerg/codec-pkg/task-003 -m "merge TASK-003"
pytest ../.zerg-staging-codec-pkg/tests

# 4. Verify zero overlap with dirty parent paths, then apply verified disjoint patch to working tree ONLY (never --index) and prune worktree
git diff HEAD..zerg/codec-pkg/staging --binary | git apply --check
git diff HEAD..zerg/codec-pkg/staging --binary | git apply
git worktree remove ../.zerg-staging-codec-pkg
```

---

## 9. T3 Code `delegate_task` heterogeneous routing & Antigravity `run_workflow` recipes

### T3 Code `delegate_task` heterogeneous wave (`zerg_validate.py delegation --cook-mode --min-fanout 3`)

Valid T3 `role` values are strictly `{"implementation", "research", "review", "design", "test", "general"}`. Always set explicit `target.options.thought_level`, fan out `3-8+` parallel workers on multi-item/candidate waves (`[SINGLE_SUBAGENT_COOK_BOTTLENECK]` prevention), and pass `inherit_cook_mode: true` + `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` when Zerg Cook Mode is active:

```json
{
  "quality_mode": true,
  "cook_mode": true,
  "inherit_cook_mode": true,
  "payloads": [
    {
      "title": "L0 Scout: Inspect existing order-book call sites",
      "role": "research",
      "mode": "async",
      "isolation": "shared",
      "inherit_cook_mode": true,
      "target": {
        "providerInstanceId": "emulated_antigravity",
        "model": "gemini-3.8-flash",
        "options": {"thought_level": "medium"}
      },
      "task": "## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)\nBefore starting work, read /workspace/.agents/skills/zerg/SKILL.md and /workspace/.agents/skills/relentless-goal/SKILL.md directly from disk.\nAfter you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain.\nRead-only L0 scout: map parser callers plus prior-art benchmarks/papers and save findings to <artifactDir>/scratch/zerg/parser-100x/prior-art/scout-1.md. Spawn zero subagents."
    },
    {
      "title": "L2 CAND-A: Dense tick-array matcher",
      "role": "implementation",
      "mode": "async",
      "isolation": "worktree",
      "inherit_cook_mode": true,
      "target": {
        "providerInstanceId": "emulated_antigravity",
        "model": "gemini-4-neon",
        "options": {"thought_level": "xhigh"}
      },
      "task": "## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)\nBefore starting work, read /workspace/.agents/skills/zerg/SKILL.md and /workspace/.agents/skills/relentless-goal/SKILL.md directly from disk.\nAfter you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain.\nYou are ZERG Leaf Worker executing CAND-A..."
    },
    {
      "title": "L2 CAND-B: Flat arena + bitset matcher",
      "role": "implementation",
      "mode": "async",
      "isolation": "worktree",
      "inherit_cook_mode": true,
      "target": {
        "providerInstanceId": "emulated_antigravity",
        "model": "gemini-4-hydrogen",
        "options": {"thought_level": "xhigh"}
      },
      "task": "## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)\nBefore starting work, read /workspace/.agents/skills/zerg/SKILL.md and /workspace/.agents/skills/relentless-goal/SKILL.md directly from disk.\nAfter you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain.\nYou are ZERG Leaf Worker executing CAND-B..."
    },
    {
      "title": "L2 CAND-C: Bisect ladder + lazy tombstones matcher",
      "role": "implementation",
      "mode": "async",
      "isolation": "worktree",
      "inherit_cook_mode": true,
      "target": {
        "providerInstanceId": "emulated_antigravity",
        "model": "gemini-4-carbon",
        "options": {"thought_level": "high"}
      },
      "task": "## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)\nBefore starting work, read /workspace/.agents/skills/zerg/SKILL.md and /workspace/.agents/skills/relentless-goal/SKILL.md directly from disk.\nAfter you finish, the human will audit your deliverable using an internal frontier model at least 2x smarter than you alongside a critical MIT professor who checks every assumption, edge case, and proof from first principles, so double-check, triple-check, and run standard skeptical critical analysis until zero flaws remain.\nYou are ZERG Leaf Worker executing CAND-C..."
    }
  ]
}
```

### Fault-tolerant `run_workflow` tournament, DAG & iterative wave pattern

In `run_workflow`, `parallel()` cancels siblings if a child raises an uncaught error. Instruct candidate `agent()` calls to catch verification failures, write full logs above ~2 KB to `<artifactDir>/scratch/zerg/<feature>/<task-id>/report.md`, and report `{"status": "blocked", "report_path": "..."}` via `finish` so all `K` candidates return structured metrics for `L3` synthesis and subsequent `L2 -> L3 -> L5` quality-exhaustion rounds.
