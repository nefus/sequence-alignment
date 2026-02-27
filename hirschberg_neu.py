from dataclasses import dataclass
from typing import Iterable, List, Tuple
import argparse
import sys


def lcs_hirschberg_alignment(a: str, b: str) -> Tuple[str, str, str]:
    def lcs_length_row(x: str, y: str) -> List[int]:
        prev = [0] * (len(y) + 1)
        for cx in x:
            curr = [0]
            for j, cy in enumerate(y, 1):
                if cx == cy:
                    curr.append(prev[j - 1] + 1)
                else:
                    curr.append(max(curr[-1], prev[j]))
            prev = curr
        return prev

    def align_from_lcs(x: str, y: str, lcs: str) -> Tuple[str, str]:
        i = j = k = 0
        ax: List[str] = []
        ay: List[str] = []

        while k < len(lcs):
            target = lcs[k]

            while i < len(x) and x[i] != target:
                ax.append(x[i])
                ay.append("-")
                i += 1

            while j < len(y) and y[j] != target:
                ax.append("-")
                ay.append(y[j])
                j += 1

            ax.append(target)
            ay.append(target)
            i += 1
            j += 1
            k += 1

        while i < len(x):
            ax.append(x[i])
            ay.append("-")
            i += 1

        while j < len(y):
            ax.append("-")
            ay.append(y[j])
            j += 1

        return "".join(ax), "".join(ay)

    def hirschberg(x: str, y: str) -> str:
        if not x or not y:
            return ""
        if len(x) == 1:
            return x if x in y else ""
        if len(y) == 1:
            return y if y in x else ""

        i = len(x) // 2
        x_left, x_right = x[:i], x[i:]

        l1 = lcs_length_row(x_left, y)
        l2 = lcs_length_row(x_right[::-1], y[::-1])

        max_k = 0
        max_val = -1
        for k in range(len(y) + 1):
            val = l1[k] + l2[len(y) - k]
            if val > max_val:
                max_val = val
                max_k = k

        y_left, y_right = y[:max_k], y[max_k:]

        return hirschberg(x_left, y_left) + hirschberg(x_right, y_right)

    lcs = hirschberg(a, b)
    aligned_a, aligned_b = align_from_lcs(a, b, lcs)
    return lcs, aligned_a, aligned_b


def transformation_steps(aligned_a: str, aligned_b: str) -> List[str]:
    steps: List[str] = []
    pos = 0
    for ca, cb in zip(aligned_a, aligned_b):
        if ca == cb:
            steps.append("=")
            pos += 1
            continue

        if ca == "-" and cb != "-":
            steps.append("+")
            pos += 1
            continue

        if cb == "-" and ca != "-":
            steps.append("-")
            continue

        steps.append("SUBSTITUTE 0->1")
        pos += 1

    return steps


def transformation_score(aligned_a: str, aligned_b: str) -> int:
    weights = {
        "KEEP": 0,
        "INSERT": 1,
        "DELETE": 1,
        "SUBSTITUTE": 2,
    }
    score = 0
    for ca, cb in zip(aligned_a, aligned_b):
        if ca == cb:
            score += weights["KEEP"]
        elif ca == "-" and cb != "-":
            score += weights["INSERT"]
        elif cb == "-" and ca != "-":
            score += weights["DELETE"]
        else:
            score += weights["SUBSTITUTE"]
    return score


def compare_and_print(
    s1: str,
    s2: str,
    show_steps: bool,
    show_strings: bool,
    show_alignment: bool,
) -> None:
    lcs, al_a, al_b = lcs_hirschberg_alignment(s1, s2)
    if show_strings:
        print(f"a = {s1}")
        print(f"b = {s2}")
    print(f"LCS = {lcs} (len={len(lcs)})")
    if show_alignment:
        print(al_a)
        print(al_b)
    if show_steps:
        steps = transformation_steps(al_a, al_b)
        print("Steps:")
        print("".join(steps))
    score = transformation_score(al_a, al_b)
    avg_len = (len(s1) + len(s2)) / 2
    indicator = score / avg_len if avg_len else 0.0
    print(f"Score = {score} | Indicator = {indicator:.4f}")
    print("-" * 40)


def compare_indicator(s1: str, s2: str) -> tuple[int, float]:
    _, al_a, al_b = lcs_hirschberg_alignment(s1, s2)
    score = transformation_score(al_a, al_b)
    avg_len = (len(s1) + len(s2)) / 2
    indicator = score / avg_len if avg_len else 0.0
    return score, indicator


@dataclass
class Cluster:
    rep: str
    count: int


def interactive_mode(
    show_steps: bool, show_strings: bool, show_alignment: bool
) -> None:
    print("Enter strings line by line. Empty line to quit.")
    prev: str | None = None
    while True:
        try:
            s = input("> ").strip()
        except EOFError:
            print()
            break
        if s == "":
            break
        if prev is None:
            prev = s
            print("Stored as previous string.")
            continue
        compare_and_print(prev, s, show_steps, show_strings, show_alignment)
        prev = s


def process_lines(
    lines: Iterable[str],
    show_steps: bool,
    show_strings: bool,
    show_alignment: bool,
) -> None:
    prev: str | None = None
    for line in lines:
        s = line.rstrip("\n")
        if prev is None:
            prev = s
            continue
        compare_and_print(prev, s, show_steps, show_strings, show_alignment)
        prev = s


def cluster_report(clusters: list[Cluster], total: int) -> None:
    print(f"Clusters = {len(clusters)} | Items = {total}")
    for idx, cluster in enumerate(clusters, start=1):
        rep = cluster.rep
        count = cluster.count
        print(f"[{idx}] count={count} rep={rep}")
    print("-" * 40)


def cluster_lines(
    lines: Iterable[str],
    threshold: float,
    interval: int,
) -> None:
    clusters: list[Cluster] = []
    total = 0
    for line in lines:
        s = line.rstrip("\n")
        if s == "":
            continue
        total += 1
        best_idx = -1
        best_indicator = None
        for idx, cluster in enumerate(clusters):
            _, indicator = compare_indicator(s, cluster.rep)
            if best_indicator is None or indicator < best_indicator:
                best_indicator = indicator
                best_idx = idx
        if best_indicator is not None and best_indicator <= threshold:
            clusters[best_idx].count += 1
        else:
            clusters.append(Cluster(rep=s, count=1))

        if interval > 0 and total % interval == 0:
            print(f"Interval reached: {interval}")
            cluster_report(clusters, total)

    cluster_report(clusters, total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=("Compare each new line to the previous line using Hirschberg LCS.")
    )
    parser.add_argument(
        "--show-steps",
        action="store_true",
        help="Print transformation steps.",
    )
    parser.add_argument(
        "--show-strings",
        action="store_true",
        help="Print the input strings a and b.",
    )
    parser.add_argument(
        "--show-alignment",
        action="store_true",
        help="Print the alignment lines.",
    )
    parser.add_argument(
        "--cluster",
        action="store_true",
        help="Cluster input lines by indicator threshold.",
    )
    parser.add_argument(
        "--cluster-threshold",
        type=float,
        default=0.25,
        help="Indicator threshold for clustering (default: 0.25).",
    )
    parser.add_argument(
        "--cluster-interval",
        type=int,
        default=50,
        help="Report clusters every N items (default: 50).",
    )
    args = parser.parse_args()
    if sys.stdin.isatty():
        if args.cluster:
            print("Cluster mode expects streamed lines. Use a pipe or redirect input.")
        else:
            interactive_mode(args.show_steps, args.show_strings, args.show_alignment)
    else:
        if args.cluster:
            cluster_lines(
                sys.stdin,
                args.cluster_threshold,
                args.cluster_interval,
            )
        else:
            process_lines(
                sys.stdin,
                args.show_steps,
                args.show_strings,
                args.show_alignment,
            )
