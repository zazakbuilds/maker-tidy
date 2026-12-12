---
name: maker-tidy
description: Repo-wide, behavior-preserving cleanup for maker repos (Arduino/PlatformIO/ESP-IDF C/C++, Python incl. ROS2, JS/HTML, MATLAB) using parallel subagents, with per-stage commits. Use on /maker-tidy or when asked to clean up, split big files, wrap long lines, rename files, tidy folders, or gather pin constants.
---

# maker-tidy

A maintainability sweep for hardware/robotics/maker repositories. Every pass must
preserve behavior: same firmware on the board, same topics on the ROS graph, same
pages on the site. Inspired by Lakr233/maintainable-update (MIT), rewritten for
embedded + robotics + web projects.

## You are the orchestrator

The parent session **does not edit source files**. It:

1. Parses arguments.
2. Runs `scripts/discover.py` to measure the repo and build shards.
3. Prints the plan (see "Report before starting") and stops if there is no work.
4. Runs the stages below, spawning subagents (Agent/Task tool) for each role.
5. Reports results.

Every subagent starts cold. Give each one: `references/operations.md`,
`references/contracts.md`, `references/safety.md`, its own section of
`references/roles.md`, its shard JSON (paths + excludes), and the op it runs.

## Files

| File | Purpose |
|---|---|
| `references/operations.md` | What each op may and may not change |
| `references/contracts.md` | Names/values that must never change (pins, topics, keys, filenames…) |
| `references/roles.md` | Finder, Verifier, Fixer, Prover, Reviewer, Planner, Applier |
| `references/safety.md` | Git rules, build checks, hardware-specific hazards, reporting |
| `scripts/discover.py` | Classify files, find work, detect formatters/check commands, emit disjoint shards |
| `scripts/verify_inert.py` | Prove whitespace-only edits did not change the token stream |

## Arguments

- `--ops <list>`: comma list. Aliases: `all` (default set), `shape` = split,wrap,width;
  `identity` = rename,tidy. Default set: `clarity,split,wrap,width,rename,tidy`.
  Opt-in only: `docs`, `pins`.
- `--column-limit N` (default 100). Never pick silently: if neither the user nor a
  formatter config (`.clang-format` ColumnLimit, `pyproject.toml` line-length,
  `.prettierrc` printWidth, `.editorconfig` max_line_length) sets it, state the value
  and why in the plan.
- `--split-threshold N` (default 500 lines).
- `--max-shards N` (default 8).
- `--include-tests`: allow content ops (clarity, docs, pins) in tests. Shape ops always
  apply to tests.
- `--languages <list>`: restrict, e.g. `cpp,python`.
- `--no-commit`, `--no-push`, `--no-checkpoint`.
- Any other token: a root path or an op alias.

## Discovery

```
python3 -I <skill>/scripts/discover.py <root> --column-limit N --split-threshold N \
  --max-shards N [--languages ...] [--include-tests] > /tmp/maker-tidy-plan.json
```

Output: `shards[]` (each `{id, paths, exclude}`), `work` per op, `formatters`,
`git_roots` with a `check` command each, `protected` (files nobody may touch),
`notes` (truncation, unknown boards, missing toolchains). Pass shard JSON to
subagents unchanged. Re-run discovery between stages; never reuse old measurements,
because split and rename change the file set.

## Report before starting

Print: roots, shard count, op set, column limit (+ source), split threshold,
formatters found, check command per root (and whether its toolchain exists here),
protected file count, and any notes. If `work` is empty for every selected op, stop.

If a root has no runnable check (e.g. Arduino sketch with no known FQBN, no
`pio`), say so and ask the user for the build command before running content or
split ops there. Shape-only ops (wrap, width) may still run because they are proven
by `verify_inert.py`.

## Stages

Each stage ends with: checks on changed roots → one commit per root (explicit
pathspecs) → re-run discovery.

1. **Content** (`docs`, `clarity`, `pins`)
   Finder (per shard) → Verifier → Fixer (per shard) → Reviewer loop, max 3 rounds,
   stop early when a round finds nothing new → checks → commit.
2. **Shape** (`split` first, then `wrap`, `width`)
   Run configured formatters first (only on files they already own — do not
   introduce a formatter the repo does not use). Then Fixers handle what remains.
   Prover runs `verify_inert.py` on every changed file; any token change → revert
   that file and report. → checks → commit.
3. **Identity** (`rename`, `tidy`)
   Planners in parallel produce move lists. A single Applier performs all `git mv`
   serially and updates references (includes, imports, HTML links, launch files,
   CMake/platformio/package.xml entries). → checks → commit.
4. **Ship**: final checks on every root, then `git push` (never forced) unless
   `--no-push`.

With `--no-checkpoint`, skip per-stage commits and commit once at the end.

## Final report

Per stage: files changed, commits (hash + subject), checks run and result, items
reverted by the Prover, items skipped and why, anything truncated. List any
contract you were unsure about so the user can confirm it.
