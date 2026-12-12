# Operations

Every op is behavior-preserving. If you cannot show a change keeps behavior, do not
make it. Nothing in `contracts.md` may change in any op.

| Op | Default | Changes | Proof |
|---|---|---|---|
| docs | opt-in | README, comments, docstrings, user-facing strings in UIs/logs | Review |
| clarity | yes | Removes dead code and redundancy inside a file | Review + build |
| pins | opt-in | Gathers hardware constants into one config file | Review + build |
| split | yes | Breaks oversized files at real seams | `verify_inert.py --split` + build |
| wrap | yes | One argument per line in long multi-line calls/declarations | `verify_inert.py` |
| width | yes | Breaks lines over the column limit | `verify_inert.py` |
| rename | yes | Renames files to match what they contain | Build + reference grep |
| tidy | yes | Regroups folders by ownership | Build + reference grep |

## docs (opt-in)
- Fix typos, unclear wording, outdated statements you can confirm from the code
  (e.g. README says pin 5, code says pin 6 → flag, do not guess which is right).
- Comments explain *why*: units, datasheet section, timing reasons. Delete comments
  that restate the code.
- Never change log/serial strings that a script, test, or host app parses
  (see contracts). Serial Monitor text meant only for humans may be reworded.
- Keep the README's language; do not translate.

## clarity
Allowed:
- Delete unreachable code, unused locals/imports/includes (verify with grep across
  the repo and that the build still links).
- Merge duplicate derivations of the same value within a file.
- Inline a private wrapper with exactly one caller and no added meaning.
- Replace hand-rolled loops with an equivalent clear form **only** in non-real-time
  code (scripts, tools, host Python). In firmware, do not change loop structure.
- Early returns to flatten deep nesting when order of side effects is unchanged.

Forbidden:
- Anything in an ISR, timer callback, DMA/interrupt handler, or code marked
  `volatile`, `IRAM_ATTR`, `ISR(...)`, `__attribute__((interrupt))`.
- Removing `delay()`/`delayMicroseconds()`/`vTaskDelay()`/`sleep()` calls, even if
  they look useless. They are often timing requirements.
- Changing types or widths (`int` ↔ `int16_t`, `float` ↔ `double`), signedness,
  integer division, or evaluation order of side effects.
- Removing code that is `#ifdef`'d for another board/config just because the
  current config doesn't compile it.
- Removing "unused" functions that may be called by name: Arduino `setup`/`loop`,
  `serialEvent`, ISR vectors, weak overrides, ROS2 entry points, callbacks
  registered by string, HTML `onclick` handlers, MATLAB functions called from other
  scripts.

## pins (opt-in)
- Collect pin numbers, I2C addresses, baud rates, PWM channels, calibration factors,
  and timing constants scattered as literals into one place:
  C/C++ → `config.h` / `pins.h` (`constexpr` or `#define`, matching repo style);
  Python → `config.py`.
- Values stay byte-identical. Name them after the hardware (`PIN_LOADCELL_DOUT`,
  `HX711_SCALE`, `IMU_I2C_ADDR`), with unit suffixes where meaningful (`_MS`, `_HZ`).
- Don't merge two constants that happen to share a value but mean different things.
- If a value appears with a different number in two places for what looks like the
  same thing, flag it; don't pick one.

## split
- Only files over the split threshold. Split at real seams: a class, a driver, a
  state machine, a group of related functions. Never mid-function.
- C/C++: move to `.h`/`.cpp` pairs; keep `static`/anonymous-namespace symbols in
  the same translation unit as their users. Arduino `.ino` → keep the `.ino` with
  `setup`/`loop`; move the rest to `.h/.cpp` in the same sketch folder (Arduino IDE
  only compiles the sketch folder and `src/`).
- Python: move to sibling modules and import back; keep the original module's
  public names importable from it (re-export) so external imports don't break.
- JS: ES module split with explicit exports; keep `<script>` load order in HTML.
- Moved code is moved verbatim. Only include/import lines may be added.

## wrap
- For calls/declarations that are already multi-line or exceed the column limit:
  one argument/parameter per line, closing bracket on its own line, matching the
  repo's existing style if it has one.
- No trailing commas added or removed (token change). No reordering.

## width
- Break lines over the column limit at semantic points: after operators, between
  arguments, between chained calls, string concatenation via adjacent literals only
  where the language guarantees it (C/C++/Python implicit concatenation).
- Do not break: URLs, `#include` lines, long string literals that are protocol
  messages, table-like constant arrays aligned by column, generated files.
- Python: only break inside brackets; never add backslash continuations.

## rename
- Rename a file so its name matches its main type/module/driver
  (`stuff.cpp` containing `class Hx711Reader` → `Hx711Reader.cpp` or the repo's
  snake_case equivalent). Follow the repo's existing naming convention.
- Use `git mv` only. Update every reference.
- Never rename: `.ino` files (must match the sketch folder), `main.cpp`/`main.py`
  entry points, `platformio.ini`, `CMakeLists.txt`, `package.xml`, `setup.py`,
  `index.html`, `CNAME`, anything listed in contracts.md.

## tidy
- Move files into folders by ownership (`drivers/`, `sensors/`, `nodes/`,
  `scripts/`, `assets/`), only where the repo already has or clearly wants that
  structure. Don't invent a deep hierarchy for a 6-file repo.
- PlatformIO: sources stay under `src/`, `lib/<Name>/`, `include/`.
  ESP-IDF: components stay under `components/` or `main/` with their CMakeLists.
  ROS2: respect the package layout (`<pkg>/<pkg>/`, `launch/`, `config/`).
  GitHub Pages: do not move published pages — their URLs are public links.
