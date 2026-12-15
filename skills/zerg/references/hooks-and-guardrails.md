# Optional Antigravity Hooks & Runtime Guardrails

When running Zerg Mega Cook / Full Cook / Epic / Insane / Beast / God Mode sessions in Antigravity or T3 Code, pair `~/.agents/skills/zerg/scripts/zerg_validate.py` and `~/.agents/skills/relentless-goal/scripts/cook_audit.py` with Antigravity `hooks.json` so `emulated_antigravity` provider locks, optimal `3-8+` wave fanout, sticky Cook Mode persistence, Cross-Thread T3 Skill Broadcasts (`t3_thread_list(allProjects: true)` -> `t3_thread_send`), `max_depth: 2` boundaries, ruthless `L5` triple-checks, and iterative quality-exhaustion gates hold deterministically.

## 1. `Stop` hook: block Round-1 premature exits & enforce sticky Never-Off Zerg Cook Mode

1. **Iterative quality-exhaustion & `L5` active-falsification gate:** When `work/goals/active/goal.json` exists and `status` is `active`, a `Stop` hook blocks `NO_TOOL_CALL` termination unless the goal is waiting on a live handle in `active_operations`, paused on a verified external gate, or `complete` with every criterion `proven`, an execution-backed `Depth 1` `L5` skeptic pass (`>= 3` triple-check probes in `executed_commands`, `unresolved_defects == 0`), and `remaining_credible_improvements == []` (forcing targeted `L2 -> L3 -> L5` refinement waves past Round 1 whenever concrete upgrades remain).
2. **Sticky Never-Off Zerg Cook Mode, Zero-Shot `L0` Grounding & T3 Cross-Thread Skill Broadcast latch:** Finishing a deliverable, wave, or user turn NEVER clears Zerg Cook Mode. Persist `cook_mode.active: true` across every subsequent prompt until the user explicitly commands disabling, turning off, or exiting Zerg Cook Mode, keep coordinator chat prose in normal case (never all caps; validate kickoff banners with `cook_audit.py check-banner` and follow-up turns with `check-banner --optional-banner`), and on substantive zero-shot / low-context prompts run `L0` prior-art, reference-image, and paper scouting saved to disk before `L1`. Whenever `zerg`, `relentless-goal`, or any shared skill is modified and synced, enumerate every chat via `t3_thread_list(allProjects: true)` and broadcast a reload notice via `t3_thread_send`; any T3 thread receiving that notice MUST verify `USER.md` and `~/.agents/skills/` on disk and honor it immediately.
3. **Non-critical task fast-path (`"task_criticality": "non_critical"`):** When the agent classifies a turn as non-critical (communicating information to the user, answering status/clarification questions, rendering quick previews of existing numbers, or simple toggles), respond inline in `1-3` concise sentences without spawning subagents or running `L5`/`exhaustion_audit` loops while keeping `cook_mode.active: true` armed for critical deliverables.

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python ~/.agents/skills/relentless-goal/scripts/cook_audit.py stop-gate work/goals/active/goal.json --require-complete --require-cook-mode || echo '{\"decision\":\"continue\",\"reason\":\"Unproven criteria, non-empty remaining_credible_improvements, or missing execution-backed Depth 1 L5 triple-check skeptic pass in goal.json.\"}'"
          }
        ]
      }
    ]
  }
}
```

## 2. `PreToolUse` hook: enforce `emulated_antigravity`, `--min-fanout`, `--cook-mode`, and `max_depth: 2` bounds

Attach `PreToolUse` guards to shell and delegation calls so runtime invariants hold across both `Depth 1` and `Depth 2` workers:

1. **No polling loops:** Reject `sleep` / `Start-Sleep` timer polling commands in favor of reactive wakeups.
2. **Provider, model, role, fanout & direct `SKILL.md` inheritance check:** Run `python ~/.agents/skills/zerg/scripts/zerg_validate.py delegation <payload.json> --cook-mode` (adding `--min-fanout 3` on multi-item, `tournament` `L2`, and `synthesis_studio` `L2` waves to block `[SINGLE_SUBAGENT_COOK_BOTTLENECK]`) to verify `providerInstanceId == "emulated_antigravity"`, explicit valid per-model `options.thought_level` (`neon`/`hydrogen` `xhigh`, `carbon` `high`, `flash` `low`/`medium` strictly for `role: "research"`), T3 `role` strictly in `{"implementation", "research", "review", "design", "test", "general"}`, and `## INHERITED MODE: FULL ZERG COOK MODE (ACTIVE)` plus direct `read_file` instructions with exact resolved `zerg/SKILL.md` and `relentless-goal/SKILL.md` file paths on every `Depth 1` and `Depth 2` child.
3. **Capability-attenuated `max_depth: 2` guardrails:**
   - Reject any subagent spawn from a `depth == 2` leaf worker (zero `Depth 3` spawns) or from any leaf task when `max_depth == 1`.
   - Reject nested `git worktree add` inside an existing worker worktree (`Depth 2` leaves MUST share the `Depth 1` worktree via `isolation: "shared"` / `Workspace: "share"`).
   - Verify `W(child) subseteq W(parent)` (case-folded repo-relative paths), pairwise-disjoint sibling writes per `sublevel`, and `Depth 1`-only execution for `L5` skeptics and `isolated_candidates: true` tournament proposers.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "delegate_task",
        "hooks": [
          {
            "type": "command",
            "command": "python ~/.agents/skills/zerg/scripts/zerg_validate.py delegation $TOOL_INPUT_FILE --cook-mode"
          }
        ]
      }
    ]
  }
}
```

## 3. First-principles invariant, visual/runtime & anti-leakage guardrails (`L5`)

- **First-principles invariant & boundary checks:** Require explicit invariant assertions and executable boundary probes (empty, singleton, max-capacity, overflow, clock-skew, malformed inputs) before accepting `L5`.
- **Visual/runtime & anti-leakage checks:** Reject unit-mock-only or DOM-only claims on UI, chart, or web deliverables; capture and inspect rendered screenshots/contrast metrics to catch dark-on-dark unreadable text, clipped containers, or blank canvases, and run `cook_audit.py fixture-integrity` (`<20%` duplicate lines, `>=200` non-empty lines) plus `cook_audit.py check-prose --forbid <local-username>`.

## 4. Artifact-pointer relay & idle (`U+200B`) recovery guardrail

- **2 KB Artifact-Pointer Relay:** Single-line JSON `send_message` calls break easily when stuffed with multi-kilobyte markdown or nested quotes. Whenever a `Depth 1` or `Depth 2` report exceeds ~2 KB or contains code blocks/heavy quotes, write the full report to `<artifactDir>/scratch/zerg/<feature>/<task-id>/report.md` and send only a `<1,200`-char summary plus the absolute `report.md` path in `send_message`.
- **Idle (`U+200B`) recovery before re-dispatch:** If a `Depth 1` or `Depth 2` child goes idle (or emits only `U+200B`) without calling `send_message`, always inspect `<appDataDir>/brain/<child-conversation-id>/.system_generated/logs/transcript.jsonl` and `<artifactDir>/scratch/zerg/<feature>/<task-id>/report.md` first to recover completed work or diagnose the exact failure before re-running.
