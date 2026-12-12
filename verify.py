"""Acceptance check for the SDK: bootstrap, toolkit, xEdit build, plugin check.

    python verify.py --toolkit D:\\Dev\\AgentCreationKit [--json]

Writes one uniquely named plugin into the game's Data folder, builds it with xEdit (read-only edits plus save),
checks it, then removes it and its xEdit backup. The game and Creation Kit must be closed.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bootstrap

PY = sys.executable


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 600) -> tuple[int, str]:
    started = time.time()
    r = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                       errors='replace', timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--toolkit', type=bootstrap.win_path, default=Path(r'D:\Dev\AgentCreationKit'))
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    toolkit = a.toolkit.resolve()
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str = '', seconds: float | None = None):
        checks.append({'name': name, 'ok': ok, 'detail': detail, 'seconds': None if seconds is None else round(seconds, 2)})

    if sys.version_info < (3, 10):
        add('python', False, sys.version.split()[0])
        print(json.dumps({'ok': False, 'checks': checks}, indent=2))
        return 1
    add('python', True, sys.version.split()[0])

    env = bootstrap.check(toolkit, bootstrap.find_game())
    missing = [key for key in ('game_dir', 'xedit', 'ck', 'skse', 'address_library', 'skylink') if not env.get(key)]
    add('bootstrap', not missing and env['dotnet10'], 'all prerequisites found' if not missing else f'missing: {", ".join(missing)}')
    if missing or not env['dotnet10']:
        print(json.dumps({'ok': False, 'checks': checks}, indent=2, default=str))
        return 1

    started = time.time()
    code, out = run([PY, '-m', 'ack', 'doctor'], cwd=toolkit, timeout=120)
    add('ack doctor', code == 0 and 'ready' in out.lower(), out.splitlines()[-1] if out else '', time.time() - started)

    name = f'SDKVerify{int(time.time())}'
    plugin = f'{name}.esp'
    spec = Path(tempfile.gettempdir()) / f'{name}.spec'
    data = Path(env['data_dir'])
    try:
        code, out = run([PY, '-m', 'ack', 'plugin', 'new', plugin, '--esl'], cwd=toolkit, timeout=60)
        add('plugin new', code == 0 and (data / plugin).exists(), out.splitlines()[-1] if out else '')
        spec.write_text(f'file | {plugin}\nmaster | Skyrim.esm\nnew | GLOB | {name}Global\n'
                        f'set | {name}Global | FNAM | 1\n', encoding='utf8')
        started = time.time()
        code, out = run([PY, '-m', 'ack', 'xedit', 'run', 'build', plugin, '--save', '--timeout', '600',
                         '--param', f'SPEC={spec}'], cwd=toolkit, timeout=600)
        add('xedit build', code == 0 and 'done in' in out, out.splitlines()[-1] if out else '', time.time() - started)
        code, out = run([PY, '-m', 'ack', 'plugin', 'check', plugin], cwd=toolkit, timeout=60)
        add('plugin check', code == 0 and 'OK' in out, out.splitlines()[0] if out else '')
    finally:
        (data / plugin).unlink(missing_ok=True)
        backups = data / 'SSEEdit Backups'
        if backups.exists():
            for old in backups.glob(f'{plugin}.backup.*'):
                old.unlink(missing_ok=True)
        spec.unlink(missing_ok=True)

    ok = all(c['ok'] for c in checks)
    result = {'ok': ok, 'checks': checks, 'env': env}
    if a.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        for c in checks:
            timing = f" {c['seconds']:>5.1f}s" if c['seconds'] is not None else ' ' * 7
            print(f"{'OK  ' if c['ok'] else 'FAIL'}{timing} {c['name']}: {c['detail']}")
        print('\nSDK ready' if ok else '\nSDK NOT ready')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
