# TrayRoute

Meal-tray delivery planning for a generated hospital network.

Every patient must get a meal that fits all of their conditions, inside the
meal window, on a trolley that can carry it, delivered by staff who are on
shift. TrayRoute generates the hospital, checks plans against those rules,
and includes a simple benchmark planner to compare against.

All data is generated from a seed. Nothing is real.

## Run

Python 3.10 or newer. No packages to install.

```
python -m trayroute generate --preset small --seed 42
python -m trayroute baseline --preset small
python -m trayroute baseline --preset full --meal lunch --show 5
python -m unittest discover -s tests
```

## Presets

| Preset | Buildings | Patients | Trolleys | Staff | Meals per type |
|---|---|---|---|---|---|
| small  | 2  | 64     | 8     | 10    | 8  |
| medium | 6  | 2,400  | 60    | 80    | 12 |
| full   | 40 | 60,000 | 1,500 | 2,000 | 16 |

## Rules

| Rule | Where |
|---|---|
| Meal fits every condition (diabetes, kidney, heart, coeliac, soft diet, nut and dairy allergy) | `diet.py` |
| Meal windows: breakfast 07:00-08:00, lunch 12:00-13:00, tea 15:00-15:30, dinner 18:00-19:00 | `rules.py` |
| Hot food served within 30 minutes of leaving the kitchen, on a heated trolley | `rules.py`, `check.py` |
| Trolley capacity: small 20, large 40, heated 30 | `generate.py` |
| Staff on shift for the whole trip: early 06:00-14:30, late 11:00-19:30 | `generate.py`, `check.py` |
| A trolley or staff member is on one trip at a time | `check.py` |
| Every patient gets each meal once, or is unassigned with a reason | `check.py` |

Walking: kitchen at the building origin, wards on a grid, 30 m per floor for
the lift, 3 m between beds, 60 m per minute, 1 minute to serve a tray.

## Files

| File | What it does |
|---|---|
| `models.py` | Records for the hospital and for a plan (trips, stops, unassigned) |
| `generate.py` | Builds a hospital from a preset and seed |
| `diet.py` | Diet rules by condition |
| `walking.py` | Walking distance and arrival time for each stop on a trip |
| `check.py` | Finds every rule a plan breaks, and summarises a plan |
| `baseline.py` | Benchmark: one trolley per ward, fixed bed order, first meal that fits |
| `__main__.py` | Command line |

## Benchmark today

The benchmark is safe (no diet, capacity or heated-trolley breaks) but ignores
time. On the full hospital at lunch it serves about 63% of trays on time.

## Not built yet

- A planner that meets every rule at full scale and keeps walking distance low
- Replanning when a patient moves ward or a meal changes, touching only the affected trolleys
- A comparison against the exact best answer on small cases
- Timing at full scale

## License

MIT. See `LICENSE`.
