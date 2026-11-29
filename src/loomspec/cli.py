from argparse import ArgumentParser, FileType
from json import dump, load
import sys
from .cases import load_case, list_cases, csv_receipt
from .workflow import run_case


def weave_order_args():
    surface = ArgumentParser(description="织厂坯布订单找机")
    panels = surface.add_subparsers(required=True, dest="mode")
    panels.add_parser("list")
    built_in = panels.add_parser("replay")
    built_in.add_argument(
        "scenario", choices=tuple(item["id"] for item in list_cases())
    )
    built_in.add_argument("--query", dest="query_override")
    built_in.add_argument("--csv")
    imported = panels.add_parser("search")
    imported.add_argument("case", type=FileType("r", encoding="utf-8"))
    return surface


def main():
    shell = weave_order_args()
    flags = shell.parse_args()
    try:
        if flags.mode == "list":
            evidence = list_cases()
        elif flags.mode == "search":
            with flags.case as source:
                evidence = run_case(load(source))
        else:
            replay = load_case(flags.scenario)
            if flags.query_override is not None:
                replay["request"]["query"] = flags.query_override
            evidence = run_case(replay)
            if flags.csv is not None:
                with open(flags.csv, "wb") as proof:
                    proof.write(csv_receipt(evidence))
    except (OSError, ValueError) as failure:
        shell.error(str(failure))
    dump(evidence, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
