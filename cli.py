"""Part of the church bell change ringing API example built with Pixeltable.
"""

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

import pixeltable as pxt

import app

DATA = Path(__file__).parent / 'data'


def _rows(name):
    with open(DATA / name, newline='') as f:
        return list(csv.DictReader(f))


def cmd_seed(args):
    towers = [{**r, 'bells': int(r['bells']), 'tenor_cwt': float(r['tenor_cwt'])} for r in _rows('towers.csv')]
    app.Towers.insert(towers, if_exists='ignore')
    peals = [
        {
            **{k: v for k, v in r.items() if k != 'method'},
            'method_name': r['method'],
            'rung_on': dt.date.fromisoformat(r['rung_on']),
            'changes': int(r['changes']),
            'duration_min': float(r['duration_min']) if r['duration_min'] else None,
        }
        for r in _rows('peals.csv')
    ]
    app.Peals.insert(peals, if_exists='ignore')
    if app.Ringers.count() == 0:
        app.Ringers.insert([{**r, 'bell': int(r['bell'])} for r in _rows('ringers.csv')])
    print(json.dumps({t.__name__: t.count() for t in (app.Towers, app.Peals, app.Ringers)}))


def cmd_ring(args):
    status = app.Peals.insert([{
        'peal_id': args.peal_id, 'tower_id': args.tower_id, 'rung_on': dt.date.fromisoformat(args.rung_on),
        'method_name': args.method, 'changes': args.changes, 'duration_min': args.minutes, 'conductor': args.conductor,
    }], if_exists='ignore')
    print(f'inserted {status.row_count_stats.inserted_rows} performance(s)')
    row = app.Peals.where(app.Peals.peal_id == args.peal_id).select(app.Peals.changes_per_min, app.Peals.full_peal)
    print(row.collect()[0])


def cmd_tower(args):
    for r in pxt.eval_udf(app.peals_at_tower, tower_id=args.tower_id):
        print(r)


def cmd_summary(args):
    for r in app.tower_summary().order_by(app.Peals.tower_id).collect():
        print(json.dumps(r, default=str))


def cmd_conductors(args):
    for r in app.conductor_summary().order_by(app.Peals.conductor).collect():
        print(json.dumps(r, default=str))


def main():
    p = argparse.ArgumentParser(prog='peals', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--dir', default='peals', help='catalog directory, local or pxt://<your-org>:<your-db>/dir')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('seed').set_defaults(fn=cmd_seed)
    r = sub.add_parser('ring')
    r.add_argument('peal_id'); r.add_argument('tower_id'); r.add_argument('rung_on'); r.add_argument('method')
    r.add_argument('changes', type=int); r.add_argument('--minutes', type=float); r.add_argument('--conductor', required=True)
    r.set_defaults(fn=cmd_ring)
    t = sub.add_parser('tower'); t.add_argument('tower_id'); t.set_defaults(fn=cmd_tower)
    sub.add_parser('summary').set_defaults(fn=cmd_summary)
    sub.add_parser('conductors').set_defaults(fn=cmd_conductors)
    args = p.parse_args()
    app.TableModel.bind_all(args.dir)
    args.fn(args)


if __name__ == '__main__':
    main()
