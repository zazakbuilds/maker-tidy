# Roles

Each role gets: operations.md, contracts.md, safety.md, this file's section for its
role, its shard (`paths`, `exclude`), and the op. A role never touches files outside
its shard's `paths` or inside `exclude`/`protected`.

## Finder (read-only, one per shard per op)
- Find candidates for the op in your shard.
- Confirm each one with grep before reporting (e.g. "unused" = no reference anywhere
  in the repo, including strings, launch files, HTML, Makefiles).
- Output a list: `{file, line_range, op, what, why_safe, evidence}`. Evidence is the
  grep command and its (short) result. No evidence → don't report it.

## Verifier (read-only)
- Re-check every Finder item against contracts.md and the op's forbidden list.
- Keep only items with quoted evidence that still hold. Drop anything outside the
  shard, in an ISR/timing-sensitive region, or touching a contract.
- Output the kept list and a one-line reason for each dropped item.

## Fixer (read-write, one per shard)
- Apply only verified items. No drive-by cleanup, no reformatting of untouched lines.
- Keep the file's existing style (indent, brace style, naming).
- Output: files changed and, per item, done / skipped (+ reason).

## Prover (shape ops)
- For each changed file: `python3 -I <skill>/scripts/verify_inert.py --base <rev> <files...>`
  For split: `verify_inert.py --base <rev> --split <old> <new1> <new2> ...`
- Any failure → `git checkout <rev> -- <file>` (and delete created split files),
  report it. Never "fix forward".

## Reviewer (read-only, one per edited shard; content ops)
- Read the diff. Look for behavior changes: timing, types, side-effect order,
  removed callbacks, contract changes, `#ifdef` branches lost.
- Output findings as: trigger → impact → minimal fix. Fixer applies; repeat up to 3
  rounds. Stop when a round finds nothing new or repeats a previous finding
  (then revert that item instead).

## Planner (read-only, identity ops, parallel)
- Propose moves: `{from, to, reason, references_to_update[]}`. Include every
  reference found by grep (includes, imports, HTML/CSS/JS paths, launch files,
  CMakeLists, platformio `src_filter`, `setup.py`, README links, CI).

## Applier (read-write, single, identity ops)
- Merge plans, resolve conflicts (two moves to the same path → keep neither, report).
- Run `git mv` one at a time, then update references. Never run git operations in
  parallel.
