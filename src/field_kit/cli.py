"""Command line interface for field-kit.

Two subcommands: ``merge`` (inventory plus survey export in, merged inventory
out) and ``build-form`` (write the offline HTML survey form). Exposed as the
``field-kit`` console script.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from field_kit.form_gen import write_form
from field_kit.merge import load_buildings_file, merge_surveys, write_buildings_csv


def main(argv: list[str] | None = None) -> int:
    """Run the ``field-kit`` command line.

    Parameters
    ----------
    argv : list of str or None, optional
        Arguments after the program name. ``None`` reads ``sys.argv``.

    Returns
    -------
    int
        Process exit code: 0 on success. Conflicts do not change the exit code;
        read the ``conflicts`` count printed by ``merge`` or use
        ``--conflicts-out``. Invalid arguments exit through ``argparse``
        (code 2); an unreadable or invalid input file raises.
    """
    parser = argparse.ArgumentParser(prog="field-kit", description="Offline field survey tools.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_merge = sub.add_parser("merge", help="Merge a survey export JSON into an inventory JSON.")
    p_merge.add_argument("inventory", type=Path, help="Existing inventory JSON array.")
    p_merge.add_argument("survey", type=Path, help="Survey export JSON array.")
    p_merge.add_argument("--out", type=Path, required=True, help="Output merged inventory JSON.")
    p_merge.add_argument(
        "--csv-out",
        type=Path,
        default=None,
        help="Optional CSV output path for school-screen.",
    )
    p_merge.add_argument(
        "--conflicts-out",
        type=Path,
        default=None,
        help="Optional JSON path for conflict records.",
    )

    p_form = sub.add_parser("build-form", help="Regenerate the offline HTML survey form.")
    p_form.add_argument("--out", type=Path, default=None, help="Optional HTML output path.")

    args = parser.parse_args(argv)
    if args.command == "build-form":
        out = write_form(args.out)
        print(f"Wrote form: {out}")
        return 0

    if args.command == "merge":
        inv = load_buildings_file(args.inventory)
        surv = load_buildings_file(args.survey)
        res = merge_surveys(inv, surv)

        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps([b.model_dump(mode="json") for b in res.buildings], indent=2) + "\n",
            encoding="utf-8",
        )
        if args.csv_out is not None:
            write_buildings_csv(res.buildings, args.csv_out)
        if args.conflicts_out is not None:
            args.conflicts_out.parent.mkdir(parents=True, exist_ok=True)
            args.conflicts_out.write_text(
                json.dumps([dataclasses.asdict(c) for c in res.conflicts], indent=2) + "\n",
                encoding="utf-8",
            )
        print(f"Merged {len(surv)} survey records; conflicts={len(res.conflicts)}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
