#!/usr/bin/env python3
"""Validate AWS Glue job config.json files under etl/.

Used by .github/workflows/etl-validate.yml (PR check) and etl-deploy.yml
(defense-in-depth before deploy). Stdlib-only; runs on any Python >= 3.10.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_TAGS = frozenset(
    {"Application", "BudgetOwner", "Environment", "ManagedBy", "Name", "Project", "Team"}
)
ALLOWED_WORKER_TYPES = frozenset({"G.1X", "G.2X", "G.4X", "G.8X"})
ALLOWED_EXEC_CLASSES = frozenset({"STANDARD", "FLEX"})
ROLE_PREFIX_RE = re.compile(r"^arn:aws:iam::891377241798:role/AWSGlueServiceRole-")
SCRIPT_LOCATION_RE = re.compile(
    r"^s3://aws-glue-assets-891377241798-us-east-1/scripts/csm-agent/(?P<name>[A-Za-z0-9_]+)\.py$"
)


class ValidationFailure(Exception):
    pass


def _ensure(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_config(path: Path, expected_name: str | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        cfg = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        return ([f"{path}: invalid JSON: {exc}"], [])

    folder_name = path.parent.name
    name = cfg.get("Name")
    _ensure(name == folder_name, f"{path}: Name={name!r} must equal folder {folder_name!r}", errors)
    if expected_name is not None:
        _ensure(name == expected_name, f"{path}: Name={name!r} != --job-name {expected_name!r}", errors)

    command = cfg.get("Command", {})
    _ensure(command.get("Name") == "glueetl", f"{path}: Command.Name must be 'glueetl'", errors)
    _ensure(
        command.get("PythonVersion") == "3",
        f"{path}: Command.PythonVersion must be '3' (Glue 5.1 runs Python 3.11)",
        errors,
    )

    script_loc = command.get("ScriptLocation")
    if script_loc is not None:
        match = SCRIPT_LOCATION_RE.match(script_loc)
        _ensure(
            match is not None and match.group("name") == name,
            f"{path}: Command.ScriptLocation does not match convention "
            f"s3://aws-glue-assets-891377241798-us-east-1/scripts/csm-agent/{name}.py",
            errors,
        )
        warnings.append(
            f"{path}: Command.ScriptLocation is set; it will be auto-derived during deploy. "
            "Consider removing it from config.json."
        )

    _ensure(cfg.get("GlueVersion") == "5.1", f"{path}: GlueVersion must be '5.1'", errors)

    role = cfg.get("Role", "")
    _ensure(
        bool(ROLE_PREFIX_RE.match(role)),
        f"{path}: Role={role!r} must start with arn:aws:iam::891377241798:role/AWSGlueServiceRole-",
        errors,
    )

    timeout = cfg.get("Timeout")
    _ensure(
        isinstance(timeout, int) and 1 <= timeout <= 240,
        f"{path}: Timeout must be int 1..240, got {timeout!r}",
        errors,
    )

    max_retries = cfg.get("MaxRetries")
    _ensure(
        isinstance(max_retries, int) and 0 <= max_retries <= 2,
        f"{path}: MaxRetries must be int 0..2, got {max_retries!r}",
        errors,
    )

    exec_prop = cfg.get("ExecutionProperty", {})
    _ensure(
        exec_prop.get("MaxConcurrentRuns") == 1,
        f"{path}: ExecutionProperty.MaxConcurrentRuns must be 1",
        errors,
    )

    worker_type = cfg.get("WorkerType")
    _ensure(
        worker_type in ALLOWED_WORKER_TYPES,
        f"{path}: WorkerType={worker_type!r} must be one of {sorted(ALLOWED_WORKER_TYPES)}",
        errors,
    )

    workers = cfg.get("NumberOfWorkers")
    _ensure(
        isinstance(workers, int) and 2 <= workers <= 50,
        f"{path}: NumberOfWorkers must be int 2..50, got {workers!r}",
        errors,
    )

    exec_class = cfg.get("ExecutionClass")
    _ensure(
        exec_class in ALLOWED_EXEC_CLASSES,
        f"{path}: ExecutionClass={exec_class!r} must be one of {sorted(ALLOWED_EXEC_CLASSES)}",
        errors,
    )

    tags = cfg.get("Tags", {})
    if not isinstance(tags, dict):
        errors.append(f"{path}: Tags must be an object")
    else:
        missing = REQUIRED_TAGS - tags.keys()
        if missing:
            errors.append(f"{path}: Tags missing required keys: {sorted(missing)}")
        if "Name" in tags:
            _ensure(
                tags["Name"] == name,
                f"{path}: Tags.Name={tags['Name']!r} must equal Name {name!r}",
                errors,
            )

    args = cfg.get("DefaultArguments", {})
    if args.get("--enable-job-insights") == "true":
        warnings.append(
            f"{path}: DefaultArguments['--enable-job-insights'] is 'true'; "
            "current convention is 'false' (cost control)."
        )

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Path(s) to config.json")
    parser.add_argument(
        "--job-name",
        default=None,
        help="If set, asserts the config's Name field equals this value (single-config use).",
    )
    parsed = parser.parse_args(argv)

    if parsed.job_name is not None and len(parsed.paths) != 1:
        print("--job-name requires exactly one config path", file=sys.stderr)
        return 2

    total_errors = 0
    for raw in parsed.paths:
        path = Path(raw)
        if not path.is_file():
            print(f"{path}: file not found", file=sys.stderr)
            total_errors += 1
            continue
        errors, warnings = validate_config(path, parsed.job_name)
        for w in warnings:
            print(f"warning: {w}")
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        total_errors += len(errors)

    if total_errors:
        print(f"\nFAILED: {total_errors} validation error(s).", file=sys.stderr)
        return 1
    print(f"OK: validated {len(parsed.paths)} config file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
