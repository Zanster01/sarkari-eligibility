"""CLI: python3 -m sarkari_eligibility demo | list | check profile.json | ask"""
from __future__ import annotations

import argparse
import json
import sys

from .engine import DISCLAIMER, evaluate, format_report
from .schemes import PROFILE_FIELDS, SCHEMES

DEMO_PROFILE = {  # entirely fictional person
    "age": 34, "annual_income": 180000, "state": "Uttar Pradesh", "category": "obc",
    "gender": "female", "education": "secondary", "occupation": "farmer",
    "rural": True, "low_income_household": True, "has_bank_account": True,
    "is_income_tax_payer": False, "land_acres": 1.5, "owns_pucca_house": False,
    "daughter_age": 7, "is_pregnant_or_lactating": False,
    "documents_have": ["Aadhaar"],
}


def _ask():
    print("Answer each question (blank = skip / unknown). Fictional demo data only.\n")
    profile = {}
    for field, hint in PROFILE_FIELDS.items():
        raw = input(f"{field} ({hint}): ").strip()
        if not raw:
            continue
        if raw.lower() in ("true", "yes", "y"):
            profile[field] = True
        elif raw.lower() in ("false", "no", "n"):
            profile[field] = False
        else:
            try:
                profile[field] = int(raw) if raw.isdigit() else float(raw)
            except ValueError:
                profile[field] = raw.lower()
    return profile


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sarkari-eligibility",
        description="Which government schemes might you qualify for - with reasons and a document checklist.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="run a fictional demo profile")
    sub.add_parser("list", help="list encoded schemes")
    sub.add_parser("ask", help="interactive questionnaire")
    p = sub.add_parser("check", help="evaluate a profile JSON file")
    p.add_argument("file")
    p.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.cmd == "list":
        for s in SCHEMES:
            print(f"{s['id']:<18} {s['name']} [{s['level']}]")
        print(f"\n{len(SCHEMES)} schemes encoded. {DISCLAIMER}")
    elif args.cmd == "demo":
        print(format_report(DEMO_PROFILE, evaluate(DEMO_PROFILE)))
    elif args.cmd == "ask":
        profile = _ask()
        print("\n" + format_report(profile, evaluate(profile)))
    elif args.cmd == "check":
        with open(args.file, encoding="utf-8") as fh:
            profile = json.load(fh)
        results = evaluate(profile)
        print(json.dumps({"profile": profile, "results": results,
                          "disclaimer": DISCLAIMER}, indent=2)
              if args.json else format_report(profile, results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
