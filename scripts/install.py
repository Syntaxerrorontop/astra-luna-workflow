#!/usr/bin/env python3
"""Install the skill without replacing unrelated or modified user files."""
import argparse
import os
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
NAME = 'astra-luna-workflow'
BEGIN = '<!-- astra-luna-workflow:begin -->'
END = '<!-- astra-luna-workflow:end -->'
BLOCK = (f'{BEGIN}\n'
         'For substantial implementation, complex debugging, architecture changes, or security-sensitive refactoring, '
         'use the astra-luna-workflow skill when available. Skip trivial tasks and respect explicit user requests '
         'and project instructions. Do not recursively invoke the workflow inside its planner, implementer, or reviewer subagents.\n'
         f'{END}\n').encode()


def paths():
    home = Path.home()
    codex = Path(os.environ.get('CODEX_HOME') or home / '.codex').expanduser()
    skill_src = ROOT / 'skills' / NAME
    skill_dest = home / '.agents' / 'skills' / NAME
    pairs = [(p, skill_dest / p.relative_to(skill_src)) for p in sorted(skill_src.rglob('*')) if p.is_file()]
    pairs += [(p, codex / 'agents' / p.name) for p in sorted((ROOT / 'agents').glob('*.toml'))]
    return pairs, codex / 'AGENTS.md'


def existing(path):
    if path.is_symlink():
        raise ValueError(f'Refusing to change symlink: {path}')
    if path.exists():
        if not path.is_file():
            raise ValueError(f'Not a regular file: {path}')
        return path.read_bytes()
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--auto', action='store_true', help='Install and opt in to global routing instructions')
    modes.add_argument('--check', action='store_true', help='Check installed package files')
    modes.add_argument('--uninstall', action='store_true', help='Remove unchanged package files and managed routing block')
    args = parser.parse_args()
    pairs, global_agents = paths()
    try:
        if args.check:
            bad = [str(dst) for src, dst in pairs if existing(dst) != src.read_bytes()]
            for path in bad:
                print(f'Missing or changed: {path}')
            print('Package files match.' if not bad else 'Check failed.')
            return int(bool(bad))
        if args.uninstall:
            for src, dst in pairs:
                data = existing(dst)
                if data == src.read_bytes():
                    dst.unlink()
                    print(f'Removed {dst}')
                elif data is not None:
                    print(f'Kept modified file: {dst}')
            data = existing(global_agents)
            if data is not None and data.count(BLOCK) == 1:
                # Preserve all unrelated bytes, including any separator added at install.
                global_agents.write_bytes(data.replace(BLOCK, b'', 1))
                print('Removed managed routing block.')
            elif data and BEGIN.encode() in data:
                print('Kept modified routing block; remove it manually if desired.')
            return 0
        # Validate source TOML and preflight all conflicts before writing.
        for src, dst in pairs:
            if src.suffix == '.toml':
                tomllib.loads(src.read_text(encoding='utf-8'))
            data = existing(dst)
            if data is not None and data != src.read_bytes():
                raise ValueError(f'Existing different file: {dst}. Back up or reconcile it first.')
        global_data = None
        if args.auto:
            global_data = existing(global_agents) or b''
            if (BEGIN.encode() in global_data or END.encode() in global_data) and global_data.count(BLOCK) != 1:
                raise ValueError('Existing modified or incomplete routing block; reconcile it manually.')
        for src, dst in pairs:
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open('xb') as f:
                    f.write(src.read_bytes())
                print(f'Installed {dst}')
        if global_data is not None and BLOCK not in global_data:
            global_agents.parent.mkdir(parents=True, exist_ok=True)
            with global_agents.open('ab') as f:
                if global_data and not global_data.endswith(b'\n'):
                    f.write(b'\n')
                f.write(BLOCK)
            print('Added global routing instructions.')
        print('Done. Restart Codex; use $astra-luna-workflow with Luna / medium as the parent.')
        return 0
    except (OSError, ValueError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
