"""Seed the built-in problems and their test cases.

Run from the project root, after applying migrations:
    python scripts/seed_problems.py

Safe to run again: an existing problem keeps its row (including any edits)
and only has its test cases replaced. Test cases are generated from a fixed
random seed, and every expected output comes from the solver next to it.
"""

import random
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

BIG = 10**9


# ── Solvers: one per problem, stdin text in, stdout text out ──────────────────


def _array(text: str) -> tuple[list[int], list[int]]:
    """Split input into the integers of line 1 and the integers of line 2."""
    first, second = text.split("\n")
    return [int(x) for x in first.split()], [int(x) for x in second.split()]


def _yes_no(value: bool) -> str:
    return "YES" if value else "NO"


def solve_two_sum(text: str) -> str:
    (_, target), nums = _array(text)
    seen: set[int] = set()
    for x in nums:
        if target - x in seen:
            return "YES"
        seen.add(x)
    return "NO"


def solve_binary_search(text: str) -> str:
    (_, target), nums = _array(text)
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return str(mid)
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return "-1"


def solve_valid_parentheses(text: str) -> str:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    for c in text:
        if c not in pairs:
            stack.append(c)
        elif not stack or stack.pop() != pairs[c]:
            return "NO"
    return _yes_no(not stack)


def solve_maximum_subarray(text: str) -> str:
    _, nums = _array(text)
    best = current = nums[0]
    for x in nums[1:]:
        current = max(x, current + x)
        best = max(best, current)
    return str(best)


def solve_climbing_stairs(text: str) -> str:
    a, b = 1, 1
    for _ in range(int(text)):
        a, b = b, a + b
    return str(a)


def solve_coin_change(text: str) -> str:
    (_, amount), coins = _array(text)
    impossible = amount + 1
    fewest = [0] + [impossible] * amount
    for coin in coins:
        for total in range(coin, amount + 1):
            fewest[total] = min(fewest[total], fewest[total - coin] + 1)
    return str(fewest[amount] if fewest[amount] < impossible else -1)


def solve_contains_duplicate(text: str) -> str:
    _, nums = _array(text)
    return _yes_no(len(set(nums)) < len(nums))


def solve_find_minimum(text: str) -> str:
    _, nums = _array(text)
    return str(min(nums))


def solve_valid_anagram(text: str) -> str:
    s, t = text.split("\n")
    return _yes_no(sorted(s) == sorted(t))


# ── Hidden test inputs ────────────────────────────────────────────────────────


def _fmt(first: tuple[int, ...], nums: list[int]) -> str:
    return " ".join(map(str, first)) + "\n" + " ".join(map(str, nums))


def _with_n(nums: list[int], *rest: int) -> str:
    return _fmt((len(nums), *rest), nums)


def _shuffled(rng: random.Random, items: list) -> list:
    return rng.sample(items, len(items))


def hidden_two_sum(rng: random.Random) -> list[str]:
    cases = [
        _with_n([3, 3], 6),
        _with_n([3, 4], 6),  # must not use the same element twice
        _with_n([0, 0], 0),
        _with_n([0, 5, 9], 0),
        _with_n([-3, 4, 1, 2], 1),
        _with_n([-1, -2, 0, 1, 2], -3),
        _with_n([-5, -9, -20], 14),
        _with_n([BIG, -BIG], 0),
        _with_n([BIG, BIG, BIG], -BIG),
        _with_n([1, 999999999], BIG),
        _with_n([5, 1, 2, 3, 5], 10),  # pair is the first and last element
    ]
    for _ in range(6):
        nums = [rng.randint(-50, 50) for _ in range(rng.randint(5, 20))]
        cases.append(_with_n(nums, rng.randint(-100, 100)))
    # All even with an odd target: no pair, so a full search is needed.
    evens = [2 * x for x in rng.sample(range(-(10**6), 10**6), 10**5)]
    cases.append(_with_n(evens, 777))
    # The only pair is at the two ends.
    far = [2 * x for x in rng.sample(range(1, 10**6), 10**5 - 2)]
    cases.append(_with_n([1, *far, -BIG], 1 - BIG))
    return cases


def hidden_binary_search(rng: random.Random) -> list[str]:
    cases = [
        _with_n([7], 8),
        _with_n([1, 3], 1),
        _with_n([1, 3], 3),
        _with_n([1, 3], 2),
        _with_n([1, 3, 5, 7], 0),
        _with_n([1, 3, 5, 7], 9),
        _with_n([-5, -3, -1, 1, 3], -3),
        _with_n([-2, 0, 2], 0),
        _with_n([-BIG, 0, BIG], BIG),
        _with_n([-BIG, 0, BIG], -BIG),
    ]
    for _ in range(6):
        nums = sorted(rng.sample(range(-200, 200), rng.randint(5, 40)))
        cases.append(_with_n(nums, rng.choice(nums)))
    large = sorted(rng.sample(range(-BIG, BIG), 10**5))
    cases.append(_with_n(large, large[98765]))
    odds = [2 * i + 1 for i in range(-50000, 50000)]
    cases.append(_with_n(odds, 1234))
    return cases


def _balanced(rng: random.Random, pairs: int) -> str:
    out: list[str] = []
    stack: list[str] = []
    opened = 0
    while opened < pairs or stack:
        if opened < pairs and (not stack or rng.random() < 0.55):
            pair = rng.choice(["()", "[]", "{}"])
            out.append(pair[0])
            stack.append(pair[1])
            opened += 1
        else:
            out.append(stack.pop())
    return "".join(out)


def hidden_valid_parentheses(rng: random.Random) -> list[str]:
    cases = [
        "(", ")", "([)]", "{[]}", "((()", "())", ")(", "{[}]", "[({})]", "(((())))",
        "()[]{}(", "}()[]",
    ]
    cases += [_balanced(rng, rng.randint(5, 30)) for _ in range(4)]
    large = _balanced(rng, 5000)
    cases.append(large)
    cases.append("(" * 5000 + ")" * 5000)
    cases.append("[" * 10000)
    # Counts still match, but one closing bracket has the wrong type.
    cases.append("(" * 2500 + "[" * 2500 + ")" + "]" * 2500 + ")" * 2499)
    return cases


def hidden_maximum_subarray(rng: random.Random) -> list[str]:
    cases = [
        _with_n([-7]),
        _with_n([0]),
        _with_n([-1, -2, -3, -4]),
        _with_n([-4, -3, -1, -2]),
        _with_n([1, 2, 3, 4, 5, 6]),
        _with_n([0, 0, 0, 0, 0]),
        _with_n([-5, 4, -1, 4, -5]),
        _with_n([100, -200, 100, 100]),
        _with_n([2, 3, -100, 2, 3, 4]),
        _with_n([3, -1, 4, -1, 5, -9, 2]),
    ]
    for _ in range(6):
        cases.append(_with_n([rng.randint(-30, 30) for _ in range(rng.randint(5, 40))]))
    cases.append(_with_n([rng.randint(-(10**6), 10**6) for _ in range(10**5)]))
    # Sum is 10^11, which does not fit in 32 bits.
    cases.append(_with_n([10**6] * 10**5))
    cases.append(_with_n([-(10**6)] * 10**5))
    return cases


def hidden_climbing_stairs(rng: random.Random) -> list[str]:
    return [str(n) for n in (3, 4, 6, 7, 8, 9, 10, 13, 17, 20, 25, 30, 35, 40, 43, 44, 45)]


def hidden_coin_change(rng: random.Random) -> list[str]:
    cases = [
        _with_n([1, 2], 0),
        _with_n([1], 1),
        _with_n([2], 5),
        _with_n([1, 3, 4], 6),  # greedy gives 3, the answer is 2
        _with_n([1, 6, 9], 12),  # greedy gives 4, the answer is 2
        _with_n([3, 5], 11),
        _with_n([5, 10], 3),
        _with_n([9, 6, 1], 11),
        _with_n([1, 5, 10, 25], 99),
        _with_n([186, 419, 83, 408], 6249),
    ]
    for _ in range(5):
        coins = rng.sample(range(2, 60), rng.randint(2, 6))
        cases.append(_with_n(coins, rng.randint(50, 500)))
    cases.append(_with_n([1], 10**4))
    cases.append(_with_n(rng.sample(range(1, 1001), 12), 10**4))
    cases.append(_with_n([2 * x for x in rng.sample(range(1, 501), 12)], 9999))
    return cases


def hidden_contains_duplicate(rng: random.Random) -> list[str]:
    cases = [
        _with_n([1]),
        _with_n([5, 5]),
        _with_n([5, -5]),
        _with_n([0, 0, 0]),
        _with_n([1, 2, 3, 4, 1]),  # duplicate is not adjacent
        _with_n([-1, -2, -3, -1]),
        _with_n([BIG, -BIG, BIG]),
        _with_n([BIG, -BIG, 0]),
    ]
    for size in (10, 20, 30):
        cases.append(_with_n(rng.sample(range(-100, 100), size)))
        nums = rng.sample(range(-100, 100), size)
        cases.append(_with_n(_shuffled(rng, [*nums, nums[0]])))
    large = rng.sample(range(-BIG, BIG), 10**5)
    cases.append(_with_n(large))
    cases.append(_with_n([*large[:-1], large[0]]))
    return cases


def _rotated(nums: list[int], by: int) -> list[int]:
    return nums[by:] + nums[:by]


def hidden_find_minimum(rng: random.Random) -> list[str]:
    cases = [
        _with_n([7]),
        _with_n([1, 2]),
        _with_n([2, 1]),
        _with_n([1, 2, 3, 4, 5]),  # rotated all the way round
        _with_n([2, 3, 4, 5, 1]),
        _with_n([5, 1, 2, 3, 4]),
        _with_n([-1, 0, 3, -9, -5]),
        _with_n([5000, -5000]),
    ]
    for _ in range(6):
        nums = sorted(rng.sample(range(-300, 300), rng.randint(5, 40)))
        cases.append(_with_n(_rotated(nums, rng.randrange(len(nums)))))
    for by in (0, 1, 2500, 4999):
        nums = sorted(rng.sample(range(-5000, 5001), 5000))
        cases.append(_with_n(_rotated(nums, by)))
    return cases


def hidden_valid_anagram(rng: random.Random) -> list[str]:
    def word(size: int, letters: str = "abcdefghijklmnopqrstuvwxyz") -> str:
        return "".join(rng.choice(letters) for _ in range(size))

    def shuffle(text: str) -> str:
        return "".join(_shuffled(rng, list(text)))

    cases = [
        "a\na",
        "a\nb",
        "ab\nba",
        "ab\na",
        "a\nab",
        "aab\nabb",  # same letters, different counts
        "ac\nbb",  # same character sum
        "listen\nsilent",
        "aaaa\naaa",
    ]
    for size in (8, 15, 30):
        s = word(size, "abcde")
        cases.append(f"{s}\n{shuffle(s)}")
        cases.append(f"{s}\n{shuffle(s[:-1] + ('a' if s[-1] != 'a' else 'b'))}")
    large = word(5 * 10**4)
    cases.append(f"{large}\n{shuffle(large)}")
    cases.append(f"{large}\n{shuffle(large[:-1] + ('a' if large[-1] != 'a' else 'b'))}")
    return cases


# ── Problem definitions ───────────────────────────────────────────────────────

PROBLEMS = [
    {
        "slug": "two-sum",
        "title": "Two Sum",
        "difficulty": "easy",
        "points": 100,
        "description": (
            "Given an array of `N` integers and a target value `T`, determine if there exist "
            "two **distinct** elements in the array that sum to `T`.\n\n"
            "Two elements are distinct if they are at different positions; their values may be equal."
        ),
        "input_format": (
            "- First line: two integers `N` and `T`.\n"
            "- Second line: `N` space-separated integers."
        ),
        "output_format": "Print `YES` if such a pair exists, otherwise print `NO`.",
        "constraints": (
            "- `2 ≤ N ≤ 10^5`\n"
            "- `-10^9 ≤ T ≤ 10^9`\n"
            "- `-10^9 ≤ A[i] ≤ 10^9`"
        ),
        "samples": ["5 9\n2 7 11 15 1", "3 100\n1 2 3"],
        "hidden": hidden_two_sum,
        "solve": solve_two_sum,
    },
    {
        "slug": "binary-search",
        "title": "Binary Search",
        "difficulty": "easy",
        "points": 100,
        "description": (
            "Given a **sorted** array of `n` distinct integers and a `target` value, "
            "return the **0-based index** of `target` in the array.\n\n"
            "If `target` is not present, return `-1`.\n\n"
            "Your solution should run in **O(log n)** time."
        ),
        "input_format": (
            "- First line: two integers `n` and `target`.\n"
            "- Second line: `n` space-separated integers in strictly ascending order."
        ),
        "output_format": (
            "Print a single integer — the 0-based index of `target`, or `-1` if not found."
        ),
        "constraints": (
            "- `1 ≤ n ≤ 10^5`\n"
            "- `-10^9 ≤ nums[i], target ≤ 10^9`\n"
            "- All elements are distinct and sorted in ascending order."
        ),
        "samples": ["5 3\n1 2 3 4 5", "5 6\n1 2 3 4 5", "1 7\n7"],
        "hidden": hidden_binary_search,
        "solve": solve_binary_search,
    },
    {
        "slug": "valid-parentheses",
        "title": "Valid Parentheses",
        "difficulty": "easy",
        "points": 100,
        "description": (
            "Given a string `s` containing only the characters `(`, `)`, `{`, `}`, `[`, and `]`, "
            "determine if the input string is **valid**.\n\n"
            "A string is valid if:\n"
            "1. Open brackets are closed by the same type of bracket.\n"
            "2. Open brackets are closed in the correct order.\n"
            "3. Every close bracket has a corresponding open bracket of the same type."
        ),
        "input_format": "- A single line containing the bracket string `s`.",
        "output_format": "Print `YES` if the string is valid, otherwise print `NO`.",
        "constraints": (
            "- `1 ≤ |s| ≤ 10^4`\n"
            "- `s` consists only of `()[]{}` characters."
        ),
        "samples": ["()", "()[]{}", "(]"],
        "hidden": hidden_valid_parentheses,
        "solve": solve_valid_parentheses,
    },
    {
        "slug": "maximum-subarray",
        "title": "Maximum Subarray",
        "difficulty": "easy",
        "points": 150,
        "description": (
            "Given an integer array `nums`, find the **contiguous subarray** (containing at least "
            "one number) which has the **largest sum** and return that sum.\n\n"
            "A subarray is a contiguous non-empty part of an array."
        ),
        "input_format": (
            "- First line: integer `n`.\n"
            "- Second line: `n` space-separated integers."
        ),
        "output_format": "Print a single integer — the maximum subarray sum.",
        "constraints": (
            "- `1 ≤ n ≤ 10^5`\n"
            "- `-10^6 ≤ nums[i] ≤ 10^6`\n"
            "- The answer may not fit in a 32-bit integer."
        ),
        "samples": ["9\n-2 1 -3 4 -1 2 1 -5 4", "1\n1", "5\n5 4 -1 7 8"],
        "hidden": hidden_maximum_subarray,
        "solve": solve_maximum_subarray,
    },
    {
        "slug": "climbing-stairs",
        "title": "Climbing Stairs",
        "difficulty": "easy",
        "points": 100,
        "description": (
            "You are climbing a staircase. It takes `n` steps to reach the top.\n\n"
            "Each time you can either climb **1** or **2** steps. "
            "In how many distinct ways can you climb to the top?"
        ),
        "input_format": "- A single integer `n`.",
        "output_format": "Print a single integer — the number of distinct ways to climb `n` stairs.",
        "constraints": "- `1 ≤ n ≤ 45`",
        "samples": ["1", "2", "5"],
        "hidden": hidden_climbing_stairs,
        "solve": solve_climbing_stairs,
    },
    {
        "slug": "coin-change",
        "title": "Coin Change",
        "difficulty": "medium",
        "points": 250,
        "description": (
            "You are given an integer array `coins` representing coins of different denominations "
            "and an integer `amount` representing a total amount of money.\n\n"
            "Return the **fewest number of coins** needed to make up that amount. "
            "If that amount cannot be made up by any combination of the coins, return `-1`.\n\n"
            "You may use an unlimited number of each coin denomination."
        ),
        "input_format": (
            "- First line: two integers `n` and `amount`.\n"
            "- Second line: `n` space-separated integers representing coin denominations."
        ),
        "output_format": (
            "Print a single integer — the minimum number of coins needed, or `-1` if impossible."
        ),
        "constraints": (
            "- `1 ≤ n ≤ 12`\n"
            "- `1 ≤ coins[i] ≤ 1000`\n"
            "- `0 ≤ amount ≤ 10^4`"
        ),
        "samples": ["3 11\n1 5 6", "2 3\n2 3", "1 3\n2"],
        "hidden": hidden_coin_change,
        "solve": solve_coin_change,
    },
    {
        "slug": "contains-duplicate",
        "title": "Contains Duplicate",
        "difficulty": "easy",
        "points": 80,
        "description": (
            "Given an integer array `nums`, determine whether any value appears **at least twice** "
            "in the array."
        ),
        "input_format": (
            "- First line: integer `n`.\n"
            "- Second line: `n` space-separated integers."
        ),
        "output_format": (
            "Print `YES` if any value appears at least twice, or `NO` if every element is distinct."
        ),
        "constraints": "- `1 ≤ n ≤ 10^5`\n- `-10^9 ≤ nums[i] ≤ 10^9`",
        "samples": ["4\n1 2 3 1", "4\n1 2 3 4"],
        "hidden": hidden_contains_duplicate,
        "solve": solve_contains_duplicate,
    },
    {
        "slug": "find-minimum-in-rotated-sorted-array",
        "title": "Find Minimum in Rotated Sorted Array",
        "difficulty": "medium",
        "points": 200,
        "description": (
            "Suppose an array of length `n` sorted in ascending order is **rotated** between `1` "
            "and `n` times.\n\n"
            "Given the sorted rotated array `nums` of **unique** elements, return the "
            "**minimum element** of this array.\n\n"
            "Your solution should run in **O(log n)** time."
        ),
        "input_format": (
            "- First line: integer `n`.\n"
            "- Second line: `n` space-separated integers."
        ),
        "output_format": "Print a single integer — the minimum element.",
        "constraints": (
            "- `1 ≤ n ≤ 5000`\n"
            "- `-5000 ≤ nums[i] ≤ 5000`\n"
            "- All integers are **unique**."
        ),
        "samples": ["5\n3 4 5 1 2", "7\n4 5 6 7 0 1 2"],
        "hidden": hidden_find_minimum,
        "solve": solve_find_minimum,
    },
    {
        "slug": "valid-anagram",
        "title": "Valid Anagram",
        "difficulty": "easy",
        "points": 80,
        "description": (
            "Given two strings `s` and `t`, determine whether `t` is an **anagram** of `s`.\n\n"
            "An anagram uses exactly the same letters, each the same number of times, in any order."
        ),
        "input_format": "- First line: the string `s`.\n- Second line: the string `t`.",
        "output_format": "Print `YES` if `t` is an anagram of `s`, otherwise print `NO`.",
        "constraints": (
            "- `1 ≤ |s|, |t| ≤ 5 × 10^4`\n"
            "- `s` and `t` consist of lowercase English letters."
        ),
        "samples": ["anagram\nnagaram", "rat\ncar"],
        "hidden": hidden_valid_anagram,
        "solve": solve_valid_anagram,
    },
]


def build_test_cases(problem: dict) -> list[dict]:
    rng = random.Random(problem["slug"])
    samples = problem["samples"]
    inputs = [*samples, *problem["hidden"](rng)]
    return [
        {
            "input": text,
            "expected_output": problem["solve"](text),
            "is_sample": index < len(samples),
        }
        for index, text in enumerate(inputs)
    ]


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")

    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import Session

    from app.core.config import settings
    from app.database.models.problems import BuiltinProblem
    from app.services.storage import storage_service

    engine = create_engine(settings.SQLALCHEMY_DATABASE_URL)
    with Session(engine) as session:
        for problem in PROBLEMS:
            cases = build_test_cases(problem)
            row = session.scalar(
                select(BuiltinProblem).where(BuiltinProblem.slug == problem["slug"])
            )
            status = "kept" if row else "added"
            if row is None:
                fields = {
                    k: v for k, v in problem.items() if k not in ("samples", "hidden", "solve")
                }
                row = BuiltinProblem(
                    **fields,
                    base_price=problem["points"],
                    time_limit_ms=2000,
                    memory_limit_mb=256,
                )
                session.add(row)
            row.test_cases_url = storage_service.upload_test_cases(problem["slug"], cases)
            session.commit()
            print(f"{problem['slug']}: problem {status}, {len(cases)} test cases")


if __name__ == "__main__":
    main()
