"""Import a downloaded test case folder into Postgres.

Usage, from the project root:
    python scripts/import_test_cases.py <folder>

Finds every problems/<slug>/testcases.json and
custom_problems/<id>/testcases.json below <folder>. Every file is checked
before anything is written. Safe to run again: files are replaced.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from app.services.storage import storage_service  # noqa: E402


def main(folder: Path) -> None:
    files = {}
    for file in sorted(folder.rglob("testcases.json")):
        path = "/".join(file.parts[-3:])
        if not path.startswith(("problems/", "custom_problems/")):
            sys.exit(f"Unexpected location: {file}")
        cases = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(cases, list) or not cases:
            sys.exit(f"Not a non-empty list of test cases: {file}")
        for case in cases:
            if not {"input", "expected_output", "is_sample"} <= case.keys():
                sys.exit(f"Test case with missing fields: {file}")
        files[path] = cases

    if not files:
        sys.exit(f"No testcases.json files found in {folder}")

    for path, cases in files.items():
        storage_service.save(path, cases)
        print(f"{path}: {len(cases)} test cases")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
