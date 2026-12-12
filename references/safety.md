# Safety

## Git
- Start only from a state you understand. Record `git status --porcelain` and
  `HEAD` per root before starting. Files already dirty from someone else are left
  alone: don't edit, stage, or commit them.
- Commit with explicit pathspecs: `git commit -m "<msg>" -- <paths>`.
  Never `git add -A`, `git add .`, `git add -u`, `git commit -a`.
- One commit per stage per git root. Subjects:
  `tidy(content): ...`, `tidy(shape): ...`, `tidy(identity): ...`.
- Submodules and nested repos are separate roots; commit inside each.
- Never force-push, never rewrite history, never change branches.

## Checks
- Each changed root runs its `check` from discovery
  (`pio run`, `idf.py build`, `arduino-cli compile --fqbn ...`, `colcon build`,
  `python -m compileall`, `pytest`, `npm run build`, `make`).
- Build every PlatformIO env that the changed files belong to, not just the default
  one: a constant moved by `pins` may only matter in another board's env.
- Parallel builds use separate build dirs (`PLATFORMIO_BUILD_DIR`, `-B`, `--build-path`).
- Before trusting a new check, show it fails on a deliberately broken tree once
  (e.g. it actually compiles the file you touched).
- A check that was already failing before you started: record it, don't fix it,
  and don't let it hide new failures (compare error lists).

## Hardware hazards
- You cannot test on the board. A green build is necessary, not sufficient. In the
  report, list changes that touch firmware runtime paths so the user can flash and
  test.
- Never flash, upload, or open serial ports. Never run scripts that drive motors,
  actuators, or send commands to real devices.
- Do not edit safety-related code (e-stop, watchdog, current limits, thermal
  cutoffs, motor enable logic, battery protection) in content ops at all. Shape ops
  are fine there because they are proven inert.

## Reporting
- Report truncated lists, skipped shards, reverted files, and any uncertainty about
  contracts. Silence about a skip is a bug.
- Don't repair unrelated breakage you find; list it.
