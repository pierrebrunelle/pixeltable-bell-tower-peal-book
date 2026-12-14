"""Change-ringing peal book built with Pixeltable.

`Towers` lists the towers and their rings of bells, `Peals` records each performance (method, changes, duration,
conductor) with computed columns for the stage name, the pace and whether it counts as a full peal, and `Ringers`
holds who rang which bell. Custom aggregates (`@pxt.uda` in `udfs.py`) roll the book up per tower and per conductor.
`cli.py` is a small command-line tool over these tables.
"""

import pixeltable as pxt
import pixeltable.functions as pxtf
from udfs import FULL_PEAL, mean_pace, method_tally, peals_at_least, stage_name

TableModel = pxt.model_base()


class Towers(TableModel, name='towers'):
    tower_id = pxt.Column(type=pxt.String, primary_key=True)
    place: pxt.String
    dedication: pxt.String
    bells: pxt.Int
    tenor_cwt: pxt.Float
    stage = stage_name(bells)


class Peals(TableModel, name='peals'):
    peal_id = pxt.Column(type=pxt.String, primary_key=True)
    tower_id: pxt.String
    rung_on: pxt.Date
    changes: pxt.Int
    duration_min: pxt.Float | None
    conductor: pxt.String | None
    footnote: pxt.String | None
    method_name: pxt.String | None
    changes_per_min = (changes / duration_min).round(1)
    full_peal = changes >= FULL_PEAL


class Ringers(TableModel, name='ringers'):
    entry_id = pxt.Column(value=pxtf.uuid.uuid7(), primary_key=True)
    peal_id: pxt.String
    bell: pxt.Int
    ringer: pxt.String


@pxt.query
def peals_at_tower(tower_id: str):
    return (
        Peals.where(Peals.tower_id == tower_id)
        .order_by(Peals.rung_on)
        .select(Peals.peal_id, Peals.rung_on, Peals.method_name, Peals.changes, Peals.changes_per_min)
    )


def tower_summary():
    """Per tower: performances, full peals, quarter peals or longer, mean pace and the methods rung."""
    return Peals.group_by(Peals.tower_id).select(
        Peals.tower_id,
        performances=pxtf.count(Peals.peal_id),
        full_peals=peals_at_least(Peals.changes),
        quarters_or_more=peals_at_least(Peals.changes, threshold=1250),
        mean_pace=mean_pace(Peals.changes, Peals.duration_min),
        methods=method_tally(Peals.method_name),
    )


def conductor_summary():
    """Per conductor: full peals called and total changes."""
    return Peals.group_by(Peals.conductor).select(
        Peals.conductor,
        full_peals=peals_at_least(Peals.changes),
        total_changes=pxtf.sum(Peals.changes),
    )
