"""15-puzzle speedrun: canonical shortest solutions (first in D, L, R, U order).

Reads the one test file in MAKEFUN_INPUT_DIR (else /input): one board a line,
16 numbers. Writes <id>.out in MAKEFUN_OUTPUT_DIR (else /output): one line of
moves per board, the way the blank moves.
"""
import os


def tables():
    """dist[cell][tile]: Manhattan distance of a tile from its goal cell.
    M[b][pb]: the blank's moves from cell b, in D, L, R, U order, without the
    move back to pb (16: no previous move), as (new blank, letter, delta),
    delta[tile] being the change of the Manhattan sum when that tile slides
    into b."""
    ad = [abs(i - j) for i in range(4) for j in range(4)]
    dist = [[ad[((c >> 2) << 2) | ((t - 1) >> 2)] + ad[((c & 3) << 2) | ((t - 1) & 3)] if t else 0
             for t in range(16)] for c in range(16)]
    base = []
    for b in range(16):
        r, c = b >> 2, b & 3
        db = dist[b]
        lst = []
        for ok, nb, ch in ((r < 3, b + 4, "D"), (c > 0, b - 1, "L"), (c < 3, b + 1, "R"), (r > 0, b - 4, "U")):
            if ok:
                dn = dist[nb]
                lst.append((nb, ch, [db[t] - dn[t] for t in range(16)]))
        base.append(lst)
    M = [[tuple(m for m in base[b] if m[0] != pb) for pb in range(17)] for b in range(16)]
    return dist, M


def solve(s, h, M):
    """IDA* on the Manhattan distance h of board s (a list, changed in place).
    Children are tried in D, L, R, U order and the first solution found at the
    shortest bound is returned, which is the canonical answer. Every f along a
    path keeps the parity of h, so the bound steps by 2."""
    path = []

    def dfs(b, pb, r, h):
        # r: moves left within the bound; a child is kept when its estimate < r
        for nb, ch, d in M[b][pb]:
            t = s[nb]
            nh = h + d[t]
            if nh < r:
                if nh == 0:
                    path.append(ch)
                    return True
                s[b] = t
                s[nb] = 0
                if dfs(nb, b, r - 1, nh):
                    path.append(ch)
                    return True
                s[nb] = t
                s[b] = 0
        return False

    b0 = s.index(0)
    bound = h
    while not dfs(b0, 16, bound, h):
        bound += 2
    path.reverse()
    return "".join(path)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(in_dir) if f[0] != "."][0]
    with open(os.path.join(in_dir, name)) as fh:
        nums = list(map(int, fh.read().split()))
    dist, M = tables()
    answers = []
    memo = {}
    for i in range(0, len(nums) - 15, 16):
        key = tuple(nums[i:i + 16])
        a = memo.get(key)
        if a is None:
            s = list(key)
            h = 0
            for c in range(16):
                h += dist[c][s[c]]
            a = memo[key] = solve(s, h, M) if h else ""
        answers.append(a)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
