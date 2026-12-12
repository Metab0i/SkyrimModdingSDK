"""Check the Skyrim SE modding environment and write env.json for agent sessions.

Reads only. Never downloads or installs: it reports what is missing and the exact fix.

    python bootstrap.py --toolkit D:\\Dev\\AgentCreationKit [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def win_path(value: str | Path) -> Path:
    """Accept MSYS-style /c/Users/... paths as well as Windows paths."""
    text = str(value)
    if len(text) > 2 and text[0] == '/' and text[2:3] == '/':
        return Path(text[1].upper() + ':' + text[2:].replace('/', '\\'))
    return Path(text)
SKYRIM = 'Skyrim Special Edition'


def steam_libraries() -> list[Path]:
    roots = [Path(r'C:\Program Files (x86)\Steam'), Path(r'C:\Program Files\Steam')]
    found = []
    for root in roots:
        vdf = root / 'steamapps' / 'libraryfolders.vdf'
        if not vdf.exists():
            continue
        text = vdf.read_text(encoding='utf8', errors='replace')
        for path in re.findall(r'"path"\s+"([^"]+)"', text):
            found.append(Path(path.replace('\\\\', '\\')))
    return found or roots


def find_game() -> Path | None:
    for lib in steam_libraries():
        game = lib / 'steamapps' / 'common' / SKYRIM
        if game.exists():
            return game
    return None


def find_xedit(game: Path, toolkit: Path) -> Path | None:
    config = toolkit / 'config.local.json'
    if config.exists():
        try:
            raw = json.loads(config.read_text(encoding='utf8'))
            path = Path(raw.get('xedit_exe', ''))
            if path.exists():
                return path
            if path.parent.exists():
                for name in ('xTESEdit64.exe', 'SSEEdit.exe'):
                    if (path.parent / name).exists():
                        return path.parent / name
        except (ValueError, OSError):
            pass
    for folder in (Path(r'D:\Dev\Tools\SSEEdit'), game, Path(r'D:\Tools\SSEEdit')):
        for name in ('SSEEdit.exe', 'xTESEdit64.exe'):
            if (folder / name).exists():
                return folder / name
    return None


def dotnet10() -> bool:
    try:
        out = subprocess.run(['dotnet', '--list-runtimes'], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return 'Microsoft.NETCore.App 10.' in out


def check(toolkit: Path, game: Path | None) -> dict:
    data = game / 'Data' if game else None
    skylink_server = data / 'SKSE' / 'Plugins' / 'SkyLinkAI_Launcher' / 'SkyLinkLauncher.dll' if data else None
    return {
        'game': game,
        'game_dir': game,
        'data_dir': data,
        'documents_dir': Path.home() / 'Documents' / 'My Games' / SKYRIM,
        'toolkit_dir': toolkit,
        'xedit': find_xedit(game, toolkit) if game else None,
        'ck': game / 'CreationKit.exe' if game else None,
        'skse': game / 'skse64_loader.exe' if game else None,
        'address_library': (next(data.glob('SKSE/Plugins/versionlib-1-7-104-0.bin'), None)
                            or next(data.glob('SKSE/Plugins/versionlib-*.bin'), None)) if data else None,
        'dotnet10': dotnet10(),
        'skylink': skylink_server if skylink_server and skylink_server.exists() else None,
        'python': sys.executable,
        'vortex_profile': 'Mod Dev (AI)',
        'ini_mode': 'moddev',
        'mcp': {},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--toolkit', type=win_path, default=Path(r'D:\Dev\AgentCreationKit'))
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--write-env', type=Path, default=HERE / 'env.json')
    a = ap.parse_args()
    if sys.version_info < (3, 10):
        print(f'error: Python 3.10+ is required (this is {sys.version.split()[0]})')
        return 1
    toolkit = a.toolkit.resolve()
    env = check(toolkit, find_game())
    if env['skylink']:
        env['mcp']['skylink'] = {'transport': 'stdio', 'command': 'dotnet', 'args': [str(env['skylink'])]}
    missing = []
    if not (toolkit / 'ack' / '__main__.py').exists():
        missing.append(('toolkit', f'{toolkit} is not an AgentCreationKit checkout'))
    for key in ('game_dir', 'xedit', 'ck', 'skse', 'address_library', 'skylink'):
        if not env.get(key):
            missing.append((key, {
                'game_dir': 'Skyrim Special Edition not found in a Steam library',
                'xedit': 'install SSEEdit and pass it in config.local.json or put it in D:\\Dev\\Tools\\SSEEdit',
                'ck': 'install the Creation Kit from Steam (Skyrim Special Edition tools)',
                'skse': 'install SKSE64 into the game folder',
                'address_library': 'install Address Library for SKSE Plugins',
                'skylink': 'install SkyLink AI from Nexus with Vortex (SKSE plugin + MCP server)',
            }[key]))
    if not env['dotnet10']:
        missing.append(('dotnet10', 'install the .NET 10 runtime'))
    if not missing:
        a.write_env.write_text(json.dumps(env, indent=2, default=str), encoding='utf8')
    if a.json:
        print(json.dumps({'ok': not missing, 'env': env, 'missing': missing}, indent=2, default=str))
    else:
        for key in ('game_dir', 'data_dir', 'documents_dir', 'toolkit_dir', 'xedit', 'ck', 'skse',
                    'address_library', 'dotnet10', 'skylink'):
            value = env.get(key)
            print(f"{'OK ' if value else 'MISS'} {key}: {value or '-'}")
        if missing:
            print('\nFix:')
            for key, fix in missing:
                print(f'  {key}: {fix}')
        else:
            print(f'\nwrote {a.write_env}')
            print('Next: Vortex profile "Mod Dev (AI)" with SkyLink enabled, then mount mcp/servers.json.')
    return 0 if not missing else 1


if __name__ == '__main__':
    raise SystemExit(main())
