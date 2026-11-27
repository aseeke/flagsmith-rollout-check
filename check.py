# /// script
# requires-python = ">=3.10"
# dependencies = ["flagsmith==6.7.0"]
# ///
import argparse
import json
import sys
from pathlib import Path

from flagsmith import Flagsmith
from flagsmith.exceptions import FlagsmithAPIError, FlagsmithFeatureDoesNotExistError
from flagsmith.offline_handlers import LocalFileHandler


def main():
    parser = argparse.ArgumentParser(description="Check a Flagsmith rollout before publishing it.")
    parser.add_argument("snapshot", type=Path, help="Flagsmith environment document")
    parser.add_argument("expectations", type=Path, help="JSON list of rollout expectations")
    args = parser.parse_args()
    try:
        cases = json.loads(args.expectations.read_text(encoding="utf-8"))
        if not isinstance(cases, list) or not cases:
            raise ValueError("expectations must be a nonempty list")

        client = Flagsmith(
            offline_mode=True,
            offline_handler=LocalFileHandler(str(args.snapshot)),
        )
        failed = 0
        report = []
        for case in cases:
            name = case["name"]
            feature = case["flag"]
            expected = case["enabled"]
            if not isinstance(expected, bool):
                raise ValueError(f"{name}: enabled must be true or false")
            identity = case.get("identity")
            flags = (
                client.get_environment_flags()
                if identity is None
                else client.get_identity_flags(identity, traits=case.get("traits", {}))
            )
            try:
                flag = flags.get_flag(feature)
            except FlagsmithFeatureDoesNotExistError:
                actual = "missing flag"
            else:
                actual = {"enabled": flag.enabled}
                if "value" in case:
                    actual["value"] = flag.value
            wanted = {"enabled": expected}
            if "value" in case:
                wanted["value"] = case["value"]
            matches = actual == wanted
            failed += not matches
            status = "PASS" if matches else "FAIL"
            report.append(
                f"{status} {name} [{feature}]"
                f" | expected {json.dumps(wanted)} | got {json.dumps(actual)}"
            )
    except (FlagsmithAPIError, KeyError, OSError, TypeError, ValueError) as error:
        print(f"Cannot check rollout: {error}", file=sys.stderr)
        return 2

    print(*report, sep="\n")
    print(f"{len(cases) - failed}/{len(cases)} passed")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
