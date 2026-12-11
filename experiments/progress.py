"""
Progress of the latest (or a given) experiment run: elapsed, % done, time left.

    arch -arm64 .venv/bin/python -m experiments.progress [PROGRESS_DIR]

Each job writes "<done> <total>" work units to its own file (see
e1_naming_game.Progress). Time left assumes the average rate so far holds,
so it is rough early on (setup is slower than games) and as the last
jobs run on fewer cores.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path('experiments/results/e1/_progress')


def main():
    if len(sys.argv) > 1:
        d = Path(sys.argv[1])
    else:   # newest run of any experiment
        d = max(Path('experiments/results').glob('*/_progress/*'), key=lambda p: p.stat().st_mtime)
    meta = json.loads((d / 'meta.json').read_text())
    done = started = finished = 0
    for f in d.glob('*.txt'):
        a, b = map(float, f.read_text().split())
        done += a
        started += 1
        finished += a >= b
    total = meta['total_units']
    el = time.time() - meta['start']
    frac = done / total if total else 0
    left = el * (1 - frac) / frac if frac > 0 else float('nan')
    print(f'{d.name}: {frac:.0%} done | jobs {finished} finished, '
          f'{started - finished} running, {meta["n_jobs"] - started} waiting | '
          f'{el / 60:.0f} min elapsed, '
          + (f'~{left / 60:.0f} min left (rough)' if frac > 0.01 else 'estimating time left...'))


if __name__ == '__main__':
    main()
