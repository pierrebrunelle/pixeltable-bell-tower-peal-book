<!-- pixeltable-example-app: 20261214-bell-tower-peal-book -->
# church bell change ringing CLI built with Pixeltable

![church bell change ringing CLI built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-bell-tower-peal-book?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

Bell ringers record every performance in a peal book: the tower, the method (Plain Bob Major, Stedman Cinques, ...), the number of changes, how long it took and who conducted. This app keeps that book in three Pixeltable tables. Towers derives the stage name (Major, Royal, Maximus) from the number of bells with a small UDF; Peals computes the pace in changes per minute and flags full peals (5000+ changes) as expressions. The roll-ups are custom aggregates written with @pxt.uda: full peals and quarter peals per tower (one aggregate, with a constant threshold), mean pace that skips performances without a recorded duration, and a ranked tally of the methods rung. cli.py is an argparse tool over the tables (seed, ring, tower, summary, conductors) that works the same against a local catalog or a hosted Pixeltable Cloud database. SCHEMA_EVOLUTION.md walks the schema forward the way a real project changes: add nullable columns, make a required column nullable, change a computed column's expression and recompute it, copy a column into its new name, and drop the old one with --allow-destructive. It also shows how to put the Pixeltable skill next to the code for coding agents (pxt skills install) and how to sign in to Pixeltable Cloud (pxt login, pxt whoami).

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **Importable UDF module**: UDFs live in `udfs.py`; tables and queries live in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt` |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `SCHEMA_EVOLUTION.md` | Sample data |
| `app.py` | Tables declared as Python classes and `@pxt.query` functions |
| `cli.py` | Part of the church bell change ringing API example built with Pixeltable |
| `data/peals.csv` | Sample data |
| `data/ringers.csv` | Sample data |
| `data/towers.csv` | Sample data |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable>=0.7.27`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `towers` | `tower_id`, `place`, `dedication`, `bells`, `tenor_cwt` | `stage` |
| `peals` | `peal_id`, `tower_id`, `rung_on`, `changes`, `duration_min`, `conductor`, `footnote`, `method_name` | `changes_per_min` |
| `ringers` | `peal_id`, `bell`, `ringer` | `entry_id` |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-bell-tower-peal-book?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-bell-tower-peal-book?quickstart=1)). The dev container installs Python 3.12 and `pixeltable>=0.7.27` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and run the app:

   ```bash
   pxt schema update app.py peals
   python cli.py seed                      # load data/*.csv
   python cli.py ring P-013 T-BRK 2026-12-12 'Plain Bob Royal' 5000 --minutes 196 --conductor 'J. Okafor'
   python cli.py summary                   # per tower: full peals, quarters, mean pace, methods (custom aggregates)
   python cli.py conductors                # per conductor: full peals called, total changes
   python cli.py tower T-ALD               # performances at one tower (a @pxt.query)
   pxt get peals/peals P-013               # look up a row by primary key
   pxt history peals/peals -n 5
   ```


## Quickstart

Requires Python 3.11+ and `pixeltable>=0.7.27`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-bell-tower-peal-book.git
cd pixeltable-bell-tower-peal-book
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `peals`
pxt schema update app.py peals

python cli.py seed                      # load data/*.csv
python cli.py ring P-013 T-BRK 2026-12-12 'Plain Bob Royal' 5000 --minutes 196 --conductor 'J. Okafor'
python cli.py summary                   # per tower: full peals, quarters, mean pace, methods (custom aggregates)
python cli.py conductors                # per conductor: full peals called, total changes
python cli.py tower T-ALD               # performances at one tower (a @pxt.query)
pxt get peals/peals P-013               # look up a row by primary key
pxt history peals/peals -n 5
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
```

Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.stage_name`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def stage_name(bells: int) -> str:
    """Change-ringing stage name for a number of working bells (8 -> Major)."""
    return STAGES.get(bells, f'{bells}-bell')
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`stage`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
class Towers(TableModel, name='towers'):
    tower_id = pxt.Column(type=pxt.String, primary_key=True)
    place: pxt.String
    dedication: pxt.String
    bells: pxt.Int
    tenor_cwt: pxt.Float
    stage = stage_name(bells)
```

**3. Queries are functions (`app.py`).** `@pxt.query` wraps a Pixeltable query so it can be called from Python or exposed as a route:

```python
# app.py
@pxt.query
def peals_at_tower(tower_id: str):
    return (
        Peals.where(Peals.tower_id == tower_id)
        .order_by(Peals.rung_on)
        .select(Peals.peal_id, Peals.rung_on, Peals.method_name, Peals.changes, Peals.changes_per_min)
    )
```

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.27 · Python, incremental computed columns · Licensed under Apache-2.0.</sub>
