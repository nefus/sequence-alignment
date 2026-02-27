#!/usr/bin/env python3
"""
Needleman-Wunsch global sequence alignment algorithm.

This module implements the Needleman-Wunsch algorithm, which finds the optimal
global alignment between two sequences using dynamic programming. It is commonly
used in bioinformatics to align nucleotide or protein sequences.

Reference: Needleman, S.B. & Wunsch, C.D. (1970). A general method applicable
to the search for similarities in the amino acid sequence of two proteins.
Journal of Molecular Biology, 48(3), 443-453.
"""

import sys


class NeedlemanWunsch:
    """Global sequence alignment using the Needleman-Wunsch algorithm.

    Aligns two sequences by filling a scoring matrix via dynamic programming,
    then traces back through a direction matrix to produce the optimal alignment.

    Scoring scheme:
        - Match:    +3
        - Mismatch:  0
        - Gap:      -1

    Attributes:
        gap_penalty (int): Penalty applied when a gap is introduced in either sequence.
        match (int): Score awarded for matching characters.
        mismatch (int): Score awarded for mismatched characters.
        x (list[str]): Characters of the first sequence (without the sentinel).
        y (list[str]): Characters of the second sequence (without the sentinel).
        m (list[list[int]]): The DP scoring matrix, populated by construct_matrix().
        d (dict[tuple[int,int], str]): Direction matrix mapping (i, j) to one of
            UP ('u'), LEFT ('l'), or DIAGONAL ('d'), populated by construct_matrix().
    """

    UP = "u"
    LEFT = "l"
    DIAGONAL = "d"
    INSERT = "_"

    def __init__(self, x, y):
        """Initialise the aligner with two sequences.

        A '$' sentinel character is prepended to each sequence so that index 0
        in self.x / self.y acts as a boundary marker, and actual characters start
        at index 1 — matching the 1-based DP matrix convention.

        Args:
            x (str): The first sequence to align.
            y (str): The second sequence to align.
        """
        self.gap_penalty = -1
        self.match = 3
        self.mismatch = 0
        # Prepend '$' sentinel, then convert to a list of characters.
        self.x = self._make_array("$" + x)
        self.y = self._make_array("$" + y)
        self.m = [[0]]
        self.d = {}

    def _equal(self, a, b):
        """Return the substitution score for aligning character a with character b.

        Args:
            a (str): A single character from sequence x.
            b (str): A single character from sequence y.

        Returns:
            int: self.match if a == b, otherwise self.mismatch.
        """
        return self.match if a == b else self.mismatch

    def _make_array(self, s):
        """Convert a string to a list of its characters, dropping the leading sentinel.

        The '$' sentinel prepended in __init__ is consumed here via s[1:], so
        self.x[0] == '$' and real sequence characters begin at index 1.

        Args:
            s (str): A string with a leading sentinel character.

        Returns:
            list[str]: The characters of s starting from index 1.
        """
        return list(s[1:]) if isinstance(s, str) else s

    def construct_matrix(self):
        """Fill the DP scoring matrix and direction matrix.

        Initialisation:
            - m[0][0] = 0, d[0][0] = DIAGONAL (origin).
            - First column: cumulative gap penalties going upward.
            - First row:    cumulative gap penalties going leftward.

        Recurrence (for i >= 1, j >= 1):
            q_diag = m[i-1][j-1] + score(x[i], y[j])   # match / mismatch
            q_left = m[i][j-1]   + gap_penalty           # gap in x
            q_up   = m[i-1][j]   + gap_penalty           # gap in y

            m[i][j] = max(q_diag, q_up, q_left)

        Tie-breaking priority: DIAGONAL > UP > LEFT.

        Returns:
            list[list[int]]: The completed scoring matrix self.m.
        """
        count_x = len(self.x)
        count_y = len(self.y)

        # Initialise matrices
        self.m = [[0] * count_y for _ in range(count_x)]
        self.d = {}

        # Origin cell
        self.d[(0, 0)] = self.DIAGONAL

        # First column: gaps in y (moving up means a gap in y)
        for i in range(1, count_x):
            self.d[(i, 0)] = self.UP
            self.m[i][0] = self.m[i - 1][0] + self.gap_penalty

        # First row: gaps in x (moving left means a gap in x)
        for j in range(1, count_y):
            self.d[(0, j)] = self.LEFT
            self.m[0][j] = self.m[0][j - 1] + self.gap_penalty

        # Fill the rest of the matrix
        for i in range(1, count_x):
            for j in range(1, count_y):
                q_diag = self.m[i - 1][j - 1] + self._equal(self.x[i], self.y[j])
                q_left = self.m[i][j - 1] + self.gap_penalty
                q_up = self.m[i - 1][j] + self.gap_penalty

                # Tie-breaking priority: DIAGONAL > UP > LEFT
                if q_diag >= q_up:
                    if q_diag >= q_left:
                        self.m[i][j] = q_diag
                        self.d[(i, j)] = self.DIAGONAL
                    else:
                        self.m[i][j] = q_left
                        self.d[(i, j)] = self.LEFT
                elif q_up >= q_left:
                    self.m[i][j] = q_up
                    self.d[(i, j)] = self.UP
                else:
                    self.m[i][j] = q_left
                    self.d[(i, j)] = self.LEFT

        return self.m

    def make_alignment(self):
        """Traceback through the direction matrix to produce the aligned sequences.

        Starting from the bottom-right cell of the matrix, follows direction
        pointers back to the origin:
            - DIAGONAL: both sequences contribute their current character; advance i and j.
            - UP:        a gap ('_') is inserted into y; advance i only.
            - LEFT:      a gap ('_') is inserted into x; advance j only.

        construct_matrix() must be called before this method.

        Returns:
            dict[str, str]: A dict with keys 'x' and 'y', each containing the
            aligned sequence string (gaps represented as '_').
        """
        x_align = []
        y_align = []

        i = len(self.x) - 1
        j = len(self.y) - 1

        while i >= 0 and j >= 0:
            direction = self.d.get((i, j))

            if direction == self.UP:
                # Gap inserted into y
                y_align.insert(0, self.INSERT)
                i -= 1
            elif direction == self.LEFT:
                # Gap inserted into x
                x_align.insert(0, self.INSERT)
                j -= 1
            elif direction == self.DIAGONAL:
                # Aligned characters (match or mismatch)
                x_align.insert(0, self.x[i])
                y_align.insert(0, self.y[j])
                i -= 1
                j -= 1

        return {"x": "".join(x_align), "y": "".join(y_align)}

    def __str__(self):
        """Return a human-readable representation of the scoring and direction matrices.

        Each row of the scoring matrix is printed with fixed-width integers (5
        characters each), immediately followed by the corresponding row of
        direction characters ('d', 'u', 'l').

        Returns:
            str: Interleaved score rows and direction rows.
        """
        res = []
        for i in range(len(self.m)):
            row = self.m[i]
            row_str = "".join(f"{val:5d}" for val in row)
            res.append(row_str)
            dir_row = "".join(self.d.get((i, j), "") for j in range(len(row)))
            res.append(dir_row)
        return "\n".join(res)


if __name__ == "__main__":
    x = sys.argv[1] if len(sys.argv) > 1 else "MAEHTE"
    y = sys.argv[2] if len(sys.argv) > 2 else "AEHREN"

    m = NeedlemanWunsch(x, y)
    m.construct_matrix()
    alignment = m.make_alignment()
    print(f"x: {alignment['x']}")
    print(f"y: {alignment['y']}")
    print()
    print(m)
