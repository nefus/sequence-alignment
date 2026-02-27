#!/usr/bin/env python3
"""
Hirschberg global sequence alignment algorithm.

This module implements Hirschberg's algorithm, which computes an optimal global
alignment in linear space by dividing the problem into two subproblems using
forward and backward dynamic programming passes.
"""

import sys


def weight(a, b):
    """Return the unit substitution cost for aligning characters a and b."""
    # Unit cost: 0 for match, 1 for mismatch (including gaps).
    return 0 if a == b else 1


def dist(x, y):
    """Compute the last DP row for aligning x against y.

    Args:
        x (str): First sequence.
        y (str): Second sequence.

    Returns:
        list[int]: The last DP row (length len(y) + 1).
    """
    # Compute the last DP row for x vs y using linear space.
    len_x = len(x)
    len_y = len(y)
    prev = list(range(len_y + 1))

    for i in range(1, len_x + 1):
        curr = [i]
        for j in range(1, len_y + 1):
            # Three options: match/mismatch, delete from x, insert into x.
            match = prev[j - 1] + weight(x[i - 1], y[j - 1])
            delete = prev[j] + 1
            insert = curr[j - 1] + 1
            curr.append(min(match, delete, insert))
        prev = curr

    return prev


def rec_align(x, y):
    """Recursively compute the optimal global alignment using Hirschberg.

    Args:
        x (str): First sequence.
        y (str): Second sequence.

    Returns:
        tuple[str, str]: A pair of aligned strings (x_aligned, y_aligned).
    """
    # Hirschberg recursion: split x, compute optimal split in y, and recurse.
    len_x = len(x)
    len_y = len(y)

    if len_y == 0:
        # y is empty: align all of x with gaps.
        return x, "-" * len_x
    elif len_x == 1:
        # Base case: align one character in x against y.
        min_weight = float("inf")
        k = 0
        for i in range(len_y):
            w = weight(x[0], y[i])
            if w < min_weight:
                min_weight = w
                k = i

        # Decide between matching x[0] to y[k] or aligning with gaps.
        if weight(x[0], "-") + weight("-", y[k]) < weight(x[0], y[k]):
            return x[0] + "-" * len_y, "-" + y
        else:
            return "-" * k + x[0] + "-" * (len_y - k), y
    else:
        # Split x in half and find optimal split in y via forward/backward DP.
        i = len_x // 2
        l1 = dist(x[:i], y)
        l2 = dist(x[i:][::-1], y[::-1])

        min_weight = float("inf")
        split_k = 0
        for j in range(len_y + 1):
            w = l1[j] + l2[len_y - j]
            if w < min_weight:
                min_weight = w
                split_k = j

        # Recurse on the left and right halves, then concatenate alignments.
        left = rec_align(x[:i], y[:split_k])
        right = rec_align(x[i:], y[split_k:])
        return left[0] + right[0], left[1] + right[1]


if __name__ == "__main__":
    # Usage: python3 hirschberg.py SEQ1 SEQ2
    x = sys.argv[1] if len(sys.argv) > 1 else "MAEHTE"
    y = sys.argv[2] if len(sys.argv) > 2 else "AEHREN"

    align_x, align_y = rec_align(x, y)
    print(f"x: {align_x}")
    print(f"y: {align_y}")
