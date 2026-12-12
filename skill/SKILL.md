---
name: skyrim-creation-kit
description: Drive the Skyrim Special Edition Creation Kit and its plugins through AgentCreationKit-TES5 at D:/Dev/AgentCreationKit. Use for CK state, cells/references/navmesh/saving, plugin read/check, Papyrus, and in-game testing through SkyLink AI.
metadata:
  version: "2"
---

# Skyrim SE Creation Kit

Repo `D:/Dev/AgentCreationKit`, profile `sse` in `config.local.json`.
Python: `C:/Users/User/AppData/Roaming/uv/python/cpython-3.12-windows-x86_64-none/python.exe`.
Run from the repo root. Read `README.md` (setup, full command list, verified matrix) and `AGENTS.md` (rules) before
acting; this file only reminds you of the workflow and limits.

## Workflow

1. Start the daemon once: `python -m ack.ck.daemon`, supervised with notify on `^(ATTENTION|ERROR)`.
2. Read `runs/ck_state.json` or `python -m ack.ck.ctl status` for the truth (active file, cell, selection, camera, dialogs).
3. Send one JSON command: `python -m ack.ck.ctl '{"cmd": "cell", "editor_id": "WhiterunBanneredMare"}'`. Commands block until
   the state is reached; do not poll, sleep, or screenshot to learn state.
4. Verify every save with `python -m ack plugin check`.
5. End with `python -m ack.ck.ctl '{"cmd": "close"}'` (never `force`).

Command list: README "Live daemon". Unknown dialog → `ATTENTION`; inspect, then `ctl answer`.

## In game

Use the separate Vortex profile `Mod Dev (AI)`, never the play profile. SkyLink AI is installed as a Vortex mod;
mount its MCP server per README "In-game testing" (`o2ctl mcp mount skylink -- dotnet ...\SkyLinkAI_Launcher\SkyLinkLauncher.dll`),
launch with `mcp__vortex_launch_game`, then `mcp__skylink_wait_for_skyrim`. Start straight into a cell with
`mcp__skylink_start_new_game --cell <EDID>`, read `get_cell_info`/`get_player_info`, move with
`execute_console_command "player.setpos ..."`, capture with `take_screenshot`, quit with `"qqq"`. The game is windowed
with `bAlwaysActive=1`, so calls work while the client has focus.

## Limits

Camera readout works, `look` accuracy untested. Verified: xEdit read/save builds, `ack plugin new`, interior cells
with navmesh (Recast + Finalize), lighting XCLL values, Papyrus compile/attach/runtime, in-game loop via SkyLink.
Untested: exterior/worldspace edits, MO2. Not implemented: archives (BSA), model/texture work.

## Code

`ack/ck/daemon.py` (events/state/dialog policy), `ack/ck/ctl.py` (client), `ack/ck/session.py` (CK actions),
`ack/games.py` (profile). Tests: `python -m unittest discover -s tests -t .`
