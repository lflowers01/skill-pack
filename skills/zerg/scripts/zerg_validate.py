#!/usr/bin/env python3
"""Deterministic validation CLI for the upgraded ZERG skill.

Pure Python 3.10+ standard library implementation with zero external packages.
Subcommands:
  - graph <task_graph.json>
  - delegation <payloads.json>
  - orphans --root <dir> --src <subdir> [--entry <relpath> ...]
  - worktree-plan --repo <dir> --feature <slug>
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from typing import Any

ALLOWED_TOPOLOGIES = frozenset({"dag_swarm", "tournament", "synthesis_studio"})
ALLOWED_THOUGHT_LEVELS = frozenset({"low", "medium", "high", "xhigh"})
ALLOWED_EMULATED_MODELS = frozenset(
    {
        "gemini-4-neon",
        "gemini-4-carbon",
        "gemini-4-hydrogen",
        "gemini-4-argon",
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-auto",
    }
)
ALLOWED_T3_ROLES = frozenset(
    {"implementation", "research", "review", "design", "test", "general"}
)
XHIGH_COMPATIBLE_MODELS = frozenset({"gemini-4-neon", "gemini-4-hydrogen"})
QUALITY_STRICT_ROLES = frozenset({"implementation", "review", "design", "test", "general"})
FORBIDDEN_PROVIDERS = frozenset(
    {"claudeAgent", "codex", "opencode", "antigravity", "cursor"}
)
MAX_WORKER_CONTEXT_TOKENS = 4000

WILDCARD_GLOB_RE = re.compile(r"\*|\?|\[[^\]]*\]")
BARE_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9_-]+$")
FILE_EXT_RE = re.compile(r"\.[A-Za-z0-9]{1,8}$")
CONCRETE_EXT_TOKEN_RE = re.compile(r"[A-Za-z0-9]\.[A-Za-z0-9]{1,8}$")
ENV_ASSIGN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PlaceholderTokens = frozenset(
    {
        "todo",
        "tbd",
        "n/a",
        "na",
        "none",
        "null",
        "false",
        "true",
        "pending",
        ":",
        "/bin/true",
        "/usr/bin/true",
    }
)
PLACEHOLDER_PREFIX_RE = re.compile(
    r"^(?:todo|tbd|fixme|n/a|pending)\b", re.IGNORECASE
)
KNOWN_COMMAND_RUNNERS = frozenset(
    {
        "python",
        "python3",
        "py",
        "pytest",
        "uv",
        "poetry",
        "pdm",
        "pipenv",
        "tox",
        "nox",
        "npm",
        "npx",
        "pnpm",
        "yarn",
        "bun",
        "deno",
        "node",
        "vitest",
        "jest",
        "mocha",
        "ava",
        "playwright",
        "cypress",
        "cargo",
        "go",
        "dotnet",
        "mvn",
        "gradle",
        "ctest",
        "cmake",
        "make",
        "just",
        "bazel",
        "buck2",
        "zig",
        "swift",
        "rspec",
        "bundle",
        "rake",
        "phpunit",
        "mix",
        "elixir",
        "bash",
        "sh",
        "zsh",
        "pwsh",
        "powershell",
    }
)

L5_MARKER_PATTERN = re.compile(
    r"\b(wiring|orphan|orphans|skeptic|auditor|audit|l5)\b"
    r"|quality[-_]wiring|quality[-_]gate|final[-_]gate",
    re.IGNORECASE,
)
FOUNDATION_STAGE_RE = re.compile(
    r"^(?:foundation|contracts?|scaffold(?:ing)?|harness[-_ ]?lock|setup|init|recon|discovery)$",
    re.IGNORECASE,
)
PROPOSER_SUBSTR_RE = re.compile(r"proposer", re.IGNORECASE)
NON_PROPOSER_STAGE_RE = re.compile(
    r"\b(?:critic|critique|synthesi(?:s|ze|zer)|skeptic|wiring|orphan|rubric|foundation|scout)\b",
    re.IGNORECASE,
)
EXEMPT_REMEDIATION_RE = re.compile(
    r"\b(?:remediat(?:e|ion|or)|hotfix|gate[-_ ]?fix)\b",
    re.IGNORECASE,
)
EXEMPT_SYNTHESIS_RE = re.compile(
    r"\b(?:winner[-_ ]?synthesi(?:s|ze|zer)|master[-_ ]?synthesi(?:s|ze|zer)|"
    r"l[34][-_ ]?synthesi(?:s|ze|zer)|synthesi(?:s|ze|zer))\b",
    re.IGNORECASE,
)
EXEMPT_L5_SKEPTIC_RE = re.compile(
    r"\b(?:l5[-_ ]?(?:blind[-_ ]?)?(?:skeptic|wiring|audit(?:or)?|verif(?:ication|ier)?)|"
    r"blind[-_ ]?skeptic|skeptic(?:[-_ ]?audit(?:or)?)?|quality[-_ ]?wiring|"
    r"quality[-_ ]?gate|final[-_ ]?gate)\b",
    re.IGNORECASE,
)
NON_EXEMPT_ZERG_PHASE_RE = re.compile(
    r"^(?:implementation|core|foundation|proposer|proposers|candidate|candidates|"
    r"scout|scouts|research|backlog|feature|build|worker|general)$",
    re.IGNORECASE,
)
PROMPT_ROLE_HEADER_RE = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\*\*|__)?(?:zerg[_\s-]*)?(?:task[_\s-]*|subagent[_\s-]*|wave[_\s-]*)?"
    r"(?:role|phase|task[_\s-]*type|assignment)(?:\*\*|__)?\s*:\s*(.+?)\s*$",
    re.IGNORECASE,
)
PROMPT_YOU_ARE_RE = re.compile(
    r"^\s*you\s+are\s+(?:acting\s+as\s+)?(?:the\s+|a\s+|an\s+)?([^\n.;]{1,90})",
    re.IGNORECASE,
)

PY_EXTS = frozenset({".py"})
TS_JS_EXTS = frozenset({".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"})
LUA_EXTS = frozenset({".lua", ".luau"})
ALL_CODE_EXTS = PY_EXTS | TS_JS_EXTS | LUA_EXTS

IGNORED_WALK_DIRS = frozenset(
    {
        ".git",
        "__pycache__",
        "node_modules",
        ".venv",
        "venv",
        "env",
        "dist",
        "build",
        ".next",
        ".tox",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "coverage",
    }
)

NON_PROD_DIR_NAMES = frozenset(
    {
        "test",
        "tests",
        "__tests__",
        "spec",
        "specs",
        "bench",
        "benches",
        "benchmark",
        "benchmarks",
        "fixtures",
        "__mocks__",
    }
)

TS_PLACEHOLDER_RE = re.compile(r"__ZSTR_(\d+)__")
TS_FROM_RE = re.compile(r"""\bfrom\s*["']([^"']+)["']""")
TS_SIDE_EFFECT_IMPORT_RE = re.compile(r"""\bimport\s*["']([^"']+)["']""")
TS_DYNAMIC_IMPORT_RE = re.compile(r"""\bimport\s*\(\s*["']([^"']+)["']\s*\)""")
TS_REQUIRE_RE = re.compile(r"""\brequire\s*\(\s*["']([^"']+)["']\s*\)""")
LUA_PLACEHOLDER_RE = re.compile(r"__LSTR_(\d+)__")
LUA_STR_CALL_RE = re.compile(
    r'\b(?:require|dofile|loadfile)\s*(?:\(\s*)?"(__LSTR_\d+__)"'
)
LUA_CALL_OPEN_RE = re.compile(r"\brequire\s*\(")
ROBLOX_SERVICE_ROOTS = frozenset(
    {
        "replicatedstorage",
        "serverscriptservice",
        "serverstorage",
        "replicatedfirst",
        "starterplayer",
        "starterplayerscripts",
        "startercharacterscripts",
        "startergui",
        "starterpack",
        "workspace",
    }
)
PY_DYNAMIC_IMPORT_RE = re.compile(
    r"""\b(?:import_module|__import__)\s*\(\s*["'](\.+[A-Za-z0-9_.]*|[A-Za-z0-9_.]+)["']"""
)
PY_FALLBACK_IMPORT_RE = re.compile(
    r"^\s*(?:from\s+([A-Za-z0-9_.]+)\s+import|import\s+([A-Za-z0-9_.]+))",
    re.MULTILINE,
)
FEATURE_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
TS_REGEX_PRECEDERS = frozenset(
    {
        "",
        "(",
        ",",
        "=",
        ":",
        "[",
        "!",
        "&",
        "|",
        "?",
        "{",
        "}",
        ";",
        "+",
        "-",
        "~",
        "*",
        "%",
        "^",
        "<",
        ">",
        "return",
        "throw",
        "case",
        "typeof",
        "void",
        "delete",
        "in",
        "of",
        "instanceof",
        "new",
        "yield",
        "await",
    }
)


def is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def has_wildcard_glob(raw_path: str) -> bool:
    return bool(WILDCARD_GLOB_RE.search(raw_path))


def normalize_repo_path(raw_path: str) -> str:
    cleaned = raw_path.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    if not cleaned:
        return ""
    normed = posixpath.normpath(cleaned)
    if normed == ".":
        return ""
    return normed


def _compile_glob_regex(pat: str) -> re.Pattern[str]:
    out: list[str] = ["^"]
    i = 0
    n = len(pat)
    while i < n:
        if pat.startswith("/**/", i):
            out.append("(?:/.+)?/")
            i += 4
        elif i == 0 and pat.startswith("**/", i):
            out.append("(?:.+/)?")
            i += 3
        elif pat.startswith("/**", i) and i + 3 == n:
            out.append("(?:/.*)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        elif pat[i] == "[":
            j = i + 1
            if j < n and pat[j] in ("!", "^"):
                j += 1
            if j < n and pat[j] == "]":
                j += 1
            while j < n and pat[j] != "]":
                j += 1
            if j < n:
                stuff = pat[i + 1 : j].replace("\\", "\\\\")
                if stuff.startswith("!"):
                    stuff = "^" + stuff[1:]
                elif stuff.startswith("^"):
                    stuff = "\\" + stuff
                out.append(f"[{stuff}]")
                i = j + 1
            else:
                out.append(r"\[")
                i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    out.append("$")
    return re.compile("".join(out))


def matches_protected_pattern(norm_candidate: str, raw_patterns: list[str]) -> str | None:
    cand_fold = norm_candidate.lower()
    for raw_pat in raw_patterns:
        if not isinstance(raw_pat, str) or not raw_pat.strip():
            continue
        norm_pat = normalize_repo_path(raw_pat)
        if not norm_pat:
            continue
        pat_fold = norm_pat.lower()
        if has_wildcard_glob(raw_pat):
            if _compile_glob_regex(pat_fold).match(cand_fold) or fnmatch.fnmatchcase(
                cand_fold, pat_fold
            ):
                return raw_pat
        elif cand_fold == pat_fold or cand_fold.startswith(f"{pat_fold}/"):
            return raw_pat
    return None


def _is_placeholder_verification(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return False
    if stripped.lower() in PlaceholderTokens:
        return True
    if not any(ch.isalnum() for ch in stripped):
        return True
    if PLACEHOLDER_PREFIX_RE.match(stripped):
        return True
    return False


def _path_escapes_repo_root(raw_path: str, norm_path: str) -> bool:
    raw_clean = raw_path.strip().replace("\\", "/")
    if (
        raw_clean.startswith("/")
        or re.match(r"^[A-Za-z]:", raw_clean)
        or norm_path == ".."
        or norm_path.startswith("../")
        or "/.." in f"/{norm_path}"
    ):
        return True
    depth = 0
    for seg in raw_clean.split("/"):
        if not seg or seg == ".":
            continue
        if seg == "..":
            depth -= 1
            if depth < 0:
                return True
        elif not has_wildcard_glob(seg):
            depth += 1
    return False


def _is_concrete_path_or_command(value: str) -> bool:
    stripped = value.strip()
    if not stripped or _is_placeholder_verification(stripped):
        return False
    if any(ch.isspace() for ch in stripped):
        tokens = [t for t in stripped.split() if not ENV_ASSIGN_RE.match(t)]
        if not tokens:
            return False
        head = tokens[0].strip("\"'")
        head_base = head.replace("\\", "/").rsplit("/", 1)[-1].lower()
        if head_base.endswith(".exe") or head_base.endswith(".cmd"):
            head_base = head_base[:-4]
        if head_base in KNOWN_COMMAND_RUNNERS:
            return True
        if (head.startswith("./") or head.startswith(".\\")) and any(
            ch.isalnum() for ch in head
        ):
            return True
        return any(CONCRETE_EXT_TOKEN_RE.search(t.strip("\"'")) for t in tokens)
    if CONCRETE_EXT_TOKEN_RE.search(stripped):
        return True
    if ("/" in stripped or "\\" in stripped) and any(ch.isalnum() for ch in stripped):
        return True
    if BARE_IDENTIFIER_RE.match(stripped):
        return False
    return False


def _detect_cycles(tasks_by_id: dict[str, dict[str, Any]]) -> list[list[str]]:
    """Return directed dependency cycles using deterministic 3-color DFS."""
    unvisited, visiting, visited = 0, 1, 2
    state: dict[str, int] = {tid: unvisited for tid in tasks_by_id}
    stack: list[str] = []
    stack_index: dict[str, int] = {}
    cycles: list[list[str]] = []

    def dfs(tid: str) -> None:
        state[tid] = visiting
        stack_index[tid] = len(stack)
        stack.append(tid)
        deps = tasks_by_id[tid].get("dependencies", [])
        if isinstance(deps, list):
            for dep in deps:
                if not isinstance(dep, str) or dep not in tasks_by_id:
                    continue
                dep_state = state[dep]
                if dep_state == unvisited:
                    dfs(dep)
                elif dep_state == visiting:
                    idx = stack_index[dep]
                    cycles.append(stack[idx:] + [dep])
        stack.pop()
        stack_index.pop(tid, None)
        state[tid] = visited

    for task_id in sorted(tasks_by_id.keys()):
        if state[task_id] == unvisited:
            dfs(task_id)
    return cycles


def _is_l5_verification_task(task: dict[str, Any]) -> bool:
    ver = task.get("verification")
    if not isinstance(ver, dict):
        return False
    cmd = ver.get("command")
    if not isinstance(cmd, str) or not cmd.strip():
        return False
    fields = [
        str(task.get("id", "")),
        str(task.get("title", "")),
        str(task.get("phase", "")),
        str(task.get("role", "")),
        str(task.get("description", "")),
        str(task.get("context", "")),
    ]
    combined = " ".join(fields)
    return bool(L5_MARKER_PATTERN.search(combined))


def validate_graph_data(
    graph: Any,
    *,
    force_cook_mode: bool = False,
    cook_mode: bool = False,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    diagnostics: list[dict[str, Any]] = []

    def add_error(code: str, message: str, **meta: Any) -> None:
        errors.append(f"[{code}] {message}")
        diagnostics.append({"severity": "error", "code": code, "message": message, **meta})

    def add_warning(code: str, message: str, **meta: Any) -> None:
        warnings.append(f"[{code}] {message}")
        diagnostics.append(
            {"severity": "warning", "code": code, "message": message, **meta}
        )

    if not isinstance(graph, dict):
        add_error("INVALID_ROOT", "Task graph root must be a JSON object.")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "graph",
            "errors": errors,
            "warnings": warnings,
            "diagnostics": diagnostics,
        }

    # 1. Provider lock check
    provider_lock = graph.get("provider_lock")
    legacy_provider = graph.get("provider")
    if provider_lock != "emulated_antigravity":
        if legacy_provider == "emulated_antigravity" and provider_lock is None:
            add_error(
                "PROVIDER_LOCK_UNNORMALIZED",
                "Found unnormalized 'provider': 'emulated_antigravity'; must set 'provider_lock': 'emulated_antigravity'.",
            )
        else:
            add_error(
                "PROVIDER_LOCK",
                f"'provider_lock' must equal 'emulated_antigravity' (got {provider_lock!r}).",
            )
    if legacy_provider is not None and legacy_provider != "emulated_antigravity":
        add_error(
            "FORBIDDEN_PROVIDER",
            f"'provider' field cannot target non-emulated_antigravity provider {legacy_provider!r}.",
        )

    # 2. Execution topology check
    if "topology" not in graph or graph["topology"] is None:
        effective_topology = "dag_swarm"
        add_warning(
            "TOPOLOGY_DEFAULT",
            "'topology' omitted; defaulting to 'dag_swarm' for backward compatibility.",
        )
    else:
        raw_topology = graph["topology"]
        if not isinstance(raw_topology, str) or raw_topology not in ALLOWED_TOPOLOGIES:
            add_error(
                "INVALID_TOPOLOGY",
                f"'topology' must be one of {sorted(ALLOWED_TOPOLOGIES)} (got {raw_topology!r}).",
            )
            effective_topology = "dag_swarm"
        else:
            effective_topology = raw_topology

    # Immutable harness files (top-level)
    top_immutable_raw = graph.get("immutable_harness_files", [])
    top_immutable: list[str] = []
    if top_immutable_raw is not None:
        if not isinstance(top_immutable_raw, list) or not all(
            isinstance(x, str) for x in top_immutable_raw
        ):
            add_error(
                "INVALID_IMMUTABLE_HARNESS",
                "'immutable_harness_files' must be a list of file path strings.",
            )
        else:
            top_immutable = list(top_immutable_raw)

    # Recursive max_depth & Cook Mode inheritance (v3.1)
    effective_max_depth = 1
    if "max_depth" in graph and graph["max_depth"] is not None:
        raw_max_depth = graph["max_depth"]
        if not is_strict_int(raw_max_depth) or raw_max_depth not in (1, 2):
            add_error(
                "INVALID_MAX_DEPTH",
                f"'max_depth' must be integer 1 or 2 (got {raw_max_depth!r}).",
            )
        else:
            effective_max_depth = raw_max_depth

    top_cook_inherit = False
    for ck_field in ("cook_mode_inherit", "inherit_cook_mode"):
        if ck_field in graph and graph[ck_field] is not None:
            raw_ck = graph[ck_field]
            if not isinstance(raw_ck, bool):
                add_error(
                    "COOK_MODE_INHERITANCE_VIOLATION",
                    f"Top-level {ck_field!r} must be a boolean (got {raw_ck!r}).",
                )
            elif raw_ck is True:
                top_cook_inherit = True

    # 3. Tasks & unique IDs
    raw_tasks = graph.get("tasks")
    if not isinstance(raw_tasks, list) or len(raw_tasks) == 0:
        add_error("EMPTY_TASKS", "'tasks' must be a non-empty list of task objects.")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "graph",
            "topology": effective_topology,
            "max_depth": effective_max_depth,
            "errors": errors,
            "warnings": warnings,
            "diagnostics": diagnostics,
        }

    tasks_by_id: dict[str, dict[str, Any]] = {}
    tasks_by_level: dict[int, list[dict[str, Any]]] = {}
    token_estimates: dict[str, int] = {}
    task_depths: dict[str, int] = {}
    task_sublevels: dict[str, int] = {}

    for idx, task in enumerate(raw_tasks):
        if not isinstance(task, dict):
            add_error("INVALID_TASK", f"Task at index {idx} must be a JSON object.")
            continue
        tid = task.get("id")
        if not isinstance(tid, str) or not tid.strip():
            add_error("MISSING_TASK_ID", f"Task at index {idx} is missing a valid string 'id'.")
            continue
        if tid in tasks_by_id:
            add_error("DUPLICATE_TASK_ID", f"Duplicate task ID {tid!r}.", task_id=tid)
            continue
        tasks_by_id[tid] = task

        lvl = task.get("level")
        if not is_strict_int(lvl) or lvl < 1:
            add_error(
                "INVALID_TASK_LEVEL",
                f"Task {tid!r} must have a positive integer 'level' (got {lvl!r}).",
                task_id=tid,
            )
        else:
            tasks_by_level.setdefault(lvl, []).append(task)

        raw_depth = task.get("depth", 1)
        if raw_depth is None:
            raw_depth = 1
        if not is_strict_int(raw_depth) or raw_depth < 1 or raw_depth > effective_max_depth:
            add_error(
                "DEPTH_LIMIT_EXCEEDED",
                f"Task {tid!r} depth={raw_depth!r} exceeds allowed range 1..{effective_max_depth}.",
                task_id=tid,
            )
            task_depths[tid] = raw_depth if is_strict_int(raw_depth) and raw_depth >= 1 else 1
        else:
            task_depths[tid] = raw_depth

        raw_sublevel = task.get("sublevel", 1)
        if raw_sublevel is None:
            raw_sublevel = 1
        if not is_strict_int(raw_sublevel) or raw_sublevel < 1:
            add_error(
                "SUBLEVEL_DEPENDENCY_VIOLATION",
                f"Task {tid!r} 'sublevel' must be a positive integer (got {raw_sublevel!r}).",
                task_id=tid,
            )
            task_sublevels[tid] = 1
        else:
            task_sublevels[tid] = raw_sublevel

        for ck_field in ("inherit_cook_mode", "cook_mode_inherit"):
            if ck_field in task and task[ck_field] is not None:
                t_ck = task[ck_field]
                if not isinstance(t_ck, bool):
                    add_error(
                        "COOK_MODE_INHERITANCE_VIOLATION",
                        f"Task {tid!r} {ck_field!r} must be a boolean (got {t_ck!r}).",
                        task_id=tid,
                    )
                elif top_cook_inherit and t_ck is False:
                    add_error(
                        "COOK_MODE_INHERITANCE_VIOLATION",
                        f"Task {tid!r} sets {ck_field}=False while graph Cook Mode inheritance is enabled.",
                        task_id=tid,
                    )

        # Worker context token estimation
        ctx = task.get("context", "")
        if ctx is None:
            ctx = ""
        if not isinstance(ctx, str):
            add_error(
                "INVALID_CONTEXT",
                f"Task {tid!r} 'context' must be a string.",
                task_id=tid,
            )
        else:
            est_tokens = len(ctx) // 4
            token_estimates[tid] = est_tokens
            if est_tokens > MAX_WORKER_CONTEXT_TOKENS:
                add_error(
                    "CONTEXT_TOKEN_LIMIT",
                    f"Task {tid!r} context exceeds {MAX_WORKER_CONTEXT_TOKENS} token limit (estimated {est_tokens} tokens from {len(ctx)} chars).",
                    task_id=tid,
                    estimated_tokens=est_tokens,
                )

    # Validate parent_task_id & subtasks links
    valid_parent_by_child: dict[str, str] = {}
    for tid, task in tasks_by_id.items():
        t_depth = task_depths[tid]
        raw_parent = task.get("parent_task_id")
        if t_depth == 1:
            if raw_parent is not None:
                add_error(
                    "INVALID_PARENT_TASK",
                    f"Task {tid!r} has depth=1 and must omit or null 'parent_task_id' (got {raw_parent!r}).",
                    task_id=tid,
                )
        elif t_depth == 2:
            if (
                not isinstance(raw_parent, str)
                or not raw_parent.strip()
                or raw_parent == tid
                or raw_parent not in tasks_by_id
            ):
                add_error(
                    "INVALID_PARENT_TASK",
                    f"Task {tid!r} (depth=2) must reference an existing depth=1 'parent_task_id' (got {raw_parent!r}).",
                    task_id=tid,
                )
            elif task_depths.get(raw_parent) != 1:
                add_error(
                    "INVALID_PARENT_TASK",
                    f"Task {tid!r} parent_task_id={raw_parent!r} must have depth=1 (got depth={task_depths.get(raw_parent)!r}).",
                    task_id=tid,
                )
            else:
                valid_parent_by_child[tid] = raw_parent

        raw_subtasks = task.get("subtasks")
        if raw_subtasks is not None:
            if not isinstance(raw_subtasks, list):
                if t_depth >= effective_max_depth:
                    add_error(
                        "LEAF_CANNOT_SPAWN",
                        f"Task {tid!r} at leaf depth {t_depth} cannot spawn subtasks.",
                        task_id=tid,
                    )
                else:
                    add_error(
                        "INVALID_PARENT_TASK",
                        f"Task {tid!r} 'subtasks' must be a list of depth=2 task IDs.",
                        task_id=tid,
                    )
            elif len(raw_subtasks) > 0:
                if t_depth >= effective_max_depth or t_depth != 1:
                    add_error(
                        "LEAF_CANNOT_SPAWN",
                        f"Task {tid!r} (depth={t_depth}, max_depth={effective_max_depth}) cannot spawn subtasks {raw_subtasks!r}.",
                        task_id=tid,
                    )
                else:
                    for stid in raw_subtasks:
                        if not isinstance(stid, str) or stid not in tasks_by_id:
                            add_error(
                                "INVALID_PARENT_TASK",
                                f"Task {tid!r} 'subtasks' references unknown task {stid!r}.",
                                task_id=tid,
                            )
                        elif (
                            task_depths.get(stid) != 2
                            or tasks_by_id[stid].get("parent_task_id") != tid
                        ):
                            add_error(
                                "INVALID_PARENT_TASK",
                                f"Task {tid!r} 'subtasks' entry {stid!r} must have depth=2 and parent_task_id={tid!r}.",
                                task_id=tid,
                            )

    # Validate levels map matches task level fields
    raw_levels = graph.get("levels")
    parsed_levels: dict[int, dict[str, Any]] = {}
    if not isinstance(raw_levels, dict) or len(raw_levels) == 0:
        add_error("MISSING_LEVELS_MAP", "'levels' must be a non-empty object mapping level numbers to level specs.")
    else:
        for lvl_key, lvl_spec in raw_levels.items():
            try:
                lvl_num = int(str(lvl_key))
                if str(lvl_num) != str(lvl_key).strip() or lvl_num < 1:
                    raise ValueError
            except ValueError:
                add_error(
                    "INVALID_LEVEL_KEY",
                    f"Level key {lvl_key!r} in 'levels' must be a positive integer string.",
                )
                continue

            if isinstance(lvl_spec, list):
                lvl_obj: dict[str, Any] = {"tasks": lvl_spec}
            elif isinstance(lvl_spec, dict):
                lvl_obj = lvl_spec
            else:
                add_error(
                    "INVALID_LEVEL_SPEC",
                    f"Level {lvl_key!r} spec in 'levels' must be an object.",
                )
                continue

            if "immutable_harness_files" in lvl_obj and lvl_obj["immutable_harness_files"] is not None:
                lvl_imm_check = lvl_obj["immutable_harness_files"]
                if not isinstance(lvl_imm_check, list) or not all(
                    isinstance(x, str) for x in lvl_imm_check
                ):
                    add_error(
                        "INVALID_IMMUTABLE_HARNESS",
                        f"Level {lvl_num} 'immutable_harness_files' must be a list of file path strings.",
                        level=lvl_num,
                    )

            lvl_tasks = lvl_obj.get("tasks")
            if not isinstance(lvl_tasks, list) or len(lvl_tasks) == 0:
                add_error(
                    "EMPTY_LEVEL_TASKS",
                    f"Level {lvl_num} in 'levels' must define a non-empty 'tasks' list.",
                    level=lvl_num,
                )
                continue

            parsed_levels[lvl_num] = lvl_obj
            seen_in_lvl: set[str] = set()
            for ref_tid in lvl_tasks:
                if not isinstance(ref_tid, str):
                    add_error(
                        "INVALID_LEVEL_TASK_REF",
                        f"Level {lvl_num} 'tasks' contains non-string entry {ref_tid!r}.",
                        level=lvl_num,
                    )
                    continue
                if ref_tid in seen_in_lvl:
                    add_error(
                        "DUPLICATE_LEVEL_TASK_REF",
                        f"Level {lvl_num} lists task {ref_tid!r} multiple times.",
                        level=lvl_num,
                        task_id=ref_tid,
                    )
                seen_in_lvl.add(ref_tid)
                if ref_tid not in tasks_by_id:
                    add_error(
                        "UNKNOWN_LEVEL_TASK",
                        f"Level {lvl_num} in 'levels' references unknown task {ref_tid!r}.",
                        level=lvl_num,
                        task_id=ref_tid,
                    )
                else:
                    actual_lvl = tasks_by_id[ref_tid].get("level")
                    if actual_lvl != lvl_num:
                        add_error(
                            "LEVEL_MISMATCH",
                            f"Task {ref_tid!r} has level={actual_lvl!r} but appears under levels[{lvl_key!r}].",
                            level=lvl_num,
                            task_id=ref_tid,
                        )

        for lvl_num, lvl_obj in sorted(parsed_levels.items()):
            dep_lvls = lvl_obj.get("depends_on_levels")
            if dep_lvls is not None:
                if not isinstance(dep_lvls, list) or not all(is_strict_int(x) for x in dep_lvls):
                    add_error(
                        "INVALID_DEPENDS_ON_LEVELS",
                        f"Level {lvl_num} 'depends_on_levels' must be a list of integers.",
                        level=lvl_num,
                    )
                else:
                    for dl in dep_lvls:
                        if dl <= 0 or dl not in parsed_levels:
                            add_error(
                                "INVALID_DEPENDS_ON_LEVELS",
                                f"Level {lvl_num} 'depends_on_levels' references invalid or missing level {dl}.",
                                level=lvl_num,
                            )
                        elif dl >= lvl_num:
                            add_error(
                                "INVALID_LEVEL_ORDER",
                                f"Level {lvl_num} cannot depend on same or higher level {dl}.",
                                level=lvl_num,
                            )

        # Ensure every task appears in its corresponding levels[str(task.level)]
        for tid, task in tasks_by_id.items():
            lvl = task.get("level")
            if is_strict_int(lvl) and lvl >= 1:
                if lvl not in parsed_levels:
                    add_error(
                        "MISSING_LEVEL_ENTRY",
                        f"Task {tid!r} has level={lvl} which is missing from 'levels' map.",
                        level=lvl,
                        task_id=tid,
                    )
                else:
                    lvl_task_ids = parsed_levels[lvl].get("tasks", [])
                    pid = valid_parent_by_child.get(tid)
                    covered_by_parent = (
                        pid is not None
                        and pid in lvl_task_ids
                        and tasks_by_id[pid].get("level") == lvl
                    )
                    if tid not in lvl_task_ids and not covered_by_parent:
                        add_error(
                            "UNLISTED_TASK_IN_LEVEL",
                            f"Task {tid!r} (level={lvl}) is missing from levels['{lvl}']['tasks'].",
                            level=lvl,
                            task_id=tid,
                        )

    # Dependency validation: existence, strict lower level / sibling sublevel, and cycle check
    for tid, task in tasks_by_id.items():
        deps = task.get("dependencies", [])
        if not isinstance(deps, list):
            add_error(
                "INVALID_DEPENDENCIES",
                f"Task {tid!r} 'dependencies' must be a list of task IDs.",
                task_id=tid,
            )
            continue
        t_lvl = task.get("level")
        t_parent = valid_parent_by_child.get(tid)
        for dep_id in deps:
            if not isinstance(dep_id, str):
                add_error(
                    "INVALID_DEPENDENCY_ID",
                    f"Task {tid!r} has non-string dependency {dep_id!r}.",
                    task_id=tid,
                )
                continue
            if dep_id == tid:
                add_error(
                    "SELF_DEPENDENCY",
                    f"Task {tid!r} depends on itself.",
                    task_id=tid,
                )
                continue
            if dep_id not in tasks_by_id:
                add_error(
                    "UNKNOWN_DEPENDENCY",
                    f"Task {tid!r} depends on unknown task {dep_id!r}.",
                    task_id=tid,
                    dependency=dep_id,
                )
                continue
            dep_lvl = tasks_by_id[dep_id].get("level")
            dep_parent = valid_parent_by_child.get(dep_id)
            is_same_parent_sibling = (
                t_parent is not None and t_parent == dep_parent
            )
            if is_same_parent_sibling:
                t_sub = task_sublevels[tid]
                dep_sub = task_sublevels[dep_id]
                if dep_sub >= t_sub:
                    add_error(
                        "SUBLEVEL_DEPENDENCY_VIOLATION",
                        f"Subtask {tid!r} (sublevel {t_sub}) depends on sibling {dep_id!r} at sublevel {dep_sub}; sibling dependencies must point strictly to lower sublevels.",
                        task_id=tid,
                        dependency=dep_id,
                    )
                if is_strict_int(t_lvl) and is_strict_int(dep_lvl) and dep_lvl > t_lvl:
                    add_error(
                        "DEPENDENCY_LEVEL_VIOLATION",
                        f"Task {tid!r} (level {t_lvl}) depends on {dep_id!r} at higher level {dep_lvl}.",
                        task_id=tid,
                        dependency=dep_id,
                    )
            elif is_strict_int(t_lvl) and is_strict_int(dep_lvl) and dep_lvl >= t_lvl:
                rel = "same" if dep_lvl == t_lvl else "higher"
                add_error(
                    "DEPENDENCY_LEVEL_VIOLATION",
                    f"Task {tid!r} (level {t_lvl}) depends on {dep_id!r} at {rel} level {dep_lvl}; dependencies must point strictly to lower levels (dep.level < task.level).",
                    task_id=tid,
                    dependency=dep_id,
                )

    for cycle in _detect_cycles(tasks_by_id):
        cycle_str = " -> ".join(cycle)
        add_error(
            "DEPENDENCY_CYCLE",
            f"Dependency cycle detected: {cycle_str}.",
            cycle=cycle,
        )

    # 4 & 5. File ownership, wildcards, pairwise level disjointness, tournament & immutable harness
    first_candidate_lvl = min(
        (ln for ln, ls in parsed_levels.items() if ls.get("isolated_candidates") is True),
        default=None,
    )
    if effective_topology == "tournament" and parsed_levels and first_candidate_lvl is None:
        add_error(
            "MISSING_TOURNAMENT_CANDIDATES",
            "Topology 'tournament' requires at least one level with 'isolated_candidates': true.",
        )

    task_write_paths: dict[str, set[str]] = {}
    non_isolated_creates_by_path: dict[str, dict[int, list[str]]] = {}
    create_display_by_fold: dict[str, str] = {}

    for tid, task in tasks_by_id.items():
        files_obj = task.get("files")
        if not isinstance(files_obj, dict):
            add_error(
                "MISSING_FILES_SPEC",
                f"Task {tid!r} must define a 'files' object with create/modify/read lists.",
                task_id=tid,
            )
            task_write_paths[tid] = set()
            continue

        t_lvl = task.get("level")
        lvl_immutable: list[str] = []
        lvl_is_isolated_tourney = False
        if is_strict_int(t_lvl) and t_lvl in parsed_levels:
            raw_lvl_imm = parsed_levels[t_lvl].get("immutable_harness_files", [])
            if isinstance(raw_lvl_imm, list):
                lvl_immutable = [x for x in raw_lvl_imm if isinstance(x, str)]
            lvl_is_isolated_tourney = (
                effective_topology == "tournament"
                and parsed_levels[t_lvl].get("isolated_candidates") is True
            )
        effective_immutable = top_immutable + lvl_immutable

        write_set: set[str] = set()
        create_fold_map: dict[str, str] = {}
        modify_fold_map: dict[str, str] = {}

        for field in ("create", "modify", "read"):
            entries = files_obj.get(field, [])
            if entries is None:
                entries = []
            if not isinstance(entries, list) or not all(isinstance(p, str) for p in entries):
                add_error(
                    "INVALID_FILES_LIST",
                    f"Task {tid!r} files.{field} must be a list of strings.",
                    task_id=tid,
                )
                continue
            for raw_path in entries:
                if not raw_path.strip():
                    add_error(
                        "EMPTY_FILE_PATH",
                        f"Task {tid!r} files.{field} contains an empty path.",
                        task_id=tid,
                    )
                    continue
                if field == "read":
                    norm_read = normalize_repo_path(raw_path)
                    if _path_escapes_repo_root(raw_path, norm_read):
                        add_error(
                            "PATH_TRAVERSAL_VIOLATION",
                            f"Task {tid!r} files.read path {raw_path!r} escapes relative repository root or uses UNC/absolute syntax.",
                            task_id=tid,
                            path=raw_path,
                        )
                    continue

                if has_wildcard_glob(raw_path):
                    add_error(
                        "WILDCARD_IN_WRITE_FILES",
                        f"Task {tid!r} files.{field} cannot contain wildcard glob {raw_path!r} (wildcards are permitted in files.read only).",
                        task_id=tid,
                        path=raw_path,
                    )
                    continue
                norm_path = normalize_repo_path(raw_path)
                if not norm_path:
                    add_error(
                        "INVALID_FILE_PATH",
                        f"Task {tid!r} files.{field} path {raw_path!r} normalizes to empty/root.",
                        task_id=tid,
                    )
                    continue
                if _path_escapes_repo_root(raw_path, norm_path):
                    add_error(
                        "PATH_TRAVERSAL_VIOLATION",
                        f"Task {tid!r} files.{field} path {raw_path!r} escapes relative repository root.",
                        task_id=tid,
                        path=raw_path,
                    )
                    continue
                matched_imm = matches_protected_pattern(norm_path, effective_immutable)
                is_harness_lock_creator = (
                    effective_topology == "tournament"
                    and field == "create"
                    and str(task.get("phase", "")).strip().lower() == "harness-lock"
                    and is_strict_int(t_lvl)
                    and (first_candidate_lvl is None or t_lvl < first_candidate_lvl)
                )
                if matched_imm is not None and not is_harness_lock_creator:
                    add_error(
                        "IMMUTABLE_HARNESS_VIOLATION",
                        f"Task {tid!r} files.{field} targets immutable harness file {raw_path!r} (matched {matched_imm!r}).",
                        task_id=tid,
                        path=norm_path,
                    )
                write_set.add(norm_path)
                fk = norm_path.lower()
                if field == "create":
                    create_fold_map.setdefault(fk, norm_path)
                    if is_strict_int(t_lvl) and not lvl_is_isolated_tourney:
                        create_display_by_fold.setdefault(fk, norm_path)
                        non_isolated_creates_by_path.setdefault(fk, {}).setdefault(
                            t_lvl, []
                        ).append(tid)
                else:
                    modify_fold_map.setdefault(fk, norm_path)

        for fk in sorted(set(create_fold_map) & set(modify_fold_map)):
            disp = create_fold_map[fk]
            add_error(
                "SAME_TASK_CREATE_MODIFY_OVERLAP",
                f"Task {tid!r} lists {disp!r} in both files.create and files.modify.",
                task_id=tid,
                path=disp,
            )

        task_write_paths[tid] = write_set

    for fk, by_lvl in sorted(non_isolated_creates_by_path.items()):
        if len(by_lvl) > 1:
            disp = create_display_by_fold[fk]
            lvls_sorted = sorted(by_lvl.keys())
            add_error(
                "CROSS_LEVEL_DUPLICATE_CREATE",
                f"File {disp!r} is listed in files.create across multiple levels {lvls_sorted}.",
                path=disp,
                levels=lvls_sorted,
            )

    # Pairwise disjointness across depth=1 tasks in the same level
    for lvl_num in sorted(tasks_by_level.keys()):
        lvl_tasks = tasks_by_level[lvl_num]
        lvl_spec = parsed_levels.get(lvl_num, {})
        isolated_candidates = lvl_spec.get("isolated_candidates") is True

        if isolated_candidates and effective_topology != "tournament":
            add_error(
                "INVALID_ISOLATED_CANDIDATES",
                f"Level {lvl_num} sets 'isolated_candidates': true, which is only valid when topology == 'tournament' (got {effective_topology!r}).",
                level=lvl_num,
            )

        allow_overlap = effective_topology == "tournament" and isolated_candidates
        if not allow_overlap:
            owners_by_path: dict[str, list[str]] = {}
            canonical_display: dict[str, str] = {}
            for task in lvl_tasks:
                tid = task["id"]
                if tid in valid_parent_by_child:
                    continue
                for norm_path in sorted(task_write_paths.get(tid, set())):
                    fold_key = norm_path.lower()
                    canonical_display.setdefault(fold_key, norm_path)
                    owners_by_path.setdefault(fold_key, []).append(tid)
            for fold_key, owners in sorted(owners_by_path.items()):
                if len(owners) > 1:
                    disp = canonical_display[fold_key]
                    add_error(
                        "FILE_OWNERSHIP_COLLISION",
                        f"Level {lvl_num} file collision on {disp!r} across tasks {owners}.",
                        level=lvl_num,
                        path=disp,
                        tasks=owners,
                    )

    # Recursive invariants (a)-(d) + L5 read-only invariant (v3.2)
    subtasks_by_parent_sublevel: dict[tuple[str, int], list[str]] = {}
    for tid, task in tasks_by_id.items():
        t_depth = task_depths[tid]
        is_l5_task = _is_l5_verification_task(task)
        if is_l5_task:
            if t_depth != 1:
                add_error(
                    "L5_SKEPTIC_DEPTH_VIOLATION",
                    f"L5 verification/skeptic task {tid!r} must have depth=1 (got depth={t_depth}).",
                    task_id=tid,
                )
            f_spec = task.get("files")
            raw_c = f_spec.get("create", []) if isinstance(f_spec, dict) else []
            raw_m = f_spec.get("modify", []) if isinstance(f_spec, dict) else []
            has_l5_writes = (
                len(task_write_paths.get(tid, set())) > 0
                or (isinstance(raw_c, list) and len(raw_c) > 0)
                or (isinstance(raw_m, list) and len(raw_m) > 0)
            )
            if has_l5_writes:
                add_error(
                    "L5_SKEPTIC_WRITE_VIOLATION",
                    f"L5 verification/skeptic task {tid!r} must be strictly read-only (files.create == [] and files.modify == []).",
                    task_id=tid,
                )
        if t_depth == 2:
            t_lvl = task.get("level")
            pid = valid_parent_by_child.get(tid)
            p_lvl = tasks_by_id[pid].get("level") if pid else None
            in_candidate_lvl = (
                (is_strict_int(t_lvl) and parsed_levels.get(t_lvl, {}).get("isolated_candidates") is True)
                or (is_strict_int(p_lvl) and parsed_levels.get(p_lvl, {}).get("isolated_candidates") is True)
                or task.get("isolated_candidates") is True
            )
            is_readonly_scout = (
                len(task_write_paths.get(tid, set())) == 0
                and str(task.get("role", "")).strip().lower() == "research"
                and task.get("isolated_candidates") is not True
            )
            if in_candidate_lvl and not is_readonly_scout:
                add_error(
                    "NESTED_TOURNAMENT_FORBIDDEN",
                    f"Depth-2 subtask {tid!r} cannot run as a writer or candidate inside an 'isolated_candidates': true tournament level.",
                    task_id=tid,
                )
            if pid is not None:
                p_folded = {p.lower() for p in task_write_paths.get(pid, set())}
                for c_path in sorted(task_write_paths.get(tid, set())):
                    if c_path.lower() not in p_folded:
                        add_error(
                            "CHILD_WRITE_ESCALATION",
                            f"Depth-2 subtask {tid!r} writes {c_path!r} outside parent {pid!r} write ownership set.",
                            task_id=tid,
                            parent_task_id=pid,
                            path=c_path,
                        )
                subtasks_by_parent_sublevel.setdefault(
                    (pid, task_sublevels[tid]), []
                ).append(tid)

    for (pid, sublvl), sib_ids in sorted(subtasks_by_parent_sublevel.items()):
        sib_owners: dict[str, list[str]] = {}
        sib_disp: dict[str, str] = {}
        for stid in sib_ids:
            for norm_path in sorted(task_write_paths.get(stid, set())):
                fk = norm_path.lower()
                sib_disp.setdefault(fk, norm_path)
                sib_owners.setdefault(fk, []).append(stid)
        for fk, owners in sorted(sib_owners.items()):
            if len(owners) > 1:
                add_error(
                    "SUBTASK_OWNERSHIP_COLLISION",
                    f"Parent {pid!r} sublevel {sublvl} file collision on {sib_disp[fk]!r} across subtasks {owners}.",
                    parent_task_id=pid,
                    sublevel=sublvl,
                    path=sib_disp[fk],
                    tasks=owners,
                )

    # 6. Per-task verification.command + consumers & integration_test verification
    for tid, task in tasks_by_id.items():
        ver_obj = task.get("verification")
        ver_cmd = ver_obj.get("command") if isinstance(ver_obj, dict) else None
        if not isinstance(ver_cmd, str) or not ver_cmd.strip():
            add_error(
                "MISSING_TASK_VERIFICATION",
                f"Task {tid!r} must define a non-empty verification.command string.",
                task_id=tid,
            )
        elif _is_placeholder_verification(ver_cmd):
            add_error(
                "PLACEHOLDER_VERIFICATION",
                f"Task {tid!r} verification.command {ver_cmd!r} is a placeholder rather than an executable check.",
                task_id=tid,
            )

        consumers = task.get("consumers", [])
        if consumers is None:
            consumers = []
        if not isinstance(consumers, list):
            add_error(
                "INVALID_CONSUMERS",
                f"Task {tid!r} 'consumers' must be a list.",
                task_id=tid,
            )
            continue
        for c_ref in consumers:
            if (
                not isinstance(c_ref, str)
                or not c_ref.strip()
                or c_ref == tid
                or c_ref not in tasks_by_id
            ):
                add_error(
                    "INVALID_CONSUMER_REF",
                    f"Task {tid!r} consumer {c_ref!r} must be a valid existing task ID not equal to {tid!r}.",
                    task_id=tid,
                    consumer=c_ref,
                )
        if len(consumers) == 0:
            continue

        itest = task.get("integration_test")
        if not isinstance(itest, str) or not itest.strip():
            add_error(
                "MISSING_INTEGRATION_TEST",
                f"Task {tid!r} has non-empty consumers {consumers} and must define a non-empty 'integration_test'.",
                task_id=tid,
            )
            continue

        itest_str = itest.strip()
        if itest_str in tasks_by_id:
            ref_task = tasks_by_id[itest_str]
            t_lvl = task.get("level")
            ref_lvl = ref_task.get("level")
            ref_cmd = (
                ref_task.get("verification", {}).get("command", "")
                if isinstance(ref_task.get("verification"), dict)
                else ""
            )
            same_parent_downstream = (
                valid_parent_by_child.get(tid) is not None
                and valid_parent_by_child.get(tid) == valid_parent_by_child.get(itest_str)
                and is_strict_int(t_lvl)
                and t_lvl == ref_lvl
                and task_sublevels[itest_str] > task_sublevels[tid]
            )
            if not (
                (is_strict_int(t_lvl) and is_strict_int(ref_lvl) and ref_lvl > t_lvl)
                or same_parent_downstream
            ):
                add_error(
                    "INTEGRATION_TEST_NOT_DOWNSTREAM",
                    f"Task {tid!r} integration_test references task {itest_str!r} (level {ref_lvl}), which is not strictly downstream of level {t_lvl}.",
                    task_id=tid,
                )
            elif not isinstance(ref_cmd, str) or not ref_cmd.strip():
                add_error(
                    "INTEGRATION_TEST_EMPTY_COMMAND",
                    f"Task {tid!r} integration_test references task {itest_str!r}, whose verification.command is empty.",
                    task_id=tid,
                )
        elif not _is_concrete_path_or_command(itest_str):
            add_error(
                "BARE_INTEGRATION_TEST_ID",
                f"Task {tid!r} integration_test {itest_str!r} is a bare symbolic ID or placeholder without a concrete file path, runnable command, or existing downstream verification task.",
                task_id=tid,
            )

    # 7. Highest level includes an L5 wiring/skeptic verification task
    if tasks_by_level:
        max_level = max(tasks_by_level.keys())
        top_tasks = tasks_by_level[max_level]
        if not any(
            _is_l5_verification_task(t)
            and not _is_placeholder_verification(
                t.get("verification", {}).get("command", "")
            )
            for t in top_tasks
        ):
            add_error(
                "MISSING_L5_VERIFICATION",
                f"Highest level ({max_level}) must include an L5 wiring/skeptic verification task with a non-empty verification.command.",
                level=max_level,
            )

    # 8. tournament isolated_candidates width check (v3.2)
    any_task_cook_inherit = any(
        t.get("cook_mode_inherit") is True or t.get("inherit_cook_mode") is True
        for t in tasks_by_id.values()
    )
    effective_graph_cook = bool(
        force_cook_mode
        or cook_mode
        or top_cook_inherit
        or any_task_cook_inherit
        or _is_truthy_mode(graph.get("cook_mode", False))
    )
    if effective_topology == "tournament":
        for lvl_num in sorted(parsed_levels.keys()):
            lvl_spec = parsed_levels[lvl_num]
            if lvl_spec.get("isolated_candidates") is not True:
                continue
            cand_tasks = [
                t
                for t in tasks_by_level.get(lvl_num, [])
                if task_depths.get(t["id"], 1) == 1
                and t["id"] not in valid_parent_by_child
                and not _is_l5_verification_task(t)
            ]
            lvl_parallel_disabled = lvl_spec.get("parallel") is False
            if len(cand_tasks) < 3 or lvl_parallel_disabled:
                cand_msg = (
                    f"Tournament level {lvl_num} with 'isolated_candidates': true requires >= 3 parallel candidate tasks "
                    f"(found {len(cand_tasks)} candidate task(s), parallel={lvl_spec.get('parallel', True)!r})."
                )
                if effective_graph_cook:
                    add_error(
                        "INSUFFICIENT_TOURNAMENT_CANDIDATES",
                        cand_msg,
                        level=lvl_num,
                        candidate_count=len(cand_tasks),
                    )
                else:
                    add_warning(
                        "INSUFFICIENT_TOURNAMENT_CANDIDATES",
                        cand_msg,
                        level=lvl_num,
                        candidate_count=len(cand_tasks),
                    )

    # 9. synthesis_studio requires >= 3 parallel divergent proposers (v3.2)
    if effective_topology == "synthesis_studio":
        marked_proposer_ids: set[str] = set()
        for tid, task in tasks_by_id.items():
            if task_depths.get(tid, 1) != 1 or tid in valid_parent_by_child:
                continue
            if _is_l5_verification_task(task):
                continue
            t_stage = " ".join(
                str(task.get(k, "") or "") for k in ("phase", "zerg_role", "role")
            )
            t_ident = " ".join(
                str(task.get(k, "") or "")
                for k in ("phase", "zerg_role", "role", "id", "title")
            )
            if PROPOSER_SUBSTR_RE.search(t_ident) and not (
                not PROPOSER_SUBSTR_RE.search(t_stage)
                and NON_PROPOSER_STAGE_RE.search(t_stage)
            ):
                marked_proposer_ids.add(tid)

        explicit_proposer_lvls = [
            ln
            for ln in sorted(parsed_levels.keys())
            if PROPOSER_SUBSTR_RE.search(
                f"{parsed_levels[ln].get('name', '')} {parsed_levels[ln].get('phase', '')}"
            )
        ]
        marked_task_lvls = [
            ln
            for ln in sorted(tasks_by_level.keys())
            if any(t["id"] in marked_proposer_ids for t in tasks_by_level[ln])
        ]

        if explicit_proposer_lvls:
            proposer_lvl = 2 if 2 in explicit_proposer_lvls else explicit_proposer_lvls[0]
        elif marked_task_lvls:
            proposer_lvl = (
                2
                if 2 in marked_task_lvls
                else max(
                    marked_task_lvls,
                    key=lambda ln: (
                        sum(
                            1
                            for t in tasks_by_level[ln]
                            if t["id"] in marked_proposer_ids
                        ),
                        -ln,
                    ),
                )
            )
        else:
            proposer_lvl = 2

        d1_candidates_in_lvl = [
            t
            for t in tasks_by_level.get(proposer_lvl, [])
            if task_depths.get(t["id"], 1) == 1
            and t["id"] not in valid_parent_by_child
            and not _is_l5_verification_task(t)
        ]
        if any(t["id"] in marked_proposer_ids for t in d1_candidates_in_lvl) and (
            proposer_lvl not in explicit_proposer_lvls and proposer_lvl != 2
        ):
            proposer_tasks = [
                t for t in d1_candidates_in_lvl if t["id"] in marked_proposer_ids
            ]
        else:
            proposer_tasks = [
                t
                for t in d1_candidates_in_lvl
                if t["id"] in marked_proposer_ids
                or not NON_PROPOSER_STAGE_RE.search(
                    f"{t.get('phase', '')} {t.get('zerg_role', '')}"
                )
            ]

        proposer_lvl_spec = parsed_levels.get(proposer_lvl, {})
        lvl_parallel_disabled = proposer_lvl_spec.get("parallel") is False
        if len(proposer_tasks) < 3 or lvl_parallel_disabled:
            prop_msg = (
                f"Topology 'synthesis_studio' requires >= 3 parallel divergent proposer tasks in proposer level {proposer_lvl} "
                f"(found {len(proposer_tasks)} proposer task(s), parallel={proposer_lvl_spec.get('parallel', True)!r})."
            )
            if effective_graph_cook:
                add_error(
                    "INSUFFICIENT_SYNTHESIS_PROPOSERS",
                    prop_msg,
                    level=proposer_lvl,
                    proposer_count=len(proposer_tasks),
                )
            else:
                add_warning(
                    "INSUFFICIENT_SYNTHESIS_PROPOSERS",
                    prop_msg,
                    level=proposer_lvl,
                    proposer_count=len(proposer_tasks),
                )

    # 10. dag_swarm Cook Mode anti-serialization check (v3.2)
    if (
        effective_topology == "dag_swarm"
        and effective_graph_cook
        and tasks_by_level
    ):
        impl_task_ids: set[str] = set()
        for tid, task in tasks_by_id.items():
            if task_depths.get(tid, 1) != 1 or tid in valid_parent_by_child:
                continue
            if _is_l5_verification_task(task):
                continue
            t_lvl = task.get("level")
            t_phase = str(task.get("phase", "") or "").strip()
            lvl_name = (
                str(parsed_levels.get(t_lvl, {}).get("name", "") or "").strip()
                if is_strict_int(t_lvl)
                else ""
            )
            if FOUNDATION_STAGE_RE.match(t_phase) or FOUNDATION_STAGE_RE.match(lvl_name):
                continue
            t_role = str(task.get("role", "") or "").strip().lower()
            t_writes = task_write_paths.get(tid, set())
            if len(t_writes) == 0 and t_role in {"research", "review"}:
                continue
            impl_task_ids.add(tid)

        if len(impl_task_ids) >= 4:
            transitive_deps: dict[str, set[str]] = {}
            for tid in tasks_by_id:
                seen_deps: set[str] = set()
                seed_ids = [tid]
                raw_subs = tasks_by_id[tid].get("subtasks")
                if isinstance(raw_subs, list):
                    for st in raw_subs:
                        if isinstance(st, str) and st in tasks_by_id:
                            seed_ids.append(st)
                stack_d: list[str] = []
                for sid in seed_ids:
                    raw_d = tasks_by_id[sid].get("dependencies", [])
                    if isinstance(raw_d, list):
                        for d in raw_d:
                            if isinstance(d, str) and d in tasks_by_id and d != tid:
                                stack_d.append(d)
                while stack_d:
                    cur_d = stack_d.pop()
                    if cur_d in seen_deps:
                        continue
                    seen_deps.add(cur_d)
                    if cur_d in valid_parent_by_child:
                        p_d = valid_parent_by_child[cur_d]
                        if p_d != tid and p_d not in seen_deps:
                            stack_d.append(p_d)
                    nxt_list = tasks_by_id[cur_d].get("dependencies", [])
                    if isinstance(nxt_list, list):
                        for nxt_d in nxt_list:
                            if (
                                isinstance(nxt_d, str)
                                and nxt_d in tasks_by_id
                                and nxt_d != tid
                            ):
                                stack_d.append(nxt_d)
                transitive_deps[tid] = seen_deps

            writes_fold_by_tid: dict[str, set[str]] = {
                tid: {p.lower() for p in paths}
                for tid, paths in task_write_paths.items()
            }
            literal_reads_by_tid: dict[str, set[str]] = {}
            for tid, task in tasks_by_id.items():
                r_set: set[str] = set()
                f_obj = task.get("files")
                if isinstance(f_obj, dict) and isinstance(f_obj.get("read"), list):
                    for rp in f_obj["read"]:
                        if (
                            isinstance(rp, str)
                            and rp.strip()
                            and not has_wildcard_glob(rp)
                        ):
                            nr = normalize_repo_path(rp)
                            if nr:
                                r_set.add(nr.lower())
                literal_reads_by_tid[tid] = r_set

            def _is_causally_serialized(earlier_tid: str, later_tid: str) -> bool:
                if earlier_tid in transitive_deps.get(later_tid, set()):
                    return True
                e_writes = writes_fold_by_tid.get(earlier_tid, set())
                if not e_writes:
                    return False
                if e_writes & writes_fold_by_tid.get(later_tid, set()):
                    return True
                if e_writes & literal_reads_by_tid.get(later_tid, set()):
                    return True
                return False

            best_chain: list[tuple[int, str]] = []
            cur_chain: list[tuple[int, str]] = []
            for lvl_num in sorted(tasks_by_level.keys()):
                d1_lvl = [
                    t
                    for t in tasks_by_level[lvl_num]
                    if task_depths.get(t["id"], 1) == 1
                    and t["id"] not in valid_parent_by_child
                ]
                if len(d1_lvl) == 1 and d1_lvl[0]["id"] in impl_task_ids:
                    c_tid = d1_lvl[0]["id"]
                    if not cur_chain:
                        cur_chain = [(lvl_num, c_tid)]
                    else:
                        _, prev_tid = cur_chain[-1]
                        if _is_causally_serialized(prev_tid, c_tid):
                            cur_chain = [(lvl_num, c_tid)]
                        else:
                            cur_chain.append((lvl_num, c_tid))
                    if len(cur_chain) > len(best_chain):
                        best_chain = list(cur_chain)
                else:
                    cur_chain = []

            if len(best_chain) >= 3:
                b_lvls = [lv for lv, _ in best_chain]
                b_tids = [tid for _, tid in best_chain]
                add_error(
                    "SERIALIZED_DAG_BOTTLENECK",
                    f"Cook Mode dag_swarm serializes independent depth-1 implementation tasks {b_tids} "
                    f"1-per-level across {len(best_chain)} consecutive levels {b_lvls} without causal dependencies or file overlap.",
                    levels=b_lvls,
                    tasks=b_tids,
                )

    ok = len(errors) == 0
    return {
        "ok": ok,
        "valid": ok,
        "subcommand": "graph",
        "topology": effective_topology,
        "max_depth": effective_max_depth,
        "task_count": len(tasks_by_id),
        "token_estimates": token_estimates,
        "errors": errors,
        "warnings": warnings,
        "diagnostics": diagnostics,
    }


def _is_truthy_mode(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val != 0
    if isinstance(val, str):
        return val.strip().lower() not in {"", "0", "false", "off", "no", "none"}
    return bool(val)


def _extract_delegation_write_count(
    raw_item: dict[str, Any],
    item: dict[str, Any],
    metadata: dict[str, Any],
) -> int | None:
    for container in (item, raw_item, metadata):
        if "files" in container and container["files"] is not None:
            files_obj = container["files"]
            if isinstance(files_obj, dict):
                paths: set[str] = set()
                for w_field in ("create", "modify"):
                    w_list = files_obj.get(w_field, [])
                    if isinstance(w_list, list):
                        for p in w_list:
                            if isinstance(p, str) and p.strip():
                                norm = normalize_repo_path(p)
                                paths.add((norm or p.strip()).lower())
                return len(paths)
            if isinstance(files_obj, list):
                paths = {
                    (normalize_repo_path(p) or p.strip()).lower()
                    for p in files_obj
                    if isinstance(p, str) and p.strip()
                }
                return len(paths)
    for container in (item, raw_item, metadata):
        for alt_key in ("write_files", "owned_files"):
            if isinstance(container.get(alt_key), list):
                paths = {
                    (normalize_repo_path(p) or p.strip()).lower()
                    for p in container[alt_key]
                    if isinstance(p, str) and p.strip()
                }
                return len(paths)
    return None


def _classify_exempt_single_role(text: str, *, allow_impl_words: bool = True) -> str | None:
    if EXEMPT_REMEDIATION_RE.search(text):
        return "remediation"
    if EXEMPT_SYNTHESIS_RE.search(text):
        if not allow_impl_words and re.search(r"\bimplement\s+all\b", text, re.IGNORECASE):
            return None
        return "synthesis"
    if EXEMPT_L5_SKEPTIC_RE.search(text):
        if not allow_impl_words and re.search(r"\bimplement\b", text, re.IGNORECASE):
            return None
        return "l5_skeptic"
    return None


def _is_exempt_single_cook_worker(
    raw_item: dict[str, Any],
    item: dict[str, Any],
    metadata: dict[str, Any],
) -> bool:
    write_count = _extract_delegation_write_count(raw_item, item, metadata)
    if write_count is not None and write_count > 1:
        return False

    def _valid_for_kind(kind: str | None) -> bool:
        if kind is None:
            return False
        if kind == "l5_skeptic" and write_count is not None and write_count > 0:
            return False
        return True

    for container in (item, raw_item, metadata):
        afr = container.get("adaptive_fanout_reason")
        if isinstance(afr, str) and afr.strip().lower() in {
            "coupled_single_slice",
            "coupled_single_file",
            "deliverable_falsifier",
            "l1_harness_lock",
        }:
            if write_count is None or write_count <= 1:
                return True

    structured_vals: list[str] = []
    for container in (item, raw_item, metadata):
        for key in ("zerg_role", "phase", "subagent_role", "task_type"):
            val = container.get(key)
            if isinstance(val, str) and val.strip():
                structured_vals.append(val.strip())

    if structured_vals:
        for v in structured_vals:
            matched_kind = _classify_exempt_single_role(v)
            if _valid_for_kind(matched_kind):
                return True
        if all(NON_EXEMPT_ZERG_PHASE_RE.match(v) for v in structured_vals):
            return False

    for container in (item, raw_item, metadata):
        for key in ("id", "task_id", "title", "Role", "role"):
            val = container.get(key)
            if isinstance(val, str) and val.strip():
                matched_kind = _classify_exempt_single_role(
                    val.strip(), allow_impl_words=(key in {"id", "task_id", "role"})
                )
                if _valid_for_kind(matched_kind):
                    return True

    prompt_fields = (
        item.get("task"),
        raw_item.get("task"),
        item.get("prompt"),
        raw_item.get("prompt"),
        item.get("Prompt"),
        raw_item.get("Prompt"),
        item.get("brief"),
        raw_item.get("brief"),
    )
    for pf in prompt_fields:
        if not isinstance(pf, str) or not pf.strip():
            continue
        for line in pf.splitlines()[:20]:
            m_hdr = PROMPT_ROLE_HEADER_RE.match(line)
            if m_hdr:
                matched_kind = _classify_exempt_single_role(m_hdr.group(1))
                if _valid_for_kind(matched_kind):
                    return True
            m_you = PROMPT_YOU_ARE_RE.match(line)
            if m_you:
                you_role = m_you.group(1).strip()
                if not re.search(
                    r"\b(?:implementation\s+worker|catch[-_ ]?all|general\s+worker)\b",
                    you_role,
                    re.IGNORECASE,
                ):
                    matched_kind = _classify_exempt_single_role(
                        you_role, allow_impl_words=False
                    )
                    if _valid_for_kind(matched_kind):
                        return True

    return False


def validate_delegation_data(
    data: Any,
    *,
    force_quality_mode: bool = False,
    force_cook_mode: bool = False,
    cook_mode: bool = False,
    quality_mode: bool = False,
    min_fanout: int | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    diagnostics: list[dict[str, Any]] = []

    def add_error(code: str, message: str, **meta: Any) -> None:
        errors.append(f"[{code}] {message}")
        diagnostics.append({"severity": "error", "code": code, "message": message, **meta})

    effective_force_cook = bool(force_cook_mode or cook_mode)
    effective_force_quality = bool(force_quality_mode or quality_mode)

    valid_min_fanout: int | None = None
    if min_fanout is not None:
        if not is_strict_int(min_fanout) or min_fanout < 1:
            add_error(
                "INVALID_MIN_FANOUT",
                f"'min_fanout' must be an integer >= 1 (got {min_fanout!r}).",
            )
        else:
            valid_min_fanout = min_fanout

    wrapper_quality = False
    wrapper_cook = False
    wrapper_multi_workstream = False
    wrapper_expected_parallel_width: int | None = None
    has_invalid_fanout_config = min_fanout is not None and valid_min_fanout is None

    def _validate_fanout_dict_fields(
        container: dict[str, Any], ctx_name: str
    ) -> tuple[bool, int | None]:
        nonlocal has_invalid_fanout_config
        mw_val = False
        epw_val: int | None = None
        if "multi_workstream" in container:
            raw_mw = container["multi_workstream"]
            if not isinstance(raw_mw, bool):
                add_error(
                    "INVALID_MULTI_WORKSTREAM",
                    f"{ctx_name} 'multi_workstream' must be a boolean (got {raw_mw!r}).",
                )
                has_invalid_fanout_config = True
            else:
                mw_val = raw_mw
        if "expected_parallel_width" in container:
            raw_epw = container["expected_parallel_width"]
            if not is_strict_int(raw_epw) or raw_epw < 1:
                add_error(
                    "INVALID_EXPECTED_PARALLEL_WIDTH",
                    f"{ctx_name} 'expected_parallel_width' must be an integer >= 1 (got {raw_epw!r}).",
                )
                has_invalid_fanout_config = True
            else:
                epw_val = raw_epw
        return mw_val, epw_val

    payloads: list[Any]
    if isinstance(data, list):
        payloads = data
    elif isinstance(data, dict):
        is_wrapper = isinstance(data.get("payloads"), list) or isinstance(
            data.get("delegations"), list
        )
        if is_wrapper:
            wrapper_quality = _is_truthy_mode(data.get("quality_mode", False))
            wrapper_cook = _is_truthy_mode(data.get("cook_mode", False))
            for ck_key in ("cook_mode_inherit", "inherit_cook_mode"):
                if ck_key in data and data[ck_key] is not None:
                    if not isinstance(data[ck_key], bool):
                        add_error(
                            "COOK_MODE_INHERITANCE_VIOLATION",
                            f"Wrapper {ck_key!r} must be a boolean (got {data[ck_key]!r}).",
                        )
                    elif data[ck_key] is True:
                        wrapper_cook = True
            wrapper_multi_workstream, wrapper_expected_parallel_width = (
                _validate_fanout_dict_fields(data, "Delegation wrapper")
            )
            payloads = (
                data["payloads"]
                if isinstance(data.get("payloads"), list)
                else data["delegations"]
            )
        else:
            wrapper_multi_workstream, wrapper_expected_parallel_width = (
                _validate_fanout_dict_fields(data, "Delegation payload")
            )
            payloads = [data]
    else:
        add_error(
            "INVALID_PAYLOAD_ROOT",
            "Delegation input must be a JSON object or non-empty list of objects.",
        )
        return {
            "ok": False,
            "valid": False,
            "subcommand": "delegation",
            "payload_count": 0,
            "errors": errors,
            "warnings": warnings,
            "diagnostics": diagnostics,
        }

    if len(payloads) == 0:
        add_error("EMPTY_PAYLOADS", "Delegation payload list cannot be empty.")

    any_item_cook_active = False
    any_item_multi_workstream = False
    item_expected_widths: list[int] = []
    parsed_items_for_exemption: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []

    for idx, raw_item in enumerate(payloads):
        label = f"payload[{idx}]"
        if not isinstance(raw_item, dict):
            add_error("INVALID_PAYLOAD_ITEM", f"{label} must be a JSON object.", index=idx)
            continue

        # Unwrap MCP Arguments wrapper if present
        item = raw_item
        if "target" not in item and isinstance(item.get("Arguments"), dict):
            item = item["Arguments"]
        elif "target" not in item and isinstance(item.get("arguments"), dict):
            item = item["arguments"]

        title = item.get("title", raw_item.get("title"))
        if isinstance(title, str) and title.strip():
            label = f"payload[{idx}] ({title.strip()})"

        metadata_early = item.get("metadata") if isinstance(item.get("metadata"), dict) else {}
        parsed_items_for_exemption.append((raw_item, item, metadata_early))
        if isinstance(data, list):
            item_mw, item_epw = _validate_fanout_dict_fields(raw_item, label)
            if item is not raw_item:
                inner_mw, inner_epw = _validate_fanout_dict_fields(item, label)
                item_mw = item_mw or inner_mw
                if inner_epw is not None:
                    item_epw = max(item_epw or 0, inner_epw)
            any_item_multi_workstream = any_item_multi_workstream or item_mw
            if item_epw is not None:
                item_expected_widths.append(item_epw)
        elif isinstance(data, dict) and (
            isinstance(data.get("payloads"), list)
            or isinstance(data.get("delegations"), list)
        ):
            if "multi_workstream" in raw_item or "expected_parallel_width" in raw_item:
                item_mw, item_epw = _validate_fanout_dict_fields(raw_item, label)
                any_item_multi_workstream = any_item_multi_workstream or item_mw
                if item_epw is not None:
                    item_expected_widths.append(item_epw)

        target = item.get("target")
        is_native_subagent = not isinstance(target, dict) and isinstance(
            item.get("TypeName"), str
        )
        if is_native_subagent:
            type_name = item["TypeName"].strip()
            if not type_name:
                add_error(
                    "INVALID_SUBAGENT_TYPE",
                    f"{label}: native invoke_subagent 'TypeName' must be a non-empty string.",
                    index=idx,
                )
            raw_sub_role = item.get("Role", raw_item.get("Role"))
            if not isinstance(raw_sub_role, str) or not raw_sub_role.strip():
                add_error(
                    "MISSING_SUBAGENT_ROLE",
                    f"{label}: native invoke_subagent requires a non-empty 'Role' string.",
                    index=idx,
                )
            raw_sub_prompt = item.get("Prompt", raw_item.get("Prompt"))
            if not isinstance(raw_sub_prompt, str) or not raw_sub_prompt.strip():
                add_error(
                    "MISSING_SUBAGENT_PROMPT",
                    f"{label}: native invoke_subagent requires a non-empty 'Prompt' string.",
                    index=idx,
                )
            raw_nat_model = item.get("Model", raw_item.get("Model", "inherit"))
            if not isinstance(raw_nat_model, str) or raw_nat_model.strip() not in {
                "inherit",
                "pro",
                "flash",
                "flash_lite",
            }:
                add_error(
                    "INVALID_NATIVE_MODEL",
                    f"{label}: native invoke_subagent 'Model' must be one of ['flash', 'flash_lite', 'inherit', 'pro'] (got {raw_nat_model!r}).",
                    index=idx,
                )
                model_str = ""
                thought_level = ""
            else:
                model_str = raw_nat_model.strip()
                thought_level = (
                    "low"
                    if model_str == "flash_lite"
                    else ("medium" if model_str == "flash" else "high")
                )
            raw_ws = item.get("Workspace", raw_item.get("Workspace", "inherit"))
            if not isinstance(raw_ws, str) or raw_ws.strip() not in {
                "inherit",
                "branch",
                "share",
            }:
                add_error(
                    "INVALID_NATIVE_WORKSPACE",
                    f"{label}: native invoke_subagent 'Workspace' must be one of ['branch', 'inherit', 'share'] (got {raw_ws!r}).",
                    index=idx,
                )
            provider = "emulated_antigravity"
            options = {}
        elif not isinstance(target, dict):
            add_error(
                "MISSING_TARGET",
                f"{label}: missing required 'target' object with providerInstanceId='emulated_antigravity'.",
                index=idx,
            )
            continue
        else:
            provider = target.get("providerInstanceId")
            if provider != "emulated_antigravity":
                if provider in FORBIDDEN_PROVIDERS:
                    add_error(
                        "FORBIDDEN_METERED_PROVIDER",
                        f"{label}: target.providerInstanceId={provider!r} is forbidden; must equal 'emulated_antigravity'.",
                        index=idx,
                        provider=provider,
                    )
                else:
                    add_error(
                        "INVALID_PROVIDER_LOCK",
                        f"{label}: target.providerInstanceId must equal 'emulated_antigravity' (got {provider!r}).",
                        index=idx,
                        provider=provider,
                    )

            model = target.get("model")
            if not isinstance(model, str) or not model.strip():
                add_error(
                    "MISSING_MODEL",
                    f"{label}: target.model must be an explicit non-empty model string.",
                    index=idx,
                )
                model_str = ""
            else:
                model_str = model.strip()
                if provider == "emulated_antigravity" and model_str not in ALLOWED_EMULATED_MODELS:
                    add_error(
                        "INVALID_EMULATED_MODEL",
                        f"{label}: target.model={model_str!r} is not a valid emulated_antigravity model {sorted(ALLOWED_EMULATED_MODELS)}.",
                        index=idx,
                        model=model_str,
                    )

            options = target.get("options")
            if not isinstance(options, dict) or "thought_level" not in options:
                add_error(
                    "MISSING_THOUGHT_LEVEL",
                    f"{label}: target.options.thought_level must be explicitly set (omitting defaults emulated_antigravity to 'low').",
                    index=idx,
                )
                thought_level = ""
            else:
                raw_tl = options.get("thought_level")
                if not isinstance(raw_tl, str) or raw_tl not in ALLOWED_THOUGHT_LEVELS:
                    add_error(
                        "INVALID_THOUGHT_LEVEL",
                        f"{label}: target.options.thought_level must be one of {sorted(ALLOWED_THOUGHT_LEVELS)} (got {raw_tl!r}).",
                        index=idx,
                    )
                    thought_level = ""
                else:
                    thought_level = raw_tl

            if thought_level == "xhigh" and model_str not in XHIGH_COMPATIBLE_MODELS:
                add_error(
                    "INCOMPATIBLE_XHIGH_MODEL",
                    f"{label}: thought_level='xhigh' is valid only on {sorted(XHIGH_COMPATIBLE_MODELS)} (rejected on model {model_str!r}).",
                    index=idx,
                    model=model_str,
                )

        metadata = metadata_early
        raw_depth = item.get("depth") if "depth" in item else raw_item.get("depth", metadata.get("depth"))
        eff_depth = 1
        if raw_depth is not None:
            if not is_strict_int(raw_depth) or raw_depth < 1 or raw_depth > 2:
                add_error(
                    "DELEGATION_DEPTH_EXCEEDED",
                    f"{label}: delegation depth={raw_depth!r} must be 1 or 2.",
                    index=idx,
                    depth=raw_depth,
                )
                if is_strict_int(raw_depth):
                    eff_depth = raw_depth
            else:
                eff_depth = raw_depth

        raw_isolation = item.get("isolation") if "isolation" in item else raw_item.get("isolation")
        raw_workspace = item.get("Workspace") if "Workspace" in item else raw_item.get("Workspace")
        if eff_depth == 2 and (
            (isinstance(raw_isolation, str) and raw_isolation.strip().lower() == "worktree")
            or (isinstance(raw_workspace, str) and raw_workspace.strip().lower() == "branch")
        ):
            add_error(
                "NESTED_WORKTREE_FORBIDDEN",
                f"{label}: isolation='worktree' or Workspace='branch' is forbidden at depth=2 (Depth-2 writers must use 'shared'/'share' inside Depth-1's worktree).",
                index=idx,
            )

        inherit_vals = [
            v
            for v in (
                item.get("inherit_cook_mode"),
                raw_item.get("inherit_cook_mode"),
                item.get("cook_mode_inherit"),
                raw_item.get("cook_mode_inherit"),
                options.get("inherit_cook_mode") if isinstance(options, dict) else None,
                metadata.get("inherit_cook_mode"),
            )
            if v is not None
        ]
        explicit_false = any(v is False or not isinstance(v, bool) for v in inherit_vals)
        explicit_true = any(v is True for v in inherit_vals) and not explicit_false
        prompt_fields = (
            item.get("task"),
            raw_item.get("task"),
            item.get("prompt"),
            raw_item.get("prompt"),
            item.get("Prompt"),
            raw_item.get("Prompt"),
            item.get("brief"),
            raw_item.get("brief"),
        )
        has_cook_prompt = any(
            isinstance(pf, str) and "full zerg cook mode" in pf.lower()
            for pf in prompt_fields
        )

        cook_active = (
            effective_force_cook
            or wrapper_cook
            or explicit_true
            or has_cook_prompt
            or _is_truthy_mode(raw_item.get("cook_mode", False))
            or _is_truthy_mode(item.get("cook_mode", False))
            or (
                isinstance(options, dict)
                and _is_truthy_mode(options.get("cook_mode", False))
            )
            or _is_truthy_mode(metadata.get("cook_mode", False))
        )

        if cook_active:
            any_item_cook_active = True
            if explicit_false or not (explicit_true or has_cook_prompt):
                add_error(
                    "MISSING_COOK_MODE_INHERITANCE",
                    f"{label}: active Cook Mode requires inherit_cook_mode=True or 'FULL ZERG COOK MODE' in the task prompt.",
                    index=idx,
                )
            non_empty_prompts = [
                pf for pf in prompt_fields if isinstance(pf, str) and pf.strip()
            ]
            if non_empty_prompts:
                combined_prompt = "\n".join(non_empty_prompts)
                has_read_instr = bool(
                    re.search(r"\bread(?:_file|ing)?\b", combined_prompt, re.IGNORECASE)
                )
                has_exact_zerg_md = bool(
                    re.search(
                        r"(?<![\{A-Za-z0-9_~.:/\\])(?:[A-Za-z]:[/\\]|/)(?:[^\s`\"'<>\{\}]+[/\\])?zerg[/\\]skill\.md\b",
                        combined_prompt,
                        re.IGNORECASE,
                    )
                )
                has_exact_relentless_md = bool(
                    re.search(
                        r"(?<![\{A-Za-z0-9_~.:/\\])(?:[A-Za-z]:[/\\]|/)(?:[^\s`\"'<>\{\}]+[/\\])?relentless-goal[/\\]skill\.md\b",
                        combined_prompt,
                        re.IGNORECASE,
                    )
                )
                if not (has_read_instr and has_exact_zerg_md and has_exact_relentless_md):
                    add_error(
                        "MISSING_DIRECT_SKILL_FILE_PATH",
                        f"{label}: active Cook Mode prompts must instruct the subagent to read SKILL.md directly and pass exact absolute paths to both zerg/SKILL.md and relentless-goal/SKILL.md.",
                        index=idx,
                    )
        elif explicit_false:
            add_error(
                "COOK_MODE_INHERITANCE_VIOLATION",
                f"{label}: inherit_cook_mode/cook_mode_inherit must be a boolean when set.",
                index=idx,
            )

        quality_active = (
            cook_active
            or effective_force_quality
            or wrapper_quality
            or _is_truthy_mode(raw_item.get("quality_mode", False))
            or _is_truthy_mode(item.get("quality_mode", False))
            or (
                isinstance(options, dict)
                and _is_truthy_mode(options.get("quality_mode", False))
            )
            or _is_truthy_mode(metadata.get("quality_mode", False))
        )

        if "role" in item and item["role"] is not None:
            raw_role = item["role"]
        elif "role" in raw_item and raw_item["role"] is not None:
            raw_role = raw_item["role"]
        elif is_native_subagent:
            raw_role = "research" if item["TypeName"].strip() == "research" else "general"
        else:
            raw_role = None

        if raw_role is None:
            role = ""
        elif not isinstance(raw_role, str):
            add_error(
                "INVALID_DELEGATION_ROLE",
                f"{label}: role={raw_role!r} must be a string in {sorted(ALLOWED_T3_ROLES)}.",
                index=idx,
                role=raw_role,
            )
            role = ""
        else:
            role = raw_role.strip().lower()
            if not role or role not in ALLOWED_T3_ROLES:
                add_error(
                    "INVALID_DELEGATION_ROLE",
                    f"{label}: role={raw_role!r} is invalid; T3 delegate_task requires one of {sorted(ALLOWED_T3_ROLES)}.",
                    index=idx,
                    role=raw_role,
                )

        is_non_research = role in QUALITY_STRICT_ROLES or (
            role != "research" and quality_active
        )

        if quality_active and is_non_research:
            role_display = role or "unspecified"
            if thought_level == "low":
                add_error(
                    "QUALITY_MODE_LOW_THOUGHT",
                    f"{label}: thought_level='low' is rejected for non-research role {role_display!r} when quality_mode or cook_mode is active.",
                    index=idx,
                    role=role_display,
                )
            if model_str and "flash" in model_str.lower():
                add_error(
                    "QUALITY_MODE_FLASH_MODEL",
                    f"{label}: flash model {model_str!r} is rejected for non-research role {role_display!r} when quality_mode or cook_mode is active.",
                    index=idx,
                    role=role_display,
                    model=model_str,
                )

        raw_exec_mode = item.get("mode") if "mode" in item else raw_item.get("mode")
        if (
            cook_active
            and len(payloads) >= 2
            and isinstance(raw_exec_mode, str)
            and raw_exec_mode.strip().lower() == "sync"
        ):
            add_error(
                "SYNC_WAVE_SERIALIZATION",
                f"{label}: mode='sync' serializes a {len(payloads)}-worker Cook Mode wave; use mode='async'.",
                index=idx,
            )

    effective_cook_mode = bool(
        effective_force_cook or wrapper_cook or any_item_cook_active
    )
    effective_mw = wrapper_multi_workstream or any_item_multi_workstream
    effective_epw = wrapper_expected_parallel_width
    if effective_epw is None and item_expected_widths:
        effective_epw = max(item_expected_widths)

    if len(payloads) >= 1 and not has_invalid_fanout_config:
        cook_parallel_required = effective_cook_mode and (
            effective_mw or (effective_epw is not None and effective_epw >= 2)
        )
        min_fanout_required = valid_min_fanout is not None and valid_min_fanout >= 2

        if cook_parallel_required or min_fanout_required:
            if len(payloads) == 1:
                exempt_single = (
                    not effective_mw
                    and len(parsed_items_for_exemption) == 1
                    and _is_exempt_single_cook_worker(*parsed_items_for_exemption[0])
                )
                if not exempt_single:
                    req_width = max(
                        valid_min_fanout or 1,
                        (effective_epw or 1) if effective_cook_mode else 1,
                        2 if (effective_cook_mode and effective_mw) else 1,
                    )
                    add_error(
                        "SINGLE_SUBAGENT_COOK_BOTTLENECK",
                        f"Single-subagent delegation bottleneck detected (payload_count=1, required>={req_width}); "
                        "fan out parallel emulated_antigravity workers across independent workstreams (only single-file remediation, single-file synthesis, or L5 blind skeptic may run as a single worker).",
                        payload_count=1,
                        required_fanout=req_width,
                    )
            else:
                required_width = max(
                    valid_min_fanout
                    if (min_fanout_required and valid_min_fanout is not None)
                    else 1,
                    effective_epw
                    if (
                        effective_cook_mode
                        and effective_epw is not None
                        and effective_epw >= 2
                    )
                    else 1,
                )
                if len(payloads) < required_width:
                    add_error(
                        "SINGLE_SUBAGENT_COOK_BOTTLENECK",
                        f"Delegation fanout {len(payloads)} is below required parallel width {required_width}.",
                        payload_count=len(payloads),
                        required_fanout=required_width,
                    )

    ok = len(errors) == 0
    return {
        "ok": ok,
        "valid": ok,
        "subcommand": "delegation",
        "payload_count": len(payloads),
        "errors": errors,
        "warnings": warnings,
        "diagnostics": diagnostics,
    }


def _is_non_production_file(rel_posix: str) -> bool:
    parts = rel_posix.split("/")
    for directory in parts[:-1]:
        if directory.lower() in NON_PROD_DIR_NAMES:
            return True
    filename = parts[-1].lower()
    if filename == "conftest.py":
        return True
    for ext in (".py", ".luau", ".lua"):
        if filename.endswith(ext):
            stem = filename[: -len(ext)]
            if (
                stem.startswith("test_")
                or stem.endswith("_test")
                or stem.startswith("spec_")
                or stem.endswith("_spec")
                or stem.startswith("bench_")
                or stem.endswith("_bench")
                or stem.startswith("benchmark_")
                or stem.endswith("_benchmark")
            ):
                return True
    for marker in (".test.", ".spec.", ".bench.", ".benchmark."):
        if marker in filename:
            return True
    return False


def _tokenize_ts_source(source: str) -> tuple[str, list[str]]:
    out: list[str] = []
    string_pool: list[str] = []
    brace_stack: list[str] = []
    last_sig_token = ""
    i = 0
    n = len(source)

    while i < n:
        ch = source[i]
        if ch.isspace():
            out.append(ch)
            i += 1
            continue
        if source.startswith("//", i):
            nl = source.find("\n", i + 2)
            i = n if nl == -1 else nl
            out.append(" ")
            continue
        if source.startswith("/*", i):
            end = source.find("*/", i + 2)
            i = n if end == -1 else end + 2
            out.append(" ")
            continue
        if ch in ('"', "'"):
            quote = ch
            i += 1
            chars: list[str] = []
            while i < n:
                if source[i] == "\\" and i + 1 < n:
                    chars.append(source[i + 1])
                    i += 2
                elif source[i] == quote:
                    i += 1
                    break
                elif source[i] == "\n":
                    break
                else:
                    chars.append(source[i])
                    i += 1
            idx = len(string_pool)
            string_pool.append("".join(chars))
            out.append(f'"__ZSTR_{idx}__"')
            last_sig_token = "__STR__"
            continue
        if ch == "`":
            i += 1
            chars = []
            has_interp = False
            while i < n:
                if source[i] == "\\" and i + 1 < n:
                    chars.append(source[i + 1])
                    i += 2
                elif source.startswith("${", i):
                    has_interp = True
                    brace_stack.append("tpl")
                    out.append(" ( ")
                    last_sig_token = "("
                    i += 2
                    break
                elif source[i] == "`":
                    i += 1
                    if not has_interp:
                        idx = len(string_pool)
                        string_pool.append("".join(chars))
                        out.append(f'"__ZSTR_{idx}__"')
                    else:
                        out.append('""')
                    last_sig_token = "__STR__"
                    break
                else:
                    chars.append(source[i])
                    i += 1
            continue
        if ch == "{":
            brace_stack.append("code")
            out.append("{")
            last_sig_token = "{"
            i += 1
            continue
        if ch == "}":
            if brace_stack and brace_stack[-1] == "tpl":
                brace_stack.pop()
                out.append(" ) ")
                i += 1
                while i < n:
                    if source[i] == "\\" and i + 1 < n:
                        i += 2
                    elif source.startswith("${", i):
                        brace_stack.append("tpl")
                        out.append(" ( ")
                        last_sig_token = "("
                        i += 2
                        break
                    elif source[i] == "`":
                        i += 1
                        out.append('""')
                        last_sig_token = "__STR__"
                        break
                    else:
                        i += 1
            else:
                if brace_stack:
                    brace_stack.pop()
                out.append("}")
                last_sig_token = "}"
                i += 1
            continue
        if ch == "/":
            if last_sig_token in TS_REGEX_PRECEDERS:
                j = i + 1
                in_class = False
                matched_regex = False
                while j < n and source[j] != "\n":
                    if source[j] == "\\" and j + 1 < n:
                        j += 2
                    elif source[j] == "[":
                        in_class = True
                        j += 1
                    elif source[j] == "]":
                        in_class = False
                        j += 1
                    elif source[j] == "/" and not in_class:
                        j += 1
                        while j < n and source[j].isalpha():
                            j += 1
                        out.append(" __REGEX__ ")
                        last_sig_token = "__REGEX__"
                        i = j
                        matched_regex = True
                        break
                    else:
                        j += 1
                if matched_regex:
                    continue
            out.append("/")
            last_sig_token = "/"
            i += 1
            continue
        if ch.isalpha() or ch in ("_", "$"):
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in ("_", "$")):
                j += 1
            word = source[i:j]
            out.append(word)
            last_sig_token = word
            i = j
            continue
        if ch.isdigit():
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in (".", "_")):
                j += 1
            out.append(source[i:j])
            last_sig_token = "__NUM__"
            i = j
            continue
        out.append(ch)
        last_sig_token = ch
        i += 1

    return "".join(out), string_pool


def _strip_ts_comments(source: str) -> str:
    sanitized, _ = _tokenize_ts_source(source)
    return TS_PLACEHOLDER_RE.sub("", sanitized)


def _extract_ts_specifiers(source: str) -> list[str]:
    sanitized, string_pool = _tokenize_ts_source(source)
    specs: list[str] = []
    for regex in (
        TS_FROM_RE,
        TS_SIDE_EFFECT_IMPORT_RE,
        TS_DYNAMIC_IMPORT_RE,
        TS_REQUIRE_RE,
    ):
        for match in regex.finditer(sanitized):
            tok = match.group(1)
            m_idx = TS_PLACEHOLDER_RE.fullmatch(tok)
            if m_idx is not None:
                pool_idx = int(m_idx.group(1))
                if 0 <= pool_idx < len(string_pool):
                    specs.append(string_pool[pool_idx])
    return specs


def _resolve_ts_specifier(
    specifier: str,
    caller_file: Path,
    root_dir: Path,
    src_dir: Path,
    code_files_set: set[Path],
) -> set[Path]:
    matched: set[Path] = set()
    spec = specifier.strip().split("?", 1)[0].split("#", 1)[0]
    if not spec:
        return matched

    candidate_bases: list[Path] = []
    if spec.startswith("."):
        candidate_bases.append((caller_file.parent / spec).resolve())
    elif spec.startswith("@/") or spec.startswith("~/"):
        sub = spec[2:]
        candidate_bases.append((src_dir / sub).resolve())
        candidate_bases.append((root_dir / sub).resolve())
    else:
        candidate_bases.append((src_dir / spec).resolve())
        candidate_bases.append((root_dir / spec).resolve())

    ts_js_try_exts = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
    ext_remap = {
        ".js": (".ts", ".tsx", ".js", ".jsx"),
        ".jsx": (".tsx", ".jsx"),
        ".mjs": (".mts", ".ts", ".mjs"),
        ".cjs": (".cts", ".ts", ".cjs"),
    }

    for base in candidate_bases:
        if base in code_files_set:
            matched.add(base)
        suffix = base.suffix.lower()
        if suffix in ext_remap:
            stem_path = base.with_suffix("")
            for alt_ext in ext_remap[suffix]:
                cand = Path(f"{stem_path}{alt_ext}").resolve()
                if cand in code_files_set:
                    matched.add(cand)
        for ext in ts_js_try_exts:
            cand = Path(f"{base}{ext}").resolve()
            if cand in code_files_set:
                matched.add(cand)
            idx_cand = (base / f"index{ext}").resolve()
            if idx_cand in code_files_set:
                matched.add(idx_cand)
    return matched


def _match_lua_long_bracket(source: str, pos: int) -> tuple[int, int] | None:
    n = len(source)
    if pos >= n or source[pos] != "[":
        return None
    j = pos + 1
    while j < n and source[j] == "=":
        j += 1
    if j < n and source[j] == "[":
        return (j - pos - 1, j + 1)
    return None


def _tokenize_lua_source(source: str) -> tuple[str, list[str]]:
    out: list[str] = []
    string_pool: list[str] = []
    brace_stack: list[str] = []
    i = 0
    n = len(source)

    while i < n:
        ch = source[i]
        if ch.isspace():
            out.append(ch)
            i += 1
            continue
        if source.startswith("--", i):
            lb = _match_lua_long_bracket(source, i + 2)
            if lb is not None:
                eq_count, body_start = lb
                close_seq = "]" + ("=" * eq_count) + "]"
                end_idx = source.find(close_seq, body_start)
                i = n if end_idx == -1 else end_idx + len(close_seq)
            else:
                nl = source.find("\n", i + 2)
                i = n if nl == -1 else nl
            out.append(" ")
            continue
        if ch == "[":
            lb = _match_lua_long_bracket(source, i)
            if lb is not None:
                eq_count, body_start = lb
                close_seq = "]" + ("=" * eq_count) + "]"
                end_idx = source.find(close_seq, body_start)
                if end_idx == -1:
                    raw_val = source[body_start:]
                    i = n
                else:
                    raw_val = source[body_start:end_idx]
                    i = end_idx + len(close_seq)
                if raw_val.startswith("\r\n"):
                    raw_val = raw_val[2:]
                elif raw_val.startswith("\n"):
                    raw_val = raw_val[1:]
                idx = len(string_pool)
                string_pool.append(raw_val)
                out.append(f'"__LSTR_{idx}__"')
                continue
        if ch in ('"', "'"):
            quote = ch
            i += 1
            chars: list[str] = []
            while i < n:
                if source[i] == "\\" and i + 1 < n:
                    chars.append(source[i + 1])
                    i += 2
                elif source[i] == quote:
                    i += 1
                    break
                elif source[i] == "\n":
                    break
                else:
                    chars.append(source[i])
                    i += 1
            idx = len(string_pool)
            string_pool.append("".join(chars))
            out.append(f'"__LSTR_{idx}__"')
            continue
        if ch == "`":
            i += 1
            chars = []
            has_interp = False
            while i < n:
                if source[i] == "\\" and i + 1 < n:
                    chars.append(source[i + 1])
                    i += 2
                elif source[i] == "{":
                    has_interp = True
                    brace_stack.append("tpl")
                    out.append(" ( ")
                    i += 1
                    break
                elif source[i] == "`":
                    i += 1
                    if not has_interp:
                        idx = len(string_pool)
                        string_pool.append("".join(chars))
                        out.append(f'"__LSTR_{idx}__"')
                    else:
                        out.append('""')
                    break
                else:
                    chars.append(source[i])
                    i += 1
            continue
        if ch == "{":
            brace_stack.append("code")
            out.append("{")
            i += 1
            continue
        if ch == "}":
            if brace_stack and brace_stack[-1] == "tpl":
                brace_stack.pop()
                out.append(" ) ")
                i += 1
                while i < n:
                    if source[i] == "\\" and i + 1 < n:
                        i += 2
                    elif source[i] == "{":
                        brace_stack.append("tpl")
                        out.append(" ( ")
                        i += 1
                        break
                    elif source[i] == "`":
                        i += 1
                        out.append('""')
                        break
                    else:
                        i += 1
            else:
                if brace_stack:
                    brace_stack.pop()
                out.append("}")
                i += 1
            continue
        out.append(ch)
        i += 1

    return "".join(out), string_pool


def _probe_lua_base(
    base: Path,
    lua_files_set: set[Path],
    src_dir: Path,
    root_dir: Path,
) -> set[Path]:
    hits: set[Path] = set()
    resolved_base = base.resolve()
    if resolved_base in lua_files_set:
        hits.add(resolved_base)
    for ext in (".luau", ".lua", ".server.luau", ".client.luau", ".server.lua", ".client.lua"):
        cand = Path(f"{resolved_base}{ext}").resolve()
        if cand in lua_files_set:
            hits.add(cand)
    for init_name in ("init.luau", "init.lua"):
        init_cand = (resolved_base / init_name).resolve()
        if init_cand in lua_files_set:
            hits.add(init_cand)
    for anchor in (src_dir, root_dir):
        try:
            rel_parts = resolved_base.relative_to(anchor).parts
        except ValueError:
            continue
        for depth_idx in range(1, len(rel_parts)):
            anc_dir = anchor.joinpath(*rel_parts[:depth_idx])
            for init_name in ("init.luau", "init.lua"):
                inter_init = (anc_dir / init_name).resolve()
                if inter_init in lua_files_set:
                    hits.add(inter_init)
    return hits


def _resolve_lua_string_spec(
    specifier: str,
    caller_file: Path,
    root_dir: Path,
    src_dir: Path,
    lua_files_set: set[Path],
) -> set[Path]:
    matched: set[Path] = set()
    spec = specifier.strip().split("?", 1)[0].split("#", 1)[0]
    if not spec:
        return matched

    is_init_caller = caller_file.name.lower() in {
        "init.lua",
        "init.luau",
        "init.server.lua",
        "init.server.luau",
        "init.client.lua",
        "init.client.luau",
    }
    candidate_bases: list[Path] = []
    norm_slash = spec.replace("\\", "/")

    if norm_slash.startswith("./") or norm_slash.startswith("../") or norm_slash in {".", ".."}:
        candidate_bases.append((caller_file.parent / norm_slash).resolve())
    elif norm_slash == "@self" or norm_slash.startswith("@self/"):
        sub = norm_slash[6:] if norm_slash.startswith("@self/") else ""
        candidate_bases.append((caller_file.parent / sub).resolve())
        if not is_init_caller:
            candidate_bases.append((caller_file.with_suffix("") / sub).resolve())
    elif norm_slash.startswith("@/") or norm_slash.startswith("~/"):
        sub = norm_slash[2:]
        candidate_bases.append((src_dir / sub).resolve())
        candidate_bases.append((root_dir / sub).resolve())
    elif norm_slash.startswith("@"):
        parts = [p for p in norm_slash[1:].split("/") if p]
        if parts:
            candidate_bases.append(src_dir.joinpath(*parts).resolve())
            candidate_bases.append(root_dir.joinpath(*parts).resolve())
            if len(parts) >= 2:
                sub_parts = parts[1:]
                candidate_bases.append(src_dir.joinpath(*sub_parts).resolve())
                candidate_bases.append(root_dir.joinpath(*sub_parts).resolve())
                if sub_parts[0].lower() in ROBLOX_SERVICE_ROOTS and len(sub_parts) >= 2:
                    candidate_bases.append(src_dir.joinpath(*sub_parts[1:]).resolve())
                    candidate_bases.append(root_dir.joinpath(*sub_parts[1:]).resolve())
    else:
        candidate_bases.append((caller_file.parent / norm_slash).resolve())
        candidate_bases.append((src_dir / norm_slash).resolve())
        candidate_bases.append((root_dir / norm_slash).resolve())
        if "." in norm_slash and not norm_slash.lower().endswith((".lua", ".luau")):
            dotted_slash = norm_slash.replace(".", "/")
            candidate_bases.append((caller_file.parent / dotted_slash).resolve())
            candidate_bases.append((src_dir / dotted_slash).resolve())
            candidate_bases.append((root_dir / dotted_slash).resolve())

    for base in candidate_bases:
        matched.update(_probe_lua_base(base, lua_files_set, src_dir, root_dir))
    return matched


def _resolve_lua_instance_expr(
    expr: str,
    string_pool: list[str],
    caller_file: Path,
    root_dir: Path,
    src_dir: Path,
    lua_files_set: set[Path],
) -> set[Path]:
    matched: set[Path] = set()
    cleaned = expr.strip()
    if not cleaned or LUA_PLACEHOLDER_RE.fullmatch(cleaned.strip('"')):
        return matched

    def _sub_method(m: re.Match[str]) -> str:
        p_idx = int(m.group(1))
        if 0 <= p_idx < len(string_pool):
            return f".{string_pool[p_idx].strip()}"
        return ""

    normalized = re.sub(
        r'\s*:\s*(?:GetService|WaitForChild|FindFirstChild)\s*\(\s*"__LSTR_(\d+)__"[^)]*\)',
        _sub_method,
        cleaned,
    )
    normalized = re.sub(
        r'\s*\[\s*"__LSTR_(\d+)__"\s*\]',
        _sub_method,
        normalized,
    )
    tokens = [t.strip() for t in normalized.split(".") if t.strip()]
    if not tokens or not all(re.fullmatch(r"[A-Za-z0-9_-]+", t) for t in tokens):
        return matched

    is_init_caller = caller_file.name.lower() in {
        "init.lua",
        "init.luau",
        "init.server.lua",
        "init.server.luau",
        "init.client.lua",
        "init.client.luau",
    }
    if tokens[0] == "script":
        cur: Path = caller_file.parent if is_init_caller else caller_file
        at_file_self = not is_init_caller
        for seg in tokens[1:]:
            if seg == "Parent":
                cur = cur.parent
                at_file_self = False
            else:
                if at_file_self:
                    cur = cur.with_suffix("") / seg
                    at_file_self = False
                else:
                    cur = cur / seg
        matched.update(_probe_lua_base(cur, lua_files_set, src_dir, root_dir))
        return matched

    chain = tokens[1:] if tokens[0] == "game" else tokens
    if not chain:
        return matched
    chain_variants: list[list[str]] = [chain]
    if chain[0].lower() in ROBLOX_SERVICE_ROOTS and len(chain) >= 2:
        chain_variants.append(chain[1:])
    for c_parts in chain_variants:
        matched.update(
            _probe_lua_base(src_dir.joinpath(*c_parts), lua_files_set, src_dir, root_dir)
        )
        matched.update(
            _probe_lua_base(root_dir.joinpath(*c_parts), lua_files_set, src_dir, root_dir)
        )
    return matched


def _extract_lua_references(
    caller_file: Path,
    source: str,
    root_dir: Path,
    src_dir: Path,
    lua_files_set: set[Path],
) -> set[Path]:
    refs: set[Path] = set()
    sanitized, string_pool = _tokenize_lua_source(source)
    for match in LUA_STR_CALL_RE.finditer(sanitized):
        m_idx = LUA_PLACEHOLDER_RE.fullmatch(match.group(1))
        if m_idx is not None:
            pool_idx = int(m_idx.group(1))
            if 0 <= pool_idx < len(string_pool):
                refs.update(
                    _resolve_lua_string_spec(
                        string_pool[pool_idx],
                        caller_file,
                        root_dir,
                        src_dir,
                        lua_files_set,
                    )
                )
    for call_match in LUA_CALL_OPEN_RE.finditer(sanitized):
        start_inner = call_match.end()
        depth = 1
        j = start_inner
        n = len(sanitized)
        while j < n and depth > 0:
            if sanitized[j] == "(":
                depth += 1
            elif sanitized[j] == ")":
                depth -= 1
            j += 1
        if depth == 0:
            inner_expr = sanitized[start_inner : j - 1].strip()
            refs.update(
                _resolve_lua_instance_expr(
                    inner_expr,
                    string_pool,
                    caller_file,
                    root_dir,
                    src_dir,
                    lua_files_set,
                )
            )
    return refs


def _resolve_py_dotted(
    dotted: str, module_index: dict[str, set[Path]]
) -> set[Path]:
    hits: set[Path] = set()
    parts = [p for p in dotted.split(".") if p]
    for i in range(len(parts), 0, -1):
        prefix = ".".join(parts[:i])
        if prefix in module_index:
            hits.update(module_index[prefix])
    return hits


def _extract_py_references(
    caller_file: Path,
    source: str,
    module_index: dict[str, set[Path]],
    py_files_set: set[Path],
) -> set[Path]:
    refs: set[Path] = set()

    def check_fs_base(base_dir: Path, rel_parts: list[str]) -> None:
        base_init = (base_dir / "__init__.py").resolve()
        if base_init in py_files_set:
            refs.add(base_init)
        for depth_idx in range(1, len(rel_parts)):
            inter_init = (
                base_dir.joinpath(*rel_parts[:depth_idx]) / "__init__.py"
            ).resolve()
            if inter_init in py_files_set:
                refs.add(inter_init)
        target_base = base_dir.joinpath(*rel_parts) if rel_parts else base_dir
        mod_file = Path(f"{target_base}.py").resolve()
        if mod_file in py_files_set:
            refs.add(mod_file)
        pkg_init = (target_base / "__init__.py").resolve()
        if pkg_init in py_files_set:
            refs.add(pkg_init)

    def resolve_relative_spec(
        raw_spec: str, *, anchor_is_module_name: bool = False, explicit_pkg: str | None = None
    ) -> None:
        dots = len(raw_spec) - len(raw_spec.lstrip("."))
        rem_parts = [p for p in raw_spec[dots:].split(".") if p]
        if explicit_pkg:
            pkg_parts = [p for p in explicit_pkg.split(".") if p]
            climb = dots - 1
            if climb <= len(pkg_parts):
                base_parts = pkg_parts[: len(pkg_parts) - climb] if climb > 0 else pkg_parts
                combined = ".".join(base_parts + rem_parts)
                if combined:
                    refs.update(_resolve_py_dotted(combined, module_index))
        anc = caller_file if (anchor_is_module_name and caller_file.name != "__init__.py") else caller_file.parent
        valid_anc = True
        for _ in range(dots - 1):
            if anc.parent == anc:
                valid_anc = False
                break
            anc = anc.parent
        if valid_anc:
            check_fs_base(anc, rem_parts)

    parsed_ast = False
    try:
        tree = ast.parse(source, filename=str(caller_file))
        parsed_ast = True
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    refs.update(_resolve_py_dotted(alias.name, module_index))
                    check_fs_base(caller_file.parent, alias.name.split("."))
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    anc = caller_file.parent
                    valid_anc = True
                    for _ in range(node.level - 1):
                        if anc.parent == anc:
                            valid_anc = False
                            break
                        anc = anc.parent
                    if valid_anc:
                        mod_parts = node.module.split(".") if node.module else []
                        if mod_parts:
                            check_fs_base(anc, mod_parts)
                        for alias in node.names:
                            if alias.name != "*":
                                check_fs_base(anc, mod_parts + [alias.name])
                else:
                    if node.module:
                        refs.update(_resolve_py_dotted(node.module, module_index))
                        check_fs_base(caller_file.parent, node.module.split("."))
                        for alias in node.names:
                            if alias.name != "*":
                                refs.update(
                                    _resolve_py_dotted(
                                        f"{node.module}.{alias.name}", module_index
                                    )
                                )
                                check_fs_base(
                                    caller_file.parent,
                                    node.module.split(".") + [alias.name],
                                )
            elif isinstance(node, ast.Call):
                fn_name = None
                if isinstance(node.func, ast.Name):
                    fn_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    fn_name = node.func.attr
                if fn_name in ("import_module", "__import__") and node.args:
                    arg0 = node.args[0]
                    if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                        mod_str = arg0.value.strip()
                        pkg_arg = node.args[1] if len(node.args) >= 2 else None
                        for kw in node.keywords:
                            if kw.arg == "package":
                                pkg_arg = kw.value
                        if mod_str.startswith("."):
                            is_dunder_name = (
                                isinstance(pkg_arg, ast.Name) and pkg_arg.id == "__name__"
                            )
                            explicit_pkg = (
                                pkg_arg.value
                                if isinstance(pkg_arg, ast.Constant)
                                and isinstance(pkg_arg.value, str)
                                else None
                            )
                            resolve_relative_spec(
                                mod_str,
                                anchor_is_module_name=is_dunder_name,
                                explicit_pkg=explicit_pkg,
                            )
                        elif mod_str:
                            refs.update(_resolve_py_dotted(mod_str, module_index))
                            check_fs_base(caller_file.parent, mod_str.split("."))
    except SyntaxError:
        for match in PY_FALLBACK_IMPORT_RE.finditer(source):
            mod = match.group(1) or match.group(2)
            if mod:
                refs.update(_resolve_py_dotted(mod, module_index))

    if not parsed_ast:
        for match in PY_DYNAMIC_IMPORT_RE.finditer(source):
            dyn_spec = match.group(1)
            if dyn_spec.startswith("."):
                resolve_relative_spec(dyn_spec)
            else:
                refs.update(_resolve_py_dotted(dyn_spec, module_index))

    return refs


def find_orphan_modules(
    root_dir: Path,
    src_arg: str,
    entrypoints: list[str] | None = None,
    *,
    fail_on_empty: bool = False,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    entrypoints = entrypoints or []

    root_resolved = root_dir.resolve()
    if not root_resolved.is_dir():
        errors.append(f"[INVALID_ROOT] Root directory does not exist: {root_dir}")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "orphans",
            "orphans": [],
            "errors": errors,
            "warnings": warnings,
        }

    src_candidate = Path(src_arg)
    src_resolved = (
        src_candidate.resolve()
        if src_candidate.is_absolute()
        else (root_resolved / src_candidate).resolve()
    )
    if not src_resolved.is_dir():
        errors.append(f"[INVALID_SRC] Source directory does not exist: {src_arg}")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "orphans",
            "orphans": [],
            "errors": errors,
            "warnings": warnings,
        }

    try:
        src_resolved.relative_to(root_resolved)
    except ValueError:
        errors.append(
            f"[SRC_OUTSIDE_ROOT] Source directory {src_arg!r} resolves outside --root {root_dir}."
        )
        return {
            "ok": False,
            "valid": False,
            "subcommand": "orphans",
            "orphans": [],
            "errors": errors,
            "warnings": warnings,
        }

    entry_paths: set[Path] = set()
    entry_norm_strings: set[str] = set()
    for raw_entry in entrypoints:
        norm_e = normalize_repo_path(raw_entry)
        if norm_e:
            entry_norm_strings.add(norm_e)
        ep = Path(raw_entry)
        if ep.is_absolute():
            entry_paths.add(ep.resolve())
        else:
            entry_paths.add((root_resolved / ep).resolve())
            entry_paths.add((src_resolved / ep).resolve())

    all_code_files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root_resolved):
        dirnames[:] = [
            d for d in sorted(dirnames) if d not in IGNORED_WALK_DIRS
        ]
        for fname in sorted(filenames):
            fpath = (Path(dirpath) / fname).resolve()
            try:
                fpath.relative_to(root_resolved)
            except ValueError:
                continue
            if fpath.suffix.lower() in ALL_CODE_EXTS:
                all_code_files.append(fpath)

    code_files_set = set(all_code_files)
    for ep_cand in sorted(entry_paths):
        if ep_cand.is_file() and ep_cand.suffix.lower() in ALL_CODE_EXTS:
            try:
                ep_cand.relative_to(root_resolved)
            except ValueError:
                continue
            if ep_cand not in code_files_set:
                all_code_files.append(ep_cand)
                code_files_set.add(ep_cand)

    py_files_set = {p for p in all_code_files if p.suffix.lower() in PY_EXTS}
    lua_files_set = {p for p in all_code_files if p.suffix.lower() in LUA_EXTS}

    # Build Python dotted module lookup from both --root and --src perspectives
    py_module_index: dict[str, set[Path]] = {}

    def register_py_basis(file_path: Path, basis: Path) -> None:
        try:
            rel = file_path.relative_to(basis)
        except ValueError:
            return
        parts = list(rel.parts)
        if not parts:
            return
        if parts[-1] == "__init__.py":
            mod_parts = parts[:-1]
        else:
            mod_parts = parts[:-1] + [parts[-1][:-3]]
        if mod_parts:
            dotted = ".".join(mod_parts)
            py_module_index.setdefault(dotted, set()).add(file_path)

    for py_file in py_files_set:
        register_py_basis(py_file, root_resolved)
        register_py_basis(py_file, src_resolved)

    explicit_entry_files: set[Path] = set()
    for fpath in all_code_files:
        try:
            rel_to_root = fpath.relative_to(root_resolved).as_posix()
        except ValueError:
            continue
        try:
            rel_to_src = fpath.relative_to(src_resolved).as_posix()
        except ValueError:
            rel_to_src = None
        if (
            fpath in entry_paths
            or rel_to_root in entry_norm_strings
            or (rel_to_src is not None and rel_to_src in entry_norm_strings)
        ):
            explicit_entry_files.add(fpath)

    # Determine candidate production modules under --src
    candidate_modules: list[Path] = []
    for fpath in all_code_files:
        try:
            rel_to_src = fpath.relative_to(src_resolved).as_posix()
            rel_to_root = fpath.relative_to(root_resolved).as_posix()
        except ValueError:
            continue

        lower_name = fpath.name.lower()
        # Skip TypeScript ambient declaration files
        if lower_name.endswith((".d.ts", ".d.mts", ".d.cts")):
            continue
        # Skip package root initializers (__init__.py, __main__.py, init.lua, init.luau)
        if fpath.name in {"__init__.py", "__main__.py"} or lower_name in {
            "init.lua",
            "init.luau",
        }:
            continue
        # Skip explicit entrypoints
        if fpath in explicit_entry_files:
            continue
        # Skip tests and benchmarks
        if _is_non_production_file(rel_to_root) or _is_non_production_file(rel_to_src):
            continue
        candidate_modules.append(fpath)

    # Scan all production files (plus explicit --entry files even under spec/bench/tests) for references
    prod_Inbound_callers: dict[Path, set[Path]] = {c: set() for c in candidate_modules}
    adj: dict[Path, set[Path]] = {}

    for caller in all_code_files:
        try:
            rel_root = caller.relative_to(root_resolved).as_posix()
        except ValueError:
            continue
        if caller not in explicit_entry_files and _is_non_production_file(rel_root):
            continue
        try:
            source = caller.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        referenced: set[Path] = set()
        caller_ext = caller.suffix.lower()
        if caller_ext in PY_EXTS:
            referenced = _extract_py_references(
                caller, source, py_module_index, py_files_set
            )
        elif caller_ext in TS_JS_EXTS:
            specs = _extract_ts_specifiers(source)
            for spec in specs:
                referenced.update(
                    _resolve_ts_specifier(
                        spec, caller, root_resolved, src_resolved, code_files_set
                    )
                )
        elif caller_ext in LUA_EXTS:
            referenced = _extract_lua_references(
                caller, source, root_resolved, src_resolved, lua_files_set
            )

        adj[caller] = {t for t in referenced if t != caller}
        for target in referenced:
            if target != caller and target in prod_Inbound_callers:
                prod_Inbound_callers[target].add(caller)

    if len(entrypoints) > 0:
        reachable: set[Path] = set(explicit_entry_files)
        stack = list(explicit_entry_files)
        while stack:
            cur = stack.pop()
            for nxt in adj.get(cur, ()):
                if nxt not in reachable:
                    reachable.add(nxt)
                    stack.append(nxt)
        orphans = sorted(
            cand.relative_to(root_resolved).as_posix()
            for cand in candidate_modules
            if cand not in reachable
        )
    elif len(candidate_modules) == 1 and len(adj) == 1:
        orphans = []
        warnings.append(
            f"[STANDALONE_SINGLE_FILE] Treated sole production module "
            f"{candidate_modules[0].relative_to(root_resolved).as_posix()!r} as standalone entrypoint."
        )
    else:
        orphans = sorted(
            cand.relative_to(root_resolved).as_posix()
            for cand, callers in prod_Inbound_callers.items()
            if len(callers) == 0
        )

    if len(candidate_modules) == 0:
        vac_msg = (
            f"[VACUOUS_ORPHAN_SCAN] Scanned 0 candidate production modules under {src_arg!r} "
            f"(supported extensions: {sorted(ALL_CODE_EXTS)})."
        )
        if fail_on_empty:
            errors.append(vac_msg)
        else:
            warnings.append(vac_msg)

    for orphan_rel in orphans:
        errors.append(
            f"[ORPHAN_MODULE] {orphan_rel} has zero imports/references from production files."
        )

    ok = len(orphans) == 0 and len(errors) == 0
    return {
        "ok": ok,
        "valid": ok,
        "subcommand": "orphans",
        "checked_candidates": len(candidate_modules),
        "orphans": orphans,
        "errors": errors,
        "warnings": warnings,
    }


def _consume_git_quoted_path(text: str, start: int = 0) -> tuple[str, int]:
    if start >= len(text) or text[start] != '"':
        return text[start:].replace("\\", "/"), len(text)
    buf = bytearray()
    i = start + 1
    n = len(text)
    esc_map = {
        "a": 0x07,
        "b": 0x08,
        "t": 0x09,
        "n": 0x0A,
        "v": 0x0B,
        "f": 0x0C,
        "r": 0x0D,
        '"': ord('"'),
        "\\": ord("\\"),
    }
    while i < n:
        ch = text[i]
        if ch == '"':
            i += 1
            break
        if ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if nxt in "01234567":
                j = i + 1
                while j < min(i + 4, n) and text[j] in "01234567":
                    j += 1
                buf.append(int(text[i + 1 : j], 8) & 0xFF)
                i = j
            elif nxt in esc_map:
                buf.append(esc_map[nxt])
                i += 2
            else:
                buf.extend(nxt.encode("utf-8"))
                i += 2
        else:
            buf.extend(ch.encode("utf-8"))
            i += 1
    decoded = buf.decode("utf-8", errors="replace").replace("\\", "/")
    return decoded, i


def _unquote_git_path(raw: str) -> str:
    text = raw.strip()
    if len(text) >= 2 and text[0] == '"':
        decoded, _ = _consume_git_quoted_path(text, 0)
        return decoded
    return text.replace("\\", "/")


def _parse_porcelain_paths(xy: str, path_expr: str) -> list[str]:
    expr = path_expr.strip()
    if not expr:
        return []
    if "R" in xy or "C" in xy:
        if expr.startswith('"'):
            old_p, idx = _consume_git_quoted_path(expr, 0)
            if expr.startswith(" -> ", idx):
                rest = expr[idx + 4 :].strip()
                new_p = _unquote_git_path(rest)
                return [old_p, new_p]
            return [old_p]
        if " -> " in expr:
            old_raw, new_raw = expr.split(" -> ", 1)
            return [_unquote_git_path(old_raw), _unquote_git_path(new_raw)]
    return [_unquote_git_path(expr)]


def _is_valid_feature_slug(slug: str) -> bool:
    if not slug or not FEATURE_SLUG_RE.match(slug):
        return False
    if ".." in slug or slug.endswith(".") or ".lock" in slug.lower():
        return False
    return True


def build_worktree_plan(
    repo_dir: Path, feature_slug: str, *, fail_on_dirty: bool = False
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    slug = feature_slug.strip()
    if not _is_valid_feature_slug(slug):
        errors.append(
            f"[INVALID_FEATURE_SLUG] Feature slug must match ^[A-Za-z0-9][A-Za-z0-9._-]{{0,63}}$ without '..' or '.lock' (got {feature_slug!r})."
        )
        return {
            "ok": False,
            "valid": False,
            "subcommand": "worktree-plan",
            "dirty": False,
            "protected_paths": [],
            "dirty_paths": [],
            "commands": [],
            "errors": errors,
            "warnings": warnings,
        }

    repo_resolved = repo_dir.resolve()
    if not repo_resolved.is_dir():
        errors.append(f"[INVALID_REPO] Repository directory does not exist: {repo_dir}")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "worktree-plan",
            "dirty": False,
            "protected_paths": [],
            "dirty_paths": [],
            "commands": [],
            "errors": errors,
            "warnings": warnings,
        }

    proc = subprocess.run(
        ["git", "-C", str(repo_resolved), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        stderr_msg = proc.stderr.strip() or "git status --porcelain failed"
        errors.append(f"[GIT_STATUS_FAILED] {stderr_msg}")
        return {
            "ok": False,
            "valid": False,
            "subcommand": "worktree-plan",
            "dirty": False,
            "protected_paths": [],
            "dirty_paths": [],
            "commands": [],
            "errors": errors,
            "warnings": warnings,
        }

    head_proc = subprocess.run(
        ["git", "-C", str(repo_resolved), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    head_ref = head_proc.stdout.strip() if head_proc.returncode == 0 else "HEAD"

    dirty_paths: list[str] = []
    tracked_dirty: list[str] = []
    untracked_paths: list[str] = []
    seen_paths: set[str] = set()

    for line in proc.stdout.splitlines():
        if len(line) < 4:
            continue
        xy = line[:2]
        path_expr = line[3:]
        extracted = _parse_porcelain_paths(xy, path_expr)

        for p in extracted:
            if p not in seen_paths:
                seen_paths.add(p)
                dirty_paths.append(p)
            if xy == "??":
                if p not in untracked_paths:
                    untracked_paths.append(p)
            else:
                if p not in tracked_dirty:
                    tracked_dirty.append(p)

    dirty = len(dirty_paths) > 0
    repo_posix = repo_resolved.as_posix()
    wt_root_posix = (repo_resolved.parent / ".zerg-worktrees").as_posix()
    staging_wt_posix = f"{wt_root_posix}/{repo_resolved.name}-{slug}-staging"
    worker_wt_base_posix = f"{wt_root_posix}/{repo_resolved.name}-{slug}-workers"
    staging_branch = f"zerg/{slug}/staging"

    staging_commands = [
        f'git -C "{repo_posix}" worktree add -B "{staging_branch}" "{staging_wt_posix}" {head_ref}',
        f'git -C "{repo_posix}" worktree add -B "zerg/{slug}/<task-id>" "{worker_wt_base_posix}/<task-id>" "{staging_branch}"',
    ]
    apply_commands = [
        f'git -C "{repo_posix}" diff {head_ref}.."{staging_branch}" --binary | git -C "{repo_posix}" apply --check',
        f'git -C "{repo_posix}" diff {head_ref}.."{staging_branch}" --binary | git -C "{repo_posix}" apply',
    ]
    cleanup_commands = [
        f'git -C "{repo_posix}" worktree remove "{staging_wt_posix}"',
    ]

    if dirty:
        warnings.append(
            f"[DIRTY_WORKTREE] Parent checkout has {len(dirty_paths)} uncommitted/untracked entry(s); "
            f"never merge, reset, stash, or checkout inside {repo_posix}. Run all staging and worker waves in isolated worktrees."
        )
        if fail_on_dirty:
            errors.append(
                f"[DIRTY_REPO_BLOCKED] Dirty parent checkout detected with {len(dirty_paths)} path(s)."
            )

    ok = len(errors) == 0
    return {
        "ok": ok,
        "valid": ok,
        "subcommand": "worktree-plan",
        "repo": repo_posix,
        "feature": slug,
        "head": head_ref,
        "dirty": dirty,
        "protected_paths": dirty_paths,
        "dirty_paths": dirty_paths,
        "tracked_dirty_paths": tracked_dirty,
        "untracked_paths": untracked_paths,
        "staging_branch": staging_branch,
        "staging_worktree": staging_wt_posix,
        "worker_worktree_base": worker_wt_base_posix,
        "commands": staging_commands,
        "staging_commands": staging_commands,
        "apply_commands": apply_commands,
        "cleanup_commands": cleanup_commands,
        "forbidden_parent_commands": (
            [
                "git merge",
                "git apply --index",
                "git reset --hard",
                "git checkout -- .",
                "git clean -fd",
                "git stash --include-untracked",
            ]
            if dirty
            else []
        ),
        "errors": errors,
        "warnings": warnings,
    }


def _load_json_file(path_str: str, subcommand: str) -> tuple[Any, dict[str, Any] | None]:
    fpath = Path(path_str)
    if not fpath.is_file():
        err = f"[FILE_NOT_FOUND] Input file does not exist: {path_str}"
        return None, {
            "ok": False,
            "valid": False,
            "subcommand": subcommand,
            "errors": [err],
            "warnings": [],
        }
    try:
        text = fpath.read_text(encoding="utf-8")
        return json.loads(text), None
    except (OSError, json.JSONDecodeError) as exc:
        err = f"[INVALID_JSON] Failed to parse {path_str}: {exc}"
        return None, {
            "ok": False,
            "valid": False,
            "subcommand": subcommand,
            "errors": [err],
            "warnings": [],
        }


def _emit_result(result: dict[str, Any], *, as_json: bool) -> int:
    if as_json or result.get("subcommand") == "worktree-plan":
        print(json.dumps(result, indent=2))
    else:
        status_str = "PASS" if result.get("ok") else "FAIL"
        print(f"[{result.get('subcommand', 'validate')}] {status_str}")
        for warn in result.get("warnings", []):
            print(f"  WARN: {warn}")
        for err in result.get("errors", []):
            print(f"  ERROR: {err}")
    return 0 if result.get("ok") else 1


def build_arg_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        default=argparse.SUPPRESS,
        help="Emit structured JSON validation report.",
    )

    parser = argparse.ArgumentParser(
        prog="zerg_validate",
        description="Deterministic validator for ZERG task graphs, delegations, orphan modules, and git worktrees.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        default=False,
        help="Emit structured JSON validation report.",
    )

    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    p_graph = subparsers.add_parser(
        "graph",
        parents=[common],
        help="Validate a ZERG task_graph.json specification.",
    )
    p_graph.add_argument("task_graph", help="Path to task_graph.json.")
    p_graph.add_argument(
        "--cook-mode",
        action="store_true",
        default=False,
        help="Enforce active Full Zerg Cook Mode width and anti-serialization invariants on the task graph.",
    )

    p_deleg = subparsers.add_parser(
        "delegation",
        parents=[common],
        help="Validate one or a list of T3 delegate_task JSON payloads.",
    )
    p_deleg.add_argument("payloads", help="Path to payloads.json.")
    p_deleg.add_argument(
        "--quality-mode",
        action="store_true",
        default=False,
        help="Enforce active quality_mode checks against low thought_level and flash models on non-research roles.",
    )
    p_deleg.add_argument(
        "--cook-mode",
        action="store_true",
        default=False,
        help="Enforce active Full Zerg Cook Mode inheritance, model quality, and depth invariants.",
    )
    p_deleg.add_argument(
        "--min-fanout",
        dest="min_fanout",
        default=None,
        help="Require at least N parallel delegation payloads (unless len==1 is an exempt unified step).",
    )

    p_orphans = subparsers.add_parser(
        "orphans",
        parents=[common],
        help="Detect non-test, non-__init__, non-entrypoint orphan modules under --src.",
    )
    p_orphans.add_argument("--root", required=True, help="Project root directory.")
    p_orphans.add_argument(
        "--src", required=True, help="Source subdirectory (relative to --root or absolute)."
    )
    p_orphans.add_argument(
        "--entry",
        action="extend",
        nargs="+",
        default=[],
        help="Entrypoint relative paths to exclude from orphan reporting.",
    )
    p_orphans.add_argument(
        "--fail-on-empty",
        action="store_true",
        default=False,
        help="Fail with exit code 1 when 0 candidate production modules are scanned under --src.",
    )
    p_orphans.add_argument(
        "--cook-mode",
        action="store_true",
        default=False,
        help="Enforce strict Cook Mode orphan checks (implies --fail-on-empty).",
    )

    p_wt = subparsers.add_parser(
        "worktree-plan",
        parents=[common],
        help="Inspect git status --porcelain (read-only) and emit a safe git worktree staging plan.",
    )
    p_wt.add_argument("--repo", required=True, help="Git repository directory.")
    p_wt.add_argument("--feature", required=True, help="Feature slug.")
    p_wt.add_argument(
        "--fail-on-dirty",
        action="store_true",
        default=False,
        help="Return exit code 1 if uncommitted/untracked files are present.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "json_output", False))

    if args.subcommand == "graph":
        data, load_err = _load_json_file(args.task_graph, "graph")
        if load_err is not None:
            return _emit_result(load_err, as_json=as_json)
        res = validate_graph_data(data, force_cook_mode=args.cook_mode)
        return _emit_result(res, as_json=as_json)

    if args.subcommand == "delegation":
        parsed_min_fanout: int | None = None
        if args.min_fanout is not None:
            raw_mf_str = str(args.min_fanout).strip()
            if re.fullmatch(r"[+-]?\d+", raw_mf_str):
                parsed_min_fanout = int(raw_mf_str)
            else:
                return _emit_result(
                    {
                        "ok": False,
                        "valid": False,
                        "subcommand": "delegation",
                        "payload_count": 0,
                        "errors": [
                            f"[INVALID_MIN_FANOUT] '--min-fanout' must be an integer >= 1 (got {args.min_fanout!r})."
                        ],
                        "warnings": [],
                        "diagnostics": [],
                    },
                    as_json=as_json,
                )
            if parsed_min_fanout < 1:
                return _emit_result(
                    {
                        "ok": False,
                        "valid": False,
                        "subcommand": "delegation",
                        "payload_count": 0,
                        "errors": [
                            f"[INVALID_MIN_FANOUT] '--min-fanout' must be >= 1 (got {parsed_min_fanout})."
                        ],
                        "warnings": [],
                        "diagnostics": [],
                    },
                    as_json=as_json,
                )
        data, load_err = _load_json_file(args.payloads, "delegation")
        if load_err is not None:
            return _emit_result(load_err, as_json=as_json)
        res = validate_delegation_data(
            data,
            force_quality_mode=args.quality_mode,
            force_cook_mode=args.cook_mode,
            min_fanout=parsed_min_fanout,
        )
        return _emit_result(res, as_json=as_json)

    if args.subcommand == "orphans":
        res = find_orphan_modules(
            Path(args.root),
            args.src,
            entrypoints=list(args.entry or []),
            fail_on_empty=bool(args.fail_on_empty or args.cook_mode),
        )
        return _emit_result(res, as_json=as_json)

    if args.subcommand == "worktree-plan":
        res = build_worktree_plan(
            Path(args.repo), args.feature, fail_on_dirty=args.fail_on_dirty
        )
        return _emit_result(res, as_json=as_json)

    return 1


if __name__ == "__main__":
    sys.exit(main())
