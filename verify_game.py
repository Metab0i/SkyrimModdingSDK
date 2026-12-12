"""In-game acceptance check: connect to SkyLink's MCP server over stdio and read live state.

    python verify_game.py [--launcher <SkyLinkLauncher.dll>] [--cell "SSECK Test Room"]

The game must already be running with SkyLink's SKSE plugin loaded (launch it through Vortex or SKSE). This
script starts the MCP server itself, so it needs no harness.
"""
from __future__ import annotations

import argparse
import json
import queue
import subprocess
import sys
import threading
from pathlib import Path

DEFAULT_LAUNCHER = (Path('D:/Steam/steamapps/common/Skyrim Special Edition/Data/SKSE/Plugins/'
                         'SkyLinkAI_Launcher/SkyLinkLauncher.dll'))
PROTOCOL = '2024-11-05'


class MCP:
    def __init__(self, launcher: Path):
        self.proc = subprocess.Popen(['dotnet', str(launcher)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding='utf-8', bufsize=1)
        self.lines: queue.Queue[str | None] = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()
        self.next_id = 0
        r = self.request('initialize', {'protocolVersion': PROTOCOL, 'capabilities': {},
                                        'clientInfo': {'name': 'sdk-verify', 'version': '0.1'}})
        if 'error' in r:
            raise RuntimeError(f'initialize failed: {r["error"]}')
        self._send({'jsonrpc': '2.0', 'method': 'notifications/initialized'})

    def _reader(self):
        for line in self.proc.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def _send(self, payload: dict):
        self.proc.stdin.write(json.dumps(payload) + '\n')
        self.proc.stdin.flush()

    def request(self, method: str, params: dict, timeout: float = 240) -> dict:
        self.next_id += 1
        rid = self.next_id
        self._send({'jsonrpc': '2.0', 'id': rid, 'method': method, 'params': params})
        while True:
            try:
                line = self.lines.get(timeout=timeout)
            except queue.Empty:
                raise TimeoutError(f'{method}: no reply in {timeout:g}s')
            if line is None:
                raise RuntimeError(f'{method}: server closed the pipe')
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if msg.get('id') == rid:
                return msg

    def call(self, name: str, arguments: dict | None = None) -> dict:
        reply = self.request('tools/call', {'name': name, 'arguments': arguments or {}})
        if 'error' in reply:
            raise RuntimeError(f'{name}: {reply["error"]}')
        content = reply.get('result', {}).get('content', [])
        text = next((c.get('text', '') for c in content if c.get('type') == 'text'), '')
        try:
            return json.loads(text) if text else {}
        except ValueError:
            return {'text': text}

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.terminate()
        except OSError:
            pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--launcher', type=Path, default=DEFAULT_LAUNCHER)
    ap.add_argument('--cell', default='SSECK Test Room')
    a = ap.parse_args()
    checks: list[tuple[str, bool, str]] = []
    mcp = None
    try:
        mcp = MCP(a.launcher)
        conn = mcp.call('check_connection')
        checks.append(('connection', bool(conn.get('connected')) and not conn.get('stalled'),
                       conn.get('message', '')))
        cell = mcp.call('get_cell_info')
        checks.append(('cell', cell.get('name') == a.cell,
                       f'{cell.get("name")} at {cell.get("posZ")}'))
        player = mcp.call('get_player_info')
        checks.append(('player', player.get('posZ') is not None, f'{player.get("name")} z={player.get("posZ")}'))
        trace = mcp.call('call_papyrus_function',
                         {'className': 'SmokeScript', 'functionName': 'SmokeTrace'})
        checks.append(('papyrus', 'error' not in trace, trace.get('signature', str(trace))[:80]))
    except (OSError, RuntimeError, TimeoutError) as e:
        checks.append(('mcp', False, str(e)))
    finally:
        if mcp:
            mcp.close()
    ok = all(c[1] for c in checks)
    for name, passed, detail in checks:
        print(f"{'OK  ' if passed else 'FAIL'} {name}: {detail}")
    print('\nIn-game SDK ready' if ok else '\nIn-game SDK NOT ready')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
