"""Run deterministic regression fixtures; does not evaluate LLM model quality."""
import json
from pathlib import Path
from app.core import compare_skills


def main() -> int:
    fixtures = json.loads((Path(__file__).resolve().parents[1] / 'evaluation' / 'fixtures.json').read_text())
    passed = 0
    for index, case in enumerate(fixtures, start=1):
        actual = compare_skills(case['job'], case['skills'])['not_demonstrated']
        good = actual == case['expected_gaps']
        print(f"case {index}: {'PASS' if good else 'FAIL'} (actual={actual})")
        passed += good
    print(f'Passing fixtures: {passed}/{len(fixtures)}')
    return 0 if passed == len(fixtures) else 1


if __name__ == '__main__':
    raise SystemExit(main())
