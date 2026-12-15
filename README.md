# skill-pack

I use this to set up a fresh agent with the skills I reach for regularly. I figured it might be useful to share, so here it is.

Each of the 63 folders in `skills/` is one skill with a `SKILL.md`.

## Install

### Easiest: let your agent do it

Paste this into Claude Code, Codex, Antigravity or OpenCode:

```
Install the skills from https://github.com/lflowers01/skill-pack. Follow the "Instructions for agents" section in its README.
```

### Instructions for agents

If a user asked you to install this skill pack, do this:

1. Clone the public repo into a temporary folder: `git clone --depth 1 https://github.com/lflowers01/skill-pack`
2. Pick the skills folder for the agent you are running in:
   - Claude Code: `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`)
   - Codex: `~/.codex/skills/`
   - Google Antigravity: `~/.gemini/config/skills/` (shared by the Antigravity IDE, app and CLI; older versions read `~/.gemini/antigravity/skills/`, so if the skills don't show up, copy them there too)
   - OpenCode: `~/.config/opencode/skills/` (Windows: `%USERPROFILE%\.config\opencode\skills\`)
   `~` means the user's home folder (Windows: `%USERPROFILE%`). Create the folder if it does not exist. If you are not sure which agent you are, ask the user.
3. Copy every folder inside the repo's `skills/` folder into that skills folder, so each skill ends up as `<skills folder>/<skill-name>/SKILL.md`. Copy the folders themselves, not the `skills/` folder around them.
4. If a skill with the same name is already installed, ask the user before replacing it.
5. Delete the temporary clone.
6. Tell the user which skills were installed, and that they need to restart the agent (or start a new session) to load them.
7. `reverse-engineer-anything` only works once the REA MCP server is installed. Mention that, but do not install it unless the user asks. If they ask, follow "Full reverse-engineer-anything setup" below.

To update later, run the same steps again. The newest version is always at https://github.com/lflowers01/skill-pack.

### By hand

**Claude Code:** copy the folders you want into your skills folder.

```
git clone https://github.com/lflowers01/skill-pack
cp -r skill-pack/skills/* ~/.claude/skills/
```

On Windows that folder is `C:\Users\<you>\.claude\skills`. Restart Claude Code, then type `/` to see them, or just ask for the task and the matching skill loads on its own.

**Other agents:** same thing, different folder:

| Agent | Skills folder |
|---|---|
| Codex | `~/.codex/skills/` |
| Google Antigravity | `~/.gemini/config/skills/` (older versions: `~/.gemini/antigravity/skills/`) |
| OpenCode | `~/.config/opencode/skills/` |

To use the skills in just one project instead, copy them into `.agents/skills/` (Antigravity) or `.opencode/skills/` (OpenCode) inside that project. In Antigravity, open **Customizations** in the agent side panel to check they loaded. OpenCode also reads `~/.claude/skills/`, so if you already installed them for Claude Code you're done.

Superpowers and Ponytail are also published as Claude Code plugins, which stay up to date on their own:

```
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

### Full reverse-engineer-anything setup

The skill in this pack is just the instructions. The tools it drives come from REA ([morluto/rea](https://github.com/morluto/rea), [rea.tools](https://rea.tools/)). Only download REA from those two places or the [rea-agents](https://www.npmjs.com/package/rea-agents) npm package; look-alike copies exist.

1. Install [Node.js](https://nodejs.org/) (it includes npm).
2. Open a terminal in a normal folder, **not** inside a project you plan to take apart, and run:
   ```
   npx rea-agents setup
   ```
3. Pick your agent (Claude Code, Codex, Antigravity, OpenCode and others are on the list), read the plan it shows, and approve it. Setup backs up your config, connects the REA MCP server, and installs the newest version of this skill.
4. Restart the agent. Check it worked by asking: "Is REA connected? List its tools."
5. Optional, for native apps (`.exe`, `.dll`, Mac apps, firmware): REA needs an analysis engine. It can use Ghidra (free), Hopper, IDA, or Kuna if you have one, and setup can offer to install Hopper. JavaScript, Electron and website analysis need no engine.

Try it: "Understand how search works in the Notes app, show me the evidence, and build a similar feature for my project."

To update later: `npx rea-agents@latest setup`, then restart the agent. More help: [installation guide](https://github.com/morluto/rea/blob/main/docs/getting-started/installation.md).

Agents: run `npx rea-agents setup` only with the user's go-ahead, and let the user review and approve its plan themselves.

## What's inside

Each skill name opens the copy included here. The source column links to the upstream skill where known.

### Coding workflow (Superpowers)
| Skill | Use it for | Source |
|---|---|---|
| [`using-superpowers`](skills/using-superpowers/SKILL.md) | Teaches the agent to check for a skill before every task | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/using-superpowers) |
| [`brainstorming`](skills/brainstorming/SKILL.md) | Turn an idea into a design before writing code | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/brainstorming) |
| [`writing-plans`](skills/writing-plans/SKILL.md) | Break a design into a step-by-step plan | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/writing-plans) |
| [`executing-plans`](skills/executing-plans/SKILL.md) | Work through a plan yourself, step by step | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/executing-plans) |
| [`subagent-driven-development`](skills/subagent-driven-development/SKILL.md) | Hand plan steps to subagents and review each one | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/subagent-driven-development) |
| [`dispatching-parallel-agents`](skills/dispatching-parallel-agents/SKILL.md) | Run independent tasks at the same time | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/dispatching-parallel-agents) |
| [`test-driven-development`](skills/test-driven-development/SKILL.md) | Write the failing test first, then the code | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/test-driven-development) |
| [`systematic-debugging`](skills/systematic-debugging/SKILL.md) | Find the root cause before fixing a bug | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging) |
| [`verification-before-completion`](skills/verification-before-completion/SKILL.md) | Run the checks before saying "done" | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/verification-before-completion) |
| [`requesting-code-review`](skills/requesting-code-review/SKILL.md) | Ask for a review with enough context for a reviewer | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/requesting-code-review) |
| [`receiving-code-review`](skills/receiving-code-review/SKILL.md) | Evaluate feedback before acting on it | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/receiving-code-review) |
| [`using-git-worktrees`](skills/using-git-worktrees/SKILL.md) | Isolated branches for feature work | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/using-git-worktrees) |
| [`finishing-a-development-branch`](skills/finishing-a-development-branch/SKILL.md) | Merge, PR, or clean up when the work is done | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/finishing-a-development-branch) |
| [`writing-skills`](skills/writing-skills/SKILL.md) | Write and test your own skills | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/writing-skills) |
| [`diagnosing-superpowers`](skills/diagnosing-superpowers/SKILL.md) | Figure out why a session went off the rails | [Jesse Vincent · Superpowers](https://github.com/obra/superpowers/tree/main/skills/diagnosing-superpowers) |

### Keep code simple (Ponytail)
| Skill | Use it for | Source |
|---|---|---|
| [`ponytail`](skills/ponytail/SKILL.md) | The simplest solution that works: no extra abstractions or dependencies | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail) |
| [`ponytail-review`](skills/ponytail-review/SKILL.md) | Review a change for correctness and unnecessary complexity | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-review) |
| [`ponytail-audit`](skills/ponytail-audit/SKILL.md) | Audit a whole repository for problems and simplification opportunities | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-audit) |
| [`ponytail-debt`](skills/ponytail-debt/SKILL.md) | List shortcuts recorded in the code | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-debt) |
| [`ponytail-gain`](skills/ponytail-gain/SKILL.md) | See Ponytail’s benchmark results | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-gain) |
| [`ponytail-help`](skills/ponytail-help/SKILL.md) | See the available Ponytail commands and modes | [Dietrich Gebert · Ponytail](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-help) |

### Design and frontend
| Skill | Use it for | Source |
|---|---|---|
| [`impeccable`](skills/impeccable/SKILL.md) | Design, critique, audit and polish any UI | [Paul Bakaus](https://github.com/pbakaus/impeccable/tree/main/plugin/skills/impeccable) |
| [`frontend-design`](skills/frontend-design/SKILL.md) | A distinctive look instead of a generic template | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/frontend-design) |
| [`better-ui`](skills/better-ui/SKILL.md) | Exact values for radius, shadows, icons and motion | [Jakub Krehel](https://github.com/jakubkrehel/skills/tree/main/skills/better-ui) |
| [`animate`](skills/animate/SKILL.md) | Build an animation that feels right | [Emil Kowalski](https://github.com/emilkowalski/skills/tree/main/skills/animate) |
| [`design-hillclimb`](skills/design-hillclimb/SKILL.md) | Screenshot, grade and improve a UI in measured rounds | Adapted and built by Lucas Flowers · Uses [Impeccable](https://github.com/pbakaus/impeccable) |
| [`webapp-testing`](skills/webapp-testing/SKILL.md) | Test a local web app with Playwright | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) |

### Study, writing and planning
| Skill | Use it for | Source |
|---|---|---|
| [`interactive-math-tutor`](skills/interactive-math-tutor/SKILL.md) | Step-by-step tutoring in any subject, practice on paper, mock exams, tracking weak spots | Built by Lucas Flowers · [Related version in Study Skills](https://github.com/lflowers01/study-skills/tree/main/skills/interactive-math-tutor) |
| [`ste`](skills/ste/SKILL.md) | Rewrite a confusing explanation in clear, plain technical English | [spheritual/yeschef](https://github.com/spheritual/yeschef/tree/main/.claude/skills/ste) |
| [`doc-coauthoring`](skills/doc-coauthoring/SKILL.md) | Write specs, proposals and docs together, section by section | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring) |
| [`interview`](skills/interview/SKILL.md) | Get interviewed in depth to turn an idea into a detailed spec | [Matching version in 23jmo/jmo-skills](https://github.com/23jmo/jmo-skills/tree/main/skills/interview) · [Thariq’s earlier prompt](https://x.com/trq212/status/2005315279455142243) |
| [`relentless-goal`](skills/relentless-goal/SKILL.md) | Automatically use for substantial work that needs verification; go deeper on 100× requests or when evidence points to a meaningful gain | Built by Lucas Flowers |
| [`zerg`](skills/zerg/SKILL.md) | Coordinate parallel subagent waves, candidate tournaments and blind verification passes | Built by Lucas Flowers |
| [`deep-research`](skills/deep-research/SKILL.md) | Run multi-source research across parallel investigators and synthesize a cited report | [Anthropic](https://github.com/anthropics/skills) |

### Review, verification and prompt tools (pstack)
| Skill | Use it for | Source |
|---|---|---|
| [`sharpen`](skills/sharpen/SKILL.md) | Deepen a prompt before running it without expanding scope | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/sharpen) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`reframe`](skills/reframe/SKILL.md) | Find the expert terms and neighboring-field analogies for an unnamed problem | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`how`](skills/how/SKILL.md) | Walk through how a subsystem works and where new code belongs | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/how) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`why`](skills/why/SKILL.md) | Look up design rationale and past tradeoffs from git history and PRs | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/why) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`teach`](skills/teach/SKILL.md) | Explain a change or subsystem plainly by combining `how` and `why` | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/teach) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`ketchup`](skills/ketchup/SKILL.md) | Catch up on what changed in a chat since your last message and list open decisions | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/ketchup) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`architect`](skills/architect/SKILL.md) | Sketch types, signatures and module boundaries before writing code | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/architect) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`typescript-best-practices`](skills/typescript-best-practices/SKILL.md) | TypeScript rules for `.ts` and `.tsx`: discriminated unions, branded primitives, boundary schemas, `satisfies` and verified guards | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/typescript-best-practices) |
| [`principle-type-system-discipline`](skills/principle-type-system-discipline/SKILL.md) | Make illegal states unrepresentable, brand semantic primitives, parse external inputs at boundaries and derive types from schemas | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-type-system-discipline) |
| [`principle-boundary-discipline`](skills/principle-boundary-discipline/SKILL.md) | Parse and validate external data once at system boundaries and keep business logic in pure functions | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-boundary-discipline) |
| [`figure-it-out`](skills/figure-it-out/SKILL.md) | Build an auditable hypothesis-driven playbook for large or cross-cutting work | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/figure-it-out) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`blast-radius`](skills/blast-radius/SKILL.md) | Trace what a change could break beyond the diff and prove the safety claim by running code | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/blast-radius) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`benchmark-checklist`](skills/benchmark-checklist/SKILL.md) | Audit a performance measurement against 7 checks before reporting or acting on it | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/benchmark-checklist) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`interrogate`](skills/interrogate/SKILL.md) | Run adversarial review where only findings backed by a runnable check survive | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/interrogate) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`create-verification-skill`](skills/create-verification-skill/SKILL.md) | Generate a repo-local skill that drives and verifies your app the way a user does | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`maintain-verification-skill`](skills/maintain-verification-skill/SKILL.md) | Keep a repo's verification skill and feature map honest against current source and a live run | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/maintain-verification-skill) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`create-formal-verification-skill`](skills/create-formal-verification-skill/SKILL.md) | Generate a repo-local formal verification skill (TLA+, SMT or proof assistant) for high-risk invariants | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/create-formal-verification-skill) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`maintain-formal-verification-skill`](skills/maintain-formal-verification-skill/SKILL.md) | Update a repo's formal verification models after code changes and separate model drift from code bugs | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/maintain-formal-verification-skill) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`statechart`](skills/statechart/SKILL.md) | Model-check TLA+ specs with TLC or audit Lean 4 proofs and render Mermaid diagrams | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/statechart) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`unslop`](skills/unslop/SKILL.md) | Strip AI writing tells from prose | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`deslop`](skills/deslop/SKILL.md) | Remove AI-generated code clutter and clean up code style | [Cursor · cursor-team-kit](https://github.com/cursor/plugins) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`no-comments`](skills/no-comments/SKILL.md) | Run a read-only comment audit (`references/comment-sicko.md`), fix workarounds and encode constraints | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`reflect`](skills/reflect/SKILL.md) | Mine the current session transcript for durable lessons and propose skill edits | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/reflect) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`correct`](skills/correct/SKILL.md) | Turn repeated agent mistakes into architectural, type, lint or test checks | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`no-prose`](skills/no-prose/SKILL.md) | Audit agent-facing markdown, replace enforceable rules with checks and prune weak prose | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |
| [`show-me-your-work`](skills/show-me-your-work/SKILL.md) | Keep an append-only TSV decision trail with cross-platform logging (`scripts/log.py` and `scripts/log.sh`) | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/show-me-your-work) · [pstack-claude](https://github.com/michael-denyer/pstack-claude) |

### Build your own tools
| Skill | Use it for | Source |
|---|---|---|
| [`skill-creator`](skills/skill-creator/SKILL.md) | Create, test and improve skills | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/skill-creator) |
| [`mcp-builder`](skills/mcp-builder/SKILL.md) | Build an MCP server that connects an agent to an API | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) |
| [`reverse-engineer-anything`](skills/reverse-engineer-anything/SKILL.md) | Take apart apps, binaries, firmware and web pages to see how they work. Needs the [REA](https://github.com/morluto/rea) MCP server installed first | [REA](https://github.com/morluto/rea/tree/main/.agents/skills/reverse-engineer-anything) |

## Credits and licenses

Thanks to the authors and maintainers credited above. Bundled license notices are linked here for convenience. See the source repository for any additional terms or attribution.

- [Superpowers MIT notice](licenses/superpowers-MIT.txt)
- [Ponytail MIT notice](licenses/ponytail-MIT.txt)
- [pstack MIT notice](licenses/pstack-MIT.txt)
- [cursor-team-kit MIT notice](licenses/cursor-team-kit-MIT.txt)
- MIT notices for [animate](skills/animate/LICENSE) and [better-ui](skills/better-ui/LICENSE)
- Apache 2.0 notices for [frontend-design](skills/frontend-design/LICENSE.txt), [skill-creator](skills/skill-creator/LICENSE.txt), [mcp-builder](skills/mcp-builder/LICENSE.txt), and [webapp-testing](skills/webapp-testing/LICENSE.txt)
- Upstream license files for [Impeccable](https://github.com/pbakaus/impeccable/blob/main/LICENSE), [REA](https://github.com/morluto/rea/blob/main/LICENSE), [yeschef](https://github.com/spheritual/yeschef/blob/main/LICENSE), and [jmo-skills](https://github.com/23jmo/jmo-skills/blob/main/LICENSE)
