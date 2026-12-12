# Using the AgentCreationKit SDK

The SDK is a contract, not a wrapper: the toolkit (`ack`) owns the actions, this repo owns the environment
(paths, profile, MCP servers, INIs, scenarios) so a fresh agent does not rediscover it.

## Environment contract

`bootstrap.py` writes `env.json` next to this file:

```json
{
  "game": "sse",
  "game_dir": "D:\\Steam\\steamapps\\common\\Skyrim Special Edition",
  "data_dir": "D:\\Steam\\steamapps\\common\\Skyrim Special Edition\\Data",
  "documents_dir": "C:\\Users\\<user>\\Documents\\My Games\\Skyrim Special Edition",
  "toolkit_dir": "D:\\Dev\\AgentCreationKit",
  "vortex_profile": "Mod Dev (AI)",
  "ini_mode": "moddev",
  "mcp": { "vortex": {...}, "skylink": {...} }
}
```

Agents read `env.json` instead of guessing paths. `ack doctor` (toolkit) reports broken pieces with fixes.

## MCP servers

Mount both once per session:

```powershell
# Vortex: its own MCP endpoint (see o2ctl mcp list / the harness's Vortex mount)
# SkyLink: stdio bridge to the in-game SKSE plugin
o2ctl mcp mount skylink -- dotnet "<game_dir>\Data\SKSE\Plugins\SkyLinkAI_Launcher\SkyLinkLauncher.dll"
```

SkyLink tools appear as `mcp__skylink_*`. Start every game session with
`mcp__skylink_wait_for_skyrim`; `check_connection.stalled` must be false.

## INIs: dev set, not Vortex

Vortex 2.12's per-profile "own game settings" did not swap INIs into `Documents/My Games` on profile switch or
launch (tested: the profile copies were overwritten from the game folder and the game stayed fullscreen). The SDK
therefore uses two sets:

```
Skyrim.ini + Skyrim.moddev.ini
SkyrimPrefs.ini + SkyrimPrefs.moddev.ini
```

```
python -m ack ini on       # keep user's files as *.user-backup, activate dev set (windowed, trace, bAlwaysActive)
python -m ack ini status
python -m ack ini off      # restore the user's files
```

The game must be closed. Dev values: `bFull Screen=0`, `bBorderless=0`, 1600x900, `[General] bAlwaysActive=1`,
`[Papyrus] bEnableLogging=1`, `bEnableTrace=1`.

## Vortex

- Use a separate profile, `Mod Dev (AI)`; never deploy or launch from the play profile during testing.
- Launch with `mcp__vortex_launch_game` (Vortex owns deployment) or `skse64_loader.exe` directly.
- The test plugin is not automatically a Vortex mod; a Vortex deploy can drop its `*` line from `plugins.txt`.
  Package dev plugins as Vortex mods once they stabilize.

## Workflow: build and verify a mod

```
python -m ack plugin new MyMod.esp --esl
python -m ack xedit run build MyMod.esp --save --param "SPEC=...\room.spec"
python -m ack plugin check MyMod.esp
python -m ack ck launch
python -m ack.ck.ctl '{"cmd":"load","plugins":["MyMod.esp"],"active":"MyMod.esp"}'
python -m ack.ck.ctl '{"cmd":"cell","editor_id":"MyRoom"}'
python -m ack.ck.ctl '{"cmd":"navmesh"}'
python -m ack.ck.ctl '{"cmd":"save"}'
```

State first, no guessing:

- Read state first (`ctl status`, `get_cell_info`, `plugin check`); do not poll, sleep, or screenshot to learn
  state. Everything below blocks until the action's state is reached.
- One screenshot only for visual proof, and only after the state confirms the action.
- The CK daemon blocks until the command's state is reached; use it instead of timers.
- Papyrus proof comes from `Papyrus.0.log` (`Debug.Trace`), not from screenshots.

## In game

```
mcp__vortex_launch_game
mcp__skylink_wait_for_skyrim
mcp__skylink_start_new_game --cell MyRoom      # reports a timeout while succeeding; confirm with get_cell_info
mcp__skylink_get_cell_info
mcp__skylink_get_player_info
mcp__skylink_execute_console_command --command "player.setpos x -60"
mcp__skylink_take_screenshot
mcp__skylink_execute_console_command --command "qqq"   # never save during tests
```

Acknowledge the `start_new_game` quirk: on a large load order it can return "Skyrim isn't responding" while the
cell has loaded. Check `get_cell_info` before retrying.

## Verify the SDK

```powershell
python bootstrap.py --toolkit D:\Dev\AgentCreationKit   # writes env.json
python verify.py --toolkit D:\Dev\AgentCreationKit      # bootstrap, doctor, xEdit build, plugin check
python verify_game.py --cell "SSECK Test Room"            # game already in that cell
```

`verify.py` creates and removes its own plugin. `verify_game.py` starts the SkyLink MCP server itself and needs
no harness, but the game must already be running and loaded into the target cell (launch via Vortex, then
`start_new_game --cell`); it does not launch or teleport.

## Scenarios

`scenarios/*.toml` describe a test as steps with assertions; run them with:

```powershell
python -m ack test scenarios\smoke.toml
```

Steps: `xedit.build`, `plugin.check`, `ck.open`, `ck.navmesh`, `ck.compact` (needed for ESL plugins after a CK
navmesh save), `ck.save`, `ck.close`, `game.launch`, `game.start`, `game.console`, `game.screenshot`,
`game.quit`, and `assert` (`equals`, `approx`, `exists`) through SkyLink. `game.launch` uses the configured
loader (`ack.game.driver`), not Vortex: deploy with Vortex first if the profile changed.

## Troubleshooting

| Symptom | Check |
|---|---|
| SkyLink calls fail | game window focused or `bAlwaysActive=1`; `check_connection` |
| `coc` does nothing | plugin enabled with `*` in `plugins.txt`; game restarted after enabling |
| Player teleports out | floor under the spawn; navmesh z; `get_cell_info` |
| CK save overwritten | `ack plugin check`; game/CK closed before xEdit writes |
| Vortex launch dropped the test plugin | re-add `*MyMod.esp` to `plugins.txt`, package as a Vortex mod |
