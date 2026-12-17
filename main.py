"""15-puzzle speedrun: each board's first shortest solution in D, L, R, U order
(input and output as RULES.txt gives them)."""
import os


def tables():
    # N[b][p]: the blank's moves from cell b in D, L, R, U order, without the
    # move back to cell p (16: none), each as (new blank cell, delta, N[new][b]).
    # delta[tile] is the change of the Manhattan sum when that tile slides into
    # b; it depends only on the line crossed and the tile's goal row or column.
    T = range(16)
    up = [[1 if (t - 1) >> 2 > k else -1 for t in T] for k in (0, 1, 2)]
    left = [[1 if (t - 1) & 3 > k else -1 for t in T] for k in (0, 1, 2)]
    N = [[[] for p in range(17)] for b in T]
    for b in T:
        r = b >> 2
        c = b & 3
        m = []
        if r < 3:
            m.append((b + 4, up[r]))
        if c:
            m.append((b - 1, [-x for x in left[c - 1]]))
        if c < 3:
            m.append((b + 1, left[c]))
        if r:
            m.append((b - 4, [-x for x in up[r - 1]]))
        for p in [x[0] for x in m] + [16]:
            N[b][p] += [(nb, d, N[nb][b]) for nb, d in m if nb != p]
    return N


def solve(s, h, N):
    # IDA* on the Manhattan sum h of board s (a list, changed in place),
    # children in D, L, R, U order: the first solution at the shortest bound
    # is the canonical answer. f keeps h's parity, so the bound steps by 2.
    # The blank's own cell is never read, so it is left stale: a move costs
    # one store, and one more to put the tile back.
    path = []

    def tight(b, kids, h):
        # h equals the moves left, so only a move that lowers it can stay
        # within the bound; the goal is reached only on such a path
        for nb, d, nk in kids:
            t = s[nb]
            if d[t] < 0:
                if h == 1:
                    path.append(nb - b)
                    return True
                s[b] = t
                if tight(nb, nk, h - 1):
                    path.append(nb - b)
                    return True
                s[nb] = t
        return False

    def dfs(b, kids, r, h):
        # r: moves left, h <= r - 2. A child is kept when its estimate is at
        # most q = r - 1 (it has q's parity): below q it has slack, at q none.
        q = r - 1
        for nb, d, nk in kids:
            t = s[nb]
            nh = h + d[t]
            if nh < q:
                s[b] = t
                if dfs(nb, nk, q, nh):
                    path.append(nb - b)
                    return True
                s[nb] = t
            elif nh == q:
                if not nh:
                    path.append(nb - b)
                    return True
                s[b] = t
                if tight(nb, nk, nh):
                    path.append(nb - b)
                    return True
                s[nb] = t
        return False

    b = s.index(0)
    kids = N[b][16]
    if not tight(b, kids, h):
        bound = h + 2
        while not dfs(b, kids, bound, h):
            bound += 2
    # nb - b is 4, -1, 1 or -4: index " RU DL" for D, L, R, U
    return "".join([" RU DL"[x] for x in reversed(path)])


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(in_dir) if f[0] != "."][0]
    nums = list(map(int, open(in_dir + "/" + name).read().split()))
    N = None
    answers = []
    memo = {}
    for i in range(0, len(nums) - 15, 16):
        key = tuple(nums[i:i + 16])
        a = memo.get(key)
        if a is None:
            s = list(key)
            h = 0
            for c in range(16):
                t = s[c] - 1
                if t >= 0:
                    h += abs((t >> 2) - (c >> 2)) + abs((t & 3) - (c & 3))
            if h:
                if N is None:
                    N = tables()
                a = solve(s, h, N)
            else:
                a = ""
            memo[key] = a
        answers.append(a)
    open(out_dir + "/" + name.removesuffix(".in") + ".out", "w").write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
