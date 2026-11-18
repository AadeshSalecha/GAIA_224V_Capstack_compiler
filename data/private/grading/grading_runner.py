"""Resumable local batch harness for isolated GPT grading workers (no API key needed).

next KIND: print up to 20 ungraded tasks. accept KIND PATH: validate a worker
JSONL and append new answers durably. status: validate all answer files.
Workers are fresh gpt-6-luna agents, medium reasoning; retry a failed worker
with the same pending IDs. Never reads keys, systems' outputs, or old grades.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KINDS = ('relevance', 'grounding', 'heldout')

def read(path):
    if not path.exists():
        return []
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]

def tasks(kind):
    rows = read(ROOT / f'{kind}_tasks.jsonl')
    assert len({r['task_id'] for r in rows}) == len(rows)
    return {r['task_id']: r for r in rows}

def validate(row, kind, known):
    assert row['task_id'] in known, 'unknown task ID'
    if kind == 'grounding':
        assert set(row) == {'task_id','n_claims','n_supported','n_contradicted','unsupported_examples'}
        for key in ('n_claims','n_supported','n_contradicted'):
            assert type(row[key]) is int and row[key] >= 0
        assert row['n_supported'] + row['n_contradicted'] <= row['n_claims']
        ex = row['unsupported_examples']
        assert isinstance(ex, list) and len(ex) <= 3
        assert all(isinstance(x, str) and x and x in known[row['task_id']]['rationale'] for x in ex), 'examples must be verbatim rationale claims'
    else:
        assert set(row) == {'task_id','grade','reason'}
        assert type(row['grade']) is int and 0 <= row['grade'] <= 3
        assert isinstance(row['reason'], str) and row['reason'].strip()

def answers(kind, known):
    rows = read(ROOT / f'{kind}_answers.jsonl')
    for row in rows:
        validate(row, kind, known)
    assert len({r['task_id'] for r in rows}) == len(rows), 'duplicate answers'
    return {r['task_id']: r for r in rows}

def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('next','accept','status'))
    p.add_argument('kind', choices=KINDS, nargs='?')
    p.add_argument('path', nargs='?')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int)
    args = p.parse_args()
    if args.action == 'status':
        for kind in KINDS:
            known = tasks(kind)
            print(f'{kind}: {len(answers(kind, known))}/{len(known)}')
        return
    assert args.kind
    kind = args.kind
    known = tasks(kind)
    if args.action == 'next':
        done = answers(kind, known)
        selected = list(known.items())[args.start:args.stop]
        pending = [t for tid,t in selected if tid not in done][:20]
        print(json.dumps(pending, ensure_ascii=False))
        return
    incoming = read(Path(args.path))
    assert incoming, 'empty batch'
    assert len(incoming) <= 20, 'batch must contain at most 20 assigned tasks'
    assigned = {tid for tid,_ in list(known.items())[args.start:args.stop]}
    for row in incoming:
        validate(row, kind, known)
        assert row['task_id'] in assigned, 'answer outside assigned range'
    assert len({r['task_id'] for r in incoming}) == len(incoming)
    with (ROOT / f'{kind}_answers.jsonl').open('a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        done = answers(kind, known)
        count = 0
        for row in incoming:
            if row['task_id'] in done:
                assert row == done[row['task_id']], 'conflicting duplicate'
                continue
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
            count += 1
        f.flush()
        os.fsync(f.fileno())
    print(f'{kind}: accepted {count}; total {len(done)+count}/{len(known)}')

if __name__ == '__main__':
    main()
