"""15-puzzle speedrun: canonical shortest solutions (first in D, L, R, U order).

Reads the one test file in MAKEFUN_INPUT_DIR (else /input): one board a line,
16 numbers. Writes <id>.out in MAKEFUN_OUTPUT_DIR (else /output): one line of
moves per board, the way the blank moves.
"""
import os
import sys


def solve(board):
    s = list(board)
    md = [[0] * 16 for _ in range(16)]  # md[tile][cell]
    for t in range(1, 16):
        g = t - 1
        for c in range(16):
            md[t][c] = abs(c // 4 - g // 4) + abs(c % 4 - g % 4)
    h0 = sum(md[t][c] for c, t in enumerate(s) if t)
    if h0 == 0:
        return ""
    # moves of the blank, D, L, R, U, per cell: (letter, delta)
    nbr = []
    for b in range(16):
        r, c = divmod(b, 4)
        lst = []
        if r < 3:
            lst.append(("D", 4))
        if c > 0:
            lst.append(("L", -1))
        if c < 3:
            lst.append(("R", 1))
        if r > 0:
            lst.append(("U", -4))
        nbr.append(lst)
    path = []
    sys.setrecursionlimit(1000)

    def dfs(blank, g, h, prev_delta, bound):
        best = 1 << 30
        for letter, d in nbr[blank]:
            if d == -prev_delta:
                continue
            nb = blank + d
            t = s[nb]
            nh = h - md[t][nb] + md[t][blank]
            f = g + 1 + nh
            if f > bound:
                if f < best:
                    best = f
                continue
            s[blank] = t
            s[nb] = 0
            path.append(letter)
            if nh == 0:
                return -1
            r = dfs(nb, g + 1, nh, d, bound)
            if r < 0:
                return r
            path.pop()
            s[nb] = t
            s[blank] = 0
            if r < best:
                best = r
        return best

    bound = h0
    blank = s.index(0)
    while True:
        r = dfs(blank, 0, h0, 0, bound)
        if r < 0:
            return "".join(path)
        bound = r


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(in_dir) if not f.startswith(".")][0]
    with open(os.path.join(in_dir, name)) as fh:
        text = fh.read()
    answers = []
    for line in text.splitlines():
        nums = line.split()
        if len(nums) == 16:
            answers.append(solve([int(x) for x in nums]))
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
