# Evolving the peal book schema

The first version of `app.py` stored the method in `method` and required a conductor. Real peal books change: some
performances have no recorded conductor, footnotes get added, and `method` was renamed to `method_name`. Each step
below is one edit to `app.py` and one `pxt schema` command; `pxt schema diff` shows the plan first (exit 2 = changes
pending).

## 1. Additive changes (no flag needed)

```python
class Peals(TableModel, name='peals'):
    ...
    conductor: pxt.String | None          # was pxt.String: altered in place
    footnote: pxt.String | None           # new, nullable (the table has rows)
    method_name: pxt.String | None        # the new name for `method`
    changes_per_min = (changes / duration_min).round(1)   # new expression
```

```bash
pxt schema diff app.py peals
pxt schema update app.py peals
pxt recompute peals/peals changes_per_min -f   # existing rows keep their old values until you recompute
```

## 2. Copy the values into the new column

```python
import pixeltable as pxt
t = pxt.get_table('peals/peals')
t.where(t.method_name == None).update({'method_name': t.method})
```

## 3. Drop the old column (destructive)

Remove `method: pxt.String` from the model and point the queries and aggregates at `method_name`:

```bash
pxt schema update app.py peals                          # refuses (exit 3): 1 destructive operation
pxt schema update app.py peals --allow-destructive -f   # drops `method` and its data
pxt history peals/peals -n 8                             # every step is a version
```

## Custom aggregates

`udfs.py` defines three `@pxt.uda` aggregators. `__init__()` takes constant arguments, `update()` takes one row's
values, and the return hint of `value()` sets the result type:

```python
Peals.group_by(Peals.tower_id).select(
    Peals.tower_id,
    full_peals=peals_at_least(Peals.changes),                        # threshold defaults to 5000
    quarters_or_more=peals_at_least(Peals.changes, threshold=1250),  # a constant, passed by keyword
    mean_pace=mean_pace(Peals.changes, Peals.duration_min),          # rows with a null duration are skipped
    methods=method_tally(Peals.method_name),                         # Json: [{'method': ..., 'n': ...}]
)
```

Aggregates run in queries only: adding one as a computed column fails with
`aggregate functions are not supported in computed columns`.

## The skill for coding agents, and signing in

```bash
pxt skills install      # copies the Pixeltable skill into .claude/skills/ and .agents/skills/ in this directory
pxt login               # prints a code and a URL; confirm it in any browser
pxt whoami              # which credential is in use, and whether Pixeltable Cloud accepts it
```

An API key in `PIXELTABLE_API_KEY` takes precedence over a `pxt login` session.
