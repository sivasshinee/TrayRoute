"""Command line: generate a hospital and run the benchmark planner."""

import argparse
import sys
import time
from collections import Counter

from trayroute.baseline import plan_baseline
from trayroute.check import check_plan, summarise
from trayroute.generate import PRESETS, generate
from trayroute.models import MEAL_TYPES, Plan


def _hospital_line(hospital, preset):
    return "Preset %s, seed %d: %d buildings, %d wards, %d patients, %d trolleys, %d staff, %d meals" % (
        preset, hospital.seed, len(hospital.buildings), len(hospital.wards), len(hospital.patients),
        len(hospital.trolleys), len(hospital.staff), len(hospital.meals))


def _cmd_generate(args):
    started = time.perf_counter()
    hospital = generate(args.preset, args.seed)
    print(_hospital_line(hospital, args.preset))
    conditions = Counter(c for p in hospital.patients.values() for c in p.conditions)
    several = sum(1 for p in hospital.patients.values() if len(p.conditions) > 1)
    print("Patients with more than one condition: %d" % several)
    for name, count in sorted(conditions.items()):
        print("  %-14s %d" % (name, count))
    print("Generated in %.2f s" % (time.perf_counter() - started))
    return 0


def _cmd_baseline(args):
    hospital = generate(args.preset, args.seed)
    meal_types = MEAL_TYPES if args.meal == "all" else (args.meal,)
    print(_hospital_line(hospital, args.preset))
    started = time.perf_counter()
    plan = plan_baseline(hospital, meal_types)
    planned = time.perf_counter() - started
    violations = check_plan(hospital, plan, meal_types)

    print("%-10s %6s %7s %10s %11s %8s" % ("Meal", "Trips", "Trays", "Unassigned", "Walking km", "On time"))
    for meal_type in meal_types:
        part = Plan(
            [t for t in plan.trips if t.meal_type == meal_type],
            {k: v for k, v in plan.unassigned.items() if k[1] == meal_type},
        )
        s = summarise(hospital, part)
        print("%-10s %6d %7d %10d %11.1f %7.1f%%" % (
            meal_type, s.trips, s.trays, s.unassigned, s.walking_km, 100.0 * s.on_time_rate))

    print("Planned in %.2f s" % planned)
    if not violations:
        print("Rule breaks: none")
        return 0
    kinds = Counter(v.kind for v in violations)
    print("Rule breaks: %d (%s)" % (len(violations), ", ".join("%s %d" % kv for kv in sorted(kinds.items()))))
    for violation in violations[: args.show]:
        print("  " + str(violation))
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="trayroute", description="Hospital meal-tray delivery planning.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("generate", "baseline"):
        p = sub.add_parser(name)
        p.add_argument("--preset", choices=tuple(PRESETS), default="small")
        p.add_argument("--seed", type=int, default=42)
        if name == "baseline":
            p.add_argument("--meal", choices=("all",) + MEAL_TYPES, default="all")
            p.add_argument("--show", type=int, default=5, help="How many rule breaks to print.")
    args = parser.parse_args(argv)
    if args.command == "generate":
        return _cmd_generate(args)
    return _cmd_baseline(args)


if __name__ == "__main__":
    sys.exit(main())
