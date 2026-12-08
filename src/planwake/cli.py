import argparse
import sys
from pathlib import Path

import psycopg

from planwake.errors import PlanwakeError
from planwake.lab import config_from_env, setup_case, write_env
from planwake.workload import DEFAULT_WORKLOAD, load_workload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="planwake", description="Compare PostgreSQL lab runs")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="validate a reviewed workload without PostgreSQL")
    check.add_argument("--workload", type=Path, default=DEFAULT_WORKLOAD)
    env = commands.add_parser("init-env", help="create private local fixture credentials")
    env.add_argument("--env-file", type=Path, default=Path(".env"))
    setup = commands.add_parser("setup", help="seed the two disposable fixture databases")
    setup.add_argument("--workload", type=Path, default=DEFAULT_WORKLOAD)
    setup.add_argument("--env-file", type=Path, default=Path(".env"))
    setup.add_argument("--case", default="target-loans")
    setup.add_argument("--reset", action="store_true", help="rebuild the Planwake fixtures")
    args = parser.parse_args(argv)
    try:
        if args.command == "init-env":
            write_env(args.env_file)
            print(f"Created {args.env_file}")
        elif args.command == "setup":
            workload = load_workload(args.workload)
            case = workload.case(args.case)
            setup_case(
                config_from_env(args.env_file, setup=True), workload.seed, case, reset=args.reset
            )
            print(
                f"{case.name} | {case.baseline_variant} / {case.candidate_variant}"
                f" | seed {workload.seed}"
            )
        else:
            workload = load_workload(args.workload)
            print(f"{workload.name} | {len(workload.cases)} cases | {workload.fingerprint[:12]}")
    except PlanwakeError as exc:
        print(f"planwake: {exc}", file=sys.stderr)
        return 2
    except psycopg.Error as exc:
        print(
            f"planwake: PostgreSQL operation failed ({exc.sqlstate or 'no SQLSTATE'})",
            file=sys.stderr,
        )
        return 2
    return 0
