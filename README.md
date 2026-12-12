# Skyrim Modding SDK

One reproducible environment for AI agents to build, test, and verify Skyrim Special Edition mods:
Creation Kit automation, xEdit runs, plugin checks, Papyrus, a separate Vortex test profile, and live game
state through SkyLink's MCP server.

The toolkit itself lives in [AgentCreationKit-TES5](https://github.com/Metab0i/AgentCreationKit-TES5); this repo
is the thin setup/contract layer that makes a fresh agent session productive in minutes.

## Requirements

- Windows 10/11, Skyrim Special Edition or AE (Steam or GOG)
- Python 3.10+ (the toolkit's interpreter is fine)
- Vortex with your normal play profile
- Creation Kit, xEdit (SSEEdit), SKSE64, Address Library, Papyrus compiler (ships with the CK)
- .NET 10 runtime
- [AgentCreationKit-TES5](https://github.com/Metab0i/AgentCreationKit-TES5) checkout
- [SkyLink AI](https://www.nexusmods.com/skyrimspecialedition/mods/175682) installed in Vortex
- An MCP-capable agent harness (omp, Claude Desktop, Claude Code, Cursor, …)

## Install

```powershell
git clone https://github.com/Metab0i/AgentCreationKit-TES5 D:\Dev\AgentCreationKit
git clone https://github.com/Metab0i/SkyrimModdingSDK D:\Dev\AgentCreationKit-SDK

python D:\Dev\AgentCreationKit-SDK\bootstrap.py --toolkit D:\Dev\AgentCreationKit
```

`bootstrap.py` finds the game and tools, writes `env.json`, and prints the exact remaining actions. In Vortex:

1. Create a profile named `Mod Dev (AI)` (clone your play profile).
2. Install and enable **SkyLink AI** there.
3. Keep profile-specific INI files **off**; the SDK switches INIs itself (see `USAGE.md`).

Then mount the MCP servers listed in `mcp/servers.json`, and check the install end to end:

```powershell
python D:\Dev\AgentCreationKit-SDK\verify.py --toolkit D:\Dev\AgentCreationKit
```

It prints OK/FAIL for bootstrap, `ack doctor`, an xEdit build and a plugin check, and removes its temporary
plugin. With Skyrim already loaded into the test cell (launch via Vortex, then `start_new_game --cell`), the in-game
check uses live state through SkyLink:

```powershell
python D:\Dev\AgentCreationKit-SDK\verify_game.py --cell "SSECK Test Room"
```

`scenarios/smoke.toml` is the same acceptance contract for the (proposed) scenario runner.

## Usage

Read [USAGE.md](USAGE.md): environment contract, MCP mounts, the dev-INI switch, mod project workflow, and the
scenario format.
