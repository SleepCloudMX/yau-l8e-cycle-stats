"""Yau 后八棱小循环分布：n = 8 的全量枚举与公式校验。

运行 `python analyze.py` 会重新生成 `data.json`，并核对 `index.html` 的内嵌数据。
"""

from __future__ import annotations

import json
import math
from collections import Counter
from itertools import permutations
from pathlib import Path

N = 8
TOTAL = math.factorial(N)
ROOT = Path(__file__).resolve().parent
USER_EXAMPLE = (3, 2, 1, 5, 8, 4, 7, 6)


def cycle_lengths(perm: tuple[int, ...]) -> tuple[int, ...]:
    seen = [False] * N
    lengths: list[int] = []
    for start in range(N):
        if seen[start]:
            continue
        length = 0
        node = start
        while not seen[node]:
            seen[node] = True
            node = perm[node] - 1
            length += 1
        if length > 1:
            lengths.append(length)
    return tuple(sorted(lengths))


def formula_count(lengths: tuple[int, ...]) -> int:
    """循环型计数：n! / (m1! * prod(k^(m_k) * m_k!))。"""
    multiplicities = Counter(lengths)
    moved = sum(lengths)
    denominator = math.factorial(N - moved)
    for length, times in multiplicities.items():
        denominator *= length**times * math.factorial(times)
    return TOTAL // denominator


def main() -> None:
    combo_counts: Counter[tuple[int, ...]] = Counter()
    cycle_counts: Counter[int] = Counter()
    moved_counts: Counter[int] = Counter()

    for perm in permutations(range(1, N + 1)):
        lengths = cycle_lengths(perm)
        combo_counts[lengths] += 1
        cycle_counts[len(lengths)] += 1
        moved_counts[sum(lengths)] += 1

    assert sum(combo_counts.values()) == TOTAL
    assert sum(cycle_counts.values()) == TOTAL
    assert sum(moved_counts.values()) == TOTAL
    for lengths, count in combo_counts.items():
        assert count == formula_count(lengths), lengths
    assert combo_counts[()] == 1
    assert len(combo_counts) - 1 == 21
    assert cycle_lengths(USER_EXAMPLE) == (2, 4)
    assert combo_counts[(2, 4)] == 2520

    combos = [
        {"lengths": list(lengths), "count": count}
        for lengths, count in sorted(combo_counts.items())
        if lengths
    ]
    cycle_distribution = [
        {"k": k, "count": cycle_counts[k]} for k in range(max(cycle_counts) + 1)
    ]
    moved_distribution = [
        {"m": m, "count": count} for m, count in sorted(moved_counts.items())
    ]

    data = {
        "n": N,
        "total": TOTAL,
        "combos": combos,
        "cycleCounts": cycle_distribution,
        "movedCounts": moved_distribution,
        "userExample": {
            "lengths": list(cycle_lengths(USER_EXAMPLE)),
            "oneLine": list(USER_EXAMPLE),
        },
    }

    (ROOT / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )
    index_path = ROOT / "index.html"
    if not index_path.exists():
        raise SystemExit("缺少 index.html")
    if payload not in index_path.read_text(encoding="utf-8"):
        raise SystemExit("index.html 内嵌 DATA 与重算结果不一致，请同步更新")

    top = sorted(combos, key=lambda item: item["count"], reverse=True)[:5]
    print(f"n = {N}，样本空间 {TOTAL:,} 种排列")
    print(f"非空长度组合 {len(combos)} 种，恒等排列 1 种")
    print("最可能的长度组合：")
    for item in top:
        lengths = " · ".join(map(str, item["lengths"]))
        print(
            f"  {lengths:<12} {item['count']:>6,}  "
            f"{item['count'] / TOTAL:>8.4%}"
        )
    print("小循环数量分布：")
    for item in cycle_distribution:
        print(
            f"  k={item['k']}: {item['count']:>6,}  {item['count'] / TOTAL:>8.4%}"
        )
    print("涉及棱块数分布：")
    for item in moved_distribution:
        print(
            f"  m={item['m']}: {item['count']:>6,}  {item['count'] / TOTAL:>8.4%}"
        )
    print("已生成 data.json；index.html 内嵌数据校验通过")


if __name__ == "__main__":
    main()
