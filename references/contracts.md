# Contracts — never change these

A contract is a name or value that something *outside the file* depends on: the
board, another device, a host app, a data file, a URL. Ops may rename code symbols
around them, but the contract itself stays byte-identical. When unsure, treat it as
a contract and list it in the report.

## Hardware & firmware
- Pin numbers, I2C/SPI addresses, UART baud rates, PWM frequencies/channels, ADC
  attenuation, timer prescalers, clock settings. (`pins` may *move* them, not change
  them.)
- Calibration constants (load-cell scale, IMU offsets, encoder counts per rev).
- ISR vector names, `setup`/`loop`/`serialEvent`, `app_main`, weak symbol overrides,
  `extern "C"` names, linker-script symbols, `IRAM_ATTR`/`PROGMEM`/section attributes.
- Layout of structs that are written to EEPROM/flash/NVS, sent over the wire, or
  `__attribute__((packed))`: field order, types, sizes. NVS/Preferences namespace
  and key strings. EEPROM addresses.
- Partition tables, `sdkconfig`, `platformio.ini` env names and build flags,
  board/FQBN strings.

## Communication
- Serial/UART protocol: command strings, header bytes, delimiters, CSV/print formats
  a host script parses, checksum logic.
- CAN IDs, DBC message/signal names, Modbus registers.
- BLE service/characteristic UUIDs and names, Wi-Fi AP names, mDNS hostnames.
- MQTT topics, HTTP endpoints, WebSocket message keys, JSON keys.

## Robotics (ROS2, CARLA, sim)
- Topic, service, action, and parameter names; node names; frame IDs (`base_link`,
  `odom`, `map`); QoS settings; message field names.
- Launch file argument names, `package.xml`/`setup.py` package names and
  `console_scripts` entry points.
- URDF/xacro link and joint names, MuJoCo body/joint/actuator names, OpenDRIVE road
  IDs, CARLA blueprint IDs and map names.
- Config YAML keys read by code.

## Data & files
- Column headers and formats of logged data (CSV/TXT) that MATLAB/Python scripts
  read; log file names/patterns.
- Any filename referenced from code, scripts, Makefiles, CI, HTML, or docs.
- Dataset paths, model weight filenames.

## Web
- Published page paths and asset URLs (GitHub Pages links shared publicly), `CNAME`,
  element IDs/classes referenced by JS or CSS, form field names, localStorage keys.

## Never touch at all (protected files)
KiCad (`*.kicad_pro`, `*.kicad_sch`, `*.kicad_pcb`, `*.kicad_sym`, `*.kicad_mod`,
`fp-lib-table`, `sym-lib-table`), Gerbers/drill files, CAD/mesh (`.step`, `.stp`,
`.stl`, `.3mf`, `.f3d`, `.sldprt`, `.sldasm`, `.prt`, `.igs`, `.obj`), G-code,
firmware binaries (`.bin`, `.hex`, `.elf`, `.uf2`), datasheets/PDFs, notebooks'
outputs, vendored libraries (`lib/` folders copied from elsewhere, `third_party/`,
`vendor/`), generated code (`*_pb2.py`, `generated/`, files with a "do not edit"
header), lockfiles. `discover.py` lists them under `protected`.
