---
name: zerg
description: "Use when the user invokes zerg, /zerg, zerg mode, full zerg mode, zero effort rapid growth, mega swarm, zerg mega cook mode, full zerg epic mode, epic mode, full cook mode, mega cook, cook mode, insane mode, full insane mode, beast mode, full beast mode, zerg crazy mode, or god mode, or when a substantial task benefits from parallel multi-worker execution, candidate tournaments, multi-angle synthesis, iterative quality-exhaustion waves, or recursive subagent orchestration on emulated_antigravity."
---

# ZERG (Zero-Effort Rapid Growth)

Coordinate stateless `emulated_antigravity` worker waves across code, algorithms, proofs, research, specs, UI systems, and prose without metered quota burn, merge collisions, or bureaucratic spin.

**Core principle: Measure output quality, never speed, and spend 90%+ of tokens on domain problem-solving rather than protocol bookkeeping.** Score work strictly on functional parity, boundary/edge-case completeness, defect elimination, mutation-kill sensitivity, rendered runtime legibility, and exact code-to-prose parity.

**Post-delivery audit bar:** Every finished deliverable will be audited afterward by the user with a `>=2x` stronger frontier model and a first-principles MIT professor. Double-check derivations, state transitions, boundaries, and live entrypoints until zero real deliverable flaws remain.

## 1. Right-sized orchestration, provider lock & fast-paths

Scale orchestration to **true decomposability and uncertainty** instead of forcing identical ceremony onto every task:

1. **Task criticality fast-path & upfront communication (`"task_criticality": "non_critical"`):** Classify every turn upfront. For non-critical turns (answering status/clarification questions, communicating info, rendering quick charts/previews of existing metrics, or simple toggles), deliver the user's answer or visual **immediately inline in `1-3` sentences** with zero subagents, `L0` scouting, `L5` skeptics, or `exhaustion_audit` waves while keeping `cook_mode.active: true` armed. On every turn, state clearly in plain English what just finished, what is running, and why anything is waiting.
2. **Right-sized compute & fanout scaling (anti-bottleneck + anti-bloat):**
   - **Multi-item / multi-hypothesis work (`3-8+` parallel workers, `--min-fanout 3`):** Never funnel `2+` disjoint modules, research angles, or uncertain coupled mechanisms through `1` catch-all subagent (`[SINGLE_SUBAGENT_COOK_BOTTLENECK]`). Fan out `3-8+` concurrent `emulated_antigravity` workers in a single turn.
   - **Tightly coupled single-slice or `<10`-file shared-pipeline work (`1` cohesive owner + `1` blind `L5` falsifier):** When files share one coupled dataset/pipeline (where data fixtures, rollups, alerts, UI, and docs must agree on identical numbers), do NOT shatter writes across `6-10` subagents; use parallel read-only scouts if helpful, keep `1` cohesive implementation owner (`adaptive_fanout_reason: "coupled_single_slice"`) or `K >= 3` full-slice isolated candidates so cross-file state never drifts, and follow with `1` independent `L5` falsifier.
   - **Unified single-worker steps:** `L1` immutable test-suite lock, `L3` single-file winner synthesis, single-file `remediation`, and `L5` blind skeptic stay `fanout == 1`.
3. **Exclusive `emulated_antigravity` lock & explicit `thought_level`:** Run every worker exclusively on `emulated_antigravity` (never `claudeAgent`, `codex`, `opencode`, `cursor`, or metered `antigravity`). Call `orchestrator_capabilities` once before the first `delegate_task`, set `target.options.thought_level` explicitly (`"low"` is silent default if omitted), and validate payloads via `python ~/.agents/skills/zerg/scripts/zerg_validate.py delegation <payloads.json> --cook-mode`:

| Model (`emulated_antigravity`) | Valid `thought_level` | Allowed T3 `role` | Assignment |
| --- | --- | --- | --- |
| `gemini-4-neon` / `gemini-4-hydrogen` | `low`, `medium`, `high`, `xhigh` | `design`, `implementation`, `review`, `test`, `general` | `"xhigh"` for architecture, tournament proposers, proofs, critics, synthesis, and `L5` skeptics. |
| `gemini-4-carbon` | `low`, `medium`, `high` (`xhigh` INVALID) | `implementation`, `test`, `review`, `design`, `general` | `"high"` for implementation, synthesis, integration tests, and remediation. Never pass `"xhigh"`. |
| `gemini-3.8-flash` / `gemini-3.5-flash` | `low`, `medium`, `high` | `research` ONLY | Read-only repo/web scouts (`"low"`/`"medium"`). Forbidden on coding, writing, synthesis, or `L5`. |

4. **Zero-shot `L0` prior-art grounding & smart tool pairing:** On substantive zero-shot prompts lacking rich context/examples (`"context_mode": "zero_shot_grounded"`), fan out parallel `L0` scouts (`search_web`, `agent-reach`, `deep-research`, workspace search) **before `L1`** to save prior art, reference images, papers, and precedents to disk (`prior_art_refs` in `goal.json`). Inventory native tools, MCPs, and `<skills>` upfront, pairing only skills that genuinely fit (such as `impeccable` on UI, `webapp-testing` on browser checks, `agent-reach` on blocked URLs, or `pdf`/`docx`/`pptx`/`xlsx` on office files) while never forcing unneeded skills.
5. **Default whole-project scope (`"scope_mode": "whole_project"`):** Unless user-bounded (`"scope_mode": "user_bounded"` + `"user_scope_boundary"`), audit and upgrade every project dimension across parallel workers (`project_dimensions_audited`): web (perf, design, responsive UX, WCAG contrast, error state, `0` console errors), games/3D (loop, live-mounted `1:1` models with zero Z-fighting, controls, HUD, audio, non-crushed lighting), code/data (invariants, concurrency, security, unbiased metrics, tests), and docs/specs (math, citations, programmatic table parity, plain prose).

## 2. Topologies, `max_depth: 2` recursion & core invariants

| Topology | When to choose | Execution flow |
| --- | --- | --- |
| **`dag_swarm`** | Multi-file features, refactors, apps (`2+` disjoint write sets per level). | `L1` contracts -> `L2` `3-8+` disjoint builders -> `L3` barrel (`__init__.py`/`index.ts`)/wiring -> `L4` integration tests -> `L5` orphan + deliverable falsification. |
| **`tournament`** | Coupled single-file bottlenecks, hard algorithms/NP-hard heuristics, proofs, UI redesigns. | `L1` locks `immutable_harness_files` -> `L2` (`isolated_candidates: true`) runs `K >= 3` isolated `worktree`/`branch` proposers -> `L3` scores & cross-pollinates best mechanisms -> `L5` falsifies. |
| **`synthesis_studio`** | Non-coding memos, specs, research, math/strategy docs (zero `git init` or fake linters). | `L0` scouts -> `L1` rubric + math/voice checks -> `L2` `K >= 3` lens proposers -> `L3` critics -> `L4` synthesis + programmatic table generation -> `L5` falsification + prose check. |

- **Opt-in `max_depth: 2` recursion:** Leaf tasks (`max_depth: 1` or `depth == 2`) spawn zero subagents. Enable `"max_depth": 2` only when a `Depth 1` slice exceeds ~`4,000` exploration tokens across `2+` internal sub-files: (a) `W(child) subseteq W(parent)`, (b) disjoint sibling writes per `sublevel`, (c) shared `Depth 1` worktree (`isolation: "shared"` / `Workspace: "share"`, zero nested worktrees), (d) zero `Depth 3` spawns, and (e) `L5` skeptics and `tournament` proposers stay strictly at `Depth 1`.
- **Ownership, dirty-tree staging & chunked I/O:** Use literal paths in `files.create`/`files.modify` (wildcards allowed only in `files.read`), validate graphs via `zerg_validate.py graph <task-graph.json>`, protect dirty parent trees via `zerg_validate.py worktree-plan` isolated staging worktrees, keep briefs `<4,000` tokens, write `>20 KB` files in chunks (`Append: true`), and relay `>2 KB` subagent reports via scratch paths + `<1,200`-char `send_message` summaries (inspecting `transcript.jsonl` if a child goes `U+200B` idle). See [references/templates.md](references/templates.md) and [references/hooks-and-guardrails.md](references/hooks-and-guardrails.md).

| Runtime context | Dispatch tool | Required configuration |
| --- | --- | --- |
| Parent NOT on `emulated_antigravity` | T3 `delegate_task` | `providerInstanceId: "emulated_antigravity"`, explicit `thought_level`, valid T3 `role`, `mode: "async"`, `isolation: "worktree"` for `Depth 1` writers (`"shared"` for scouts/`Depth 2`/`L5`). |
| Parent IS on `emulated_antigravity` | `invoke_subagent` / `delegate_task` / `run_workflow` | `TypeName: "research"` (`Model: "flash"`) for scouts ONLY; `TypeName: "self"` (`Model: "inherit"`/`"pro"`, `Workspace: "branch"` or `"share"`) for builders, proposers, critics, and `L5`. Use `swarm` ONLY when `/swarm` was explicitly invoked. |

## 3. Deliverable-only `L5` falsification, programmatic parity & anti-spin exhaustion

1. **Programmatic code-to-table & inequality binding (zero manual copy drift):** Never hand-type computed metrics into Markdown summary tables or mix secondary counts into metric cells. Generate summary tables directly from executed Python/code dicts or verify 1-for-1 cell and `<`/`>` inequality parity via `cook_audit.py check-table-parity <deliverable.md> <metrics.json>`.
2. **Deliverable-only `L5` active falsification & clean-room overlay check (forbid meta-script traps):** Dispatch one blind `Depth 1` read-only `emulated_antigravity` `L5` skeptic (`neon`/`hydrogen` `xhigh` or `carbon` `high`, zero persona roleplay) to test **only the shipped deliverable** via `>= 3` runnable checks: (a) unseen boundary/adversarial inputs (`bool`-as-`int`, sign/zero/overflow, causal/lookahead invariants), (b) clean-room extraction of emitted code/file blocks from the final deliverable onto a **fresh untouched copy** of baseline inputs (verifying zero duplicate file headers from `Append` retries, running `python -I -B`, programmatic WCAG `>= 4.5:1` relative-luminance contrast, and `check-table-parity`), and (c) `zerg_validate.py orphans` (auto-passing standalone 1-file deliverables), `cook_audit.py fixture-integrity`, and `cook_audit.py check-prose`. If a scratch probe script itself has a bug while the deliverable satisfies the contract, fix or discard the probe; never trap the builder in false-alarm loops.
3. **Anti-spin quality exhaustion (`remaining_credible_improvements == []`):** Re-enter a targeted `L2 -> L3 -> L5` wave ONLY when `L5` finds a **concrete defect or measurable quality gain in the shipped deliverable**. The instant a verified pass reaches `unresolved_defects == 0` and `0` concrete deliverable improvements (`remaining_credible_improvements == []`), **stop immediately** instead of inventing synthetic meta-tests or rewriting `goal.json` endlessly.

## 4. Sticky Cook Mode, kickoff banner, inheritance & T3 broadcasts

When `zerg mega cook mode`, `full zerg epic mode`, `epic mode`, `full cook`, `full cook mode`, `mega cook`, `cook mode`, `insane mode`, `full insane mode`, `beast mode`, `full beast mode`, `zerg crazy mode`, or `god mode` is active:

1. **Co-skill & kickoff banner:** Enforce `~/.agents/skills/relentless-goal/SKILL.md`. On mode kickoff, emit this exact spaced 3-heading banner first, then write **all** chat prose, code, briefs, and deliverables in **normal case** (`cook_audit.py check-banner` / `--optional-banner`; never all caps):
   ```markdown
   # Initializing ZERG MEGA COOK Mode.

   ## `Status : ENABLED`

   # 👹👹👹
   ```
2. **Sticky latch:** Keep `cook_mode.active: true` across turns until the user explicitly disables Cook Mode. Update `goal.json` only at real phase transitions (`L1` lock, wave launch/harvest, final `L5` stop-gate), never on every minor step.
3. **Exact-path `SKILL.md` inheritance:** Every `Depth 1` and `Depth 2` brief MUST include `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` and instruct the subagent to `read_file` both `<exact-skills-root>/zerg/SKILL.md` and `<exact-skills-root>/relentless-goal/SKILL.md` directly before starting (`zerg_validate.py delegation --cook-mode`). Bypass `brainstorming`, `/zerg plan`, and `using-git-worktrees` pauses; override `ponytail` test-skipping while keeping stdlib-first discipline.
4. **T3 skill-sync broadcast & reload:** After syncing major edits to `zerg`, `relentless-goal`, or shared skills, call `t3_thread_list(allProjects: true)` and `t3_thread_send` every active chat to re-read `SKILL.md` on disk; receiving threads verify `USER.md` + `~/.agents/skills/` and honor reload/Cook latches immediately. Issue async wave dispatches in one turn and yield for reactive wakeup (never `sleep` or poll).

## Red flags - stop and correct immediately

- Spending `>1` turn or spawning subagents on a `"non_critical"` user question/chart/status ask, going silent without upfront status updates, or looping `exhaustion_audit` on scratch-script false alarms once the deliverable has `0` real defects.
- Hand-copying numbers into Markdown tables without programmatic `check-table-parity` verification, trusting unrendered UI/3D telemetry without PNG inspection, or skipping clean-room `python -I -B` extraction of fenced deliverable code.
- Missing `emulated_antigravity`, explicit valid `thought_level`, `--min-fanout 3` on multi-item waves (`[SINGLE_SUBAGENT_COOK_BOTTLENECK]`), exact-path `SKILL.md` inheritance reads, `L0` prior-art persistence on substantive zero-shot prompts, or `t3_thread_send` broadcasts after major skill edits.
