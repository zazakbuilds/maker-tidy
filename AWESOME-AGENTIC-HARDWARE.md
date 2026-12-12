# Awesome Agentic Hardware [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Open-source tools that let AI coding agents (Claude Code, Codex, Cursor, …) design,
> check, and make **physical things**: code-CAD, headless FEA, slicing, PCB, firmware,
> and robot simulation — all scriptable, all CLI/MCP-friendly.

Part of the [maker-tidy](README.md) repo. Curated by a mechanical engineering student who builds robots, PCBs, and race cars.
Every link was checked to exist; the focus is on tools an agent can actually **run
headless and verify**, not just chat about.

```mermaid
flowchart LR
  A[Prompt / sketch] --> B[Code-CAD<br/>build123d · CadQuery]
  B --> C[STEP / STL]
  C --> D[Headless FEA<br/>AgentFEM · DOLFINx]
  D -->|fails| B
  C --> E[Slicer CLI / MCP<br/>OrcaSlicer · PrusaSlicer]
  E --> F[G-code]
  B --> G[Robot model<br/>URDF · MJCF]
  G --> H[Simulation<br/>MuJoCo]
  I[Code-PCB<br/>atopile · SKiDL] --> J[KiCad + MCP]
  J --> K[Gerbers via KiBot / KiKit]
  L[Firmware<br/>PlatformIO] --> M[Simulated board<br/>Wokwi CLI]
```

## Contents

- [Code-CAD Kernels & Frameworks](#code-cad-kernels--frameworks)
- [Agentic CAD](#agentic-cad)
- [CAD Apps with MCP Servers](#cad-apps-with-mcp-servers)
- [Headless FEA & Simulation Agents](#headless-fea--simulation-agents)
- [Slicing → G-code](#slicing--g-code)
- [3D Printer Control](#3d-printer-control)
- [PCB & Electronics](#pcb--electronics)
- [Firmware](#firmware)
- [Robotics Simulation](#robotics-simulation)
- [Mesh Utilities](#mesh-utilities)
- [Example Pipelines](#example-pipelines)

## Code-CAD Kernels & Frameworks

Parametric models as code: diffable, reviewable, and easy for agents to edit.

- [build123d](https://github.com/gumyr/build123d) - Modern Python B-rep CAD on OpenCascade; precise, dimension-driven STEP output.
- [CadQuery](https://github.com/CadQuery/cadquery) - Mature Python parametric CAD scripting for mechanical parts.
- [SolidCraft](https://github.com/tangency-labs/solidcraft) - Parametric CAD app in Rust with a headless CLI and a built-in MCP server.
- [OpenSCAD](https://github.com/openscad/openscad) - The classic CSG-as-code modeler; simple syntax that LLMs already know well.
- [Manifold](https://github.com/elalish/manifold) - Fast geometry kernel with guaranteed-manifold, watertight booleans.
- [solidcore](https://github.com/bherbruck/solidcore) - Rust port of a B-rep kernel (NURBS, booleans, fillets), wasm-compatible.

## Agentic CAD

Tools built specifically so an agent can model, measure, and self-check.

- [agentcad](https://github.com/jdilla1277/agentcad) - CLI for coding agents: runs build123d/CadQuery scripts, returns JSON metrics, renders previews, and checks models against a spec.

## CAD Apps with MCP Servers

Let an agent drive a full desktop CAD/3D app.

- [freecad-mcp](https://github.com/neka-nat/freecad-mcp) - Control FreeCAD from Claude and other MCP clients.
- [FreeCAD Robust MCP Server](https://github.com/spkane/freecad-addon-robust-mcp-server) - FreeCAD MCP server and addon, also available as PyPI package and Docker image.
- [blender-mcp](https://github.com/ahujasid/blender-mcp) - Drive Blender over MCP for modeling, scenes, and rendering.
- [FreeCAD](https://github.com/FreeCAD/FreeCAD) - The open-source parametric modeler these servers connect to; fully Python-scriptable.

## Headless FEA & Simulation Agents

Close the loop: model → mesh → solve → read stresses → change the model.

- [AgentFEM](https://github.com/haoming-luo/agentfem) - Early-stage, agent-readable finite-element workflows built on DOLFINx/PETSc.
- [agentfem-mcp](https://github.com/haoming-luo/agentfem-mcp) - MCP interface to create, run, inspect, and verify AgentFEM studies.
- [DOLFINx](https://github.com/FEniCS/dolfinx) - FEniCS finite-element library; the solver underneath many research agents.
- [SfePy](https://github.com/sfepy/sfepy) - Pure-Python finite-element solver, easy to script headless.
- [MooseAgent](https://github.com/taozhan18/MooseAgent) - Multi-agent LLM framework that automates MOOSE simulations from natural language.
- [AbaqusAgent](https://github.com/LIRAM-LIN/AbaqusAgent) - Multi-agent framework turning instructions into Abaqus solid-mechanics simulations.

## Slicing → G-code

- [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) - Flagship open-source FDM slicer with a CLI for headless slicing.
- [PrusaSlicer](https://github.com/prusa3d/PrusaSlicer) - Battle-tested slicer with deep CLI support for slicing and G-code export.
- [orcaslicer-mcp](https://github.com/MaxEllis/orcaslicer-mcp) - Lets an agent drive a running OrcaSlicer: load, tune, slice, analyze. Needs the matching [OrcaSlicer MCP build](https://github.com/MaxEllis/OrcaSlicer).
- [orca-mcp](https://github.com/jeff-roche/orca-mcp) - MCP wrapper around the stock OrcaSlicer CLI for slicing, parameter sweeps, and G-code analysis.

## 3D Printer Control

- [mcp-3D-printer-server](https://github.com/DMontgomery40/mcp-3D-printer-server) - MCP server for printer management and slicing workflows across common printer APIs.

> ⚠️ Anything that starts a print or moves hardware should ask a human first.

## PCB & Electronics

- [KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) - Natural-language control of KiCad schematic and PCB operations over MCP.
- [kicad-mcp-pro](https://github.com/oaslananka/kicad-mcp-pro) - KiCad MCP server focused on DRC/ERC, DFM, and manufacturing review/export.
- [atopile](https://github.com/atopile/atopile) - Design circuits with code: modules, constraints, and a compiler to KiCad.
- [SKiDL](https://github.com/devbisme/skidl) - Describe circuits in Python and generate netlists.
- [KiBot](https://github.com/INTI-CMNB/KiBot) - Generate fab outputs (Gerbers, BOM, 3D renders) from KiCad headlessly — great in CI.
- [KiKit](https://github.com/yaqwsx/KiKit) - Panelize KiCad boards and automate manufacturing exports.
- [PySpice](https://github.com/PySpice-org/PySpice) - Run ngspice circuit simulations from Python.

## Firmware

- [PlatformIO Core](https://github.com/platformio/platformio-core) - CLI build/upload/test for Arduino, ESP32, STM32 and more; one command an agent can run to prove firmware compiles.
- [wokwi-cli](https://github.com/wokwi/wokwi-cli) - Run Wokwi microcontroller simulations from the terminal or CI, no physical board needed.

## Robotics Simulation

- [MuJoCo](https://github.com/google-deepmind/mujoco) - Physics engine for robotics and RL; models are plain XML an agent can edit.
- [onshape-to-robot](https://github.com/Rhoban/onshape-to-robot) - Export Onshape assemblies to URDF, SDF, or MuJoCo models.

## Mesh Utilities

- [trimesh](https://github.com/mikedh/trimesh) - Load, repair, measure, and boolean meshes in Python; handy for checking STL before printing.

## Example Pipelines

**Printable bracket, agent-verified**
1. Agent writes a build123d script → `agentcad run` → STEP + metrics.
2. Export STL → check with trimesh (watertight, volume).
3. Optional: FEA check of the critical load case → loop back if it fails.
4. Slice with OrcaSlicer CLI or orcaslicer-mcp → G-code. A human starts the print.

**Sensor board**
1. Circuit in atopile or SKiDL → KiCad.
2. Agent runs DRC/ERC through a KiCad MCP server.
3. KiBot produces Gerbers/BOM; KiKit panelizes.
4. Firmware builds with PlatformIO and runs in Wokwi before the board arrives.

## Contributing

Thanks for helping! To keep the list useful:

1. **Open source** with a public repository.
2. **Agent-usable**: a CLI, a scriptable library, or an MCP server. GUI-only tools don't fit.
3. **One line**: `- [Name](link) - What it does, in one sentence.` End with a period.
4. Put it in the right section, alphabetical order not required — group by what it does.
5. Check the link works and the project shows recent activity.
6. Tools that move real hardware (printers, robots) must note that a human should confirm before running.

한국어 PR도 환영합니다. 설명은 영어 한 줄로 부탁드려요.

---

### 한국어 소개

AI 코딩 에이전트로 **실물 하드웨어**를 만드는 오픈소스 도구 모음입니다. 코드 CAD,
헤드리스 FEA, 슬라이싱, PCB, 펌웨어, 로봇 시뮬레이션까지 에이전트가 직접 실행하고
결과를 검증할 수 있는 도구 위주로 모았습니다. 추가하고 싶은 도구가 있으면 PR 환영합니다.

## License

Part of [maker-tidy](README.md), MIT licensed.
