"""15-puzzle speedrun: each board's first shortest solution in D, L, R, U order
(input and output as RULES.txt gives them)."""
import os


def tables():
    # N[b, p]: the blank's moves from cell b in D, L, R, U order, without the
    # move back to cell p (16: none), each as (new blank cell, delta, N[new, b]).
    # delta[tile] is the change of the Manhattan sum when that tile slides into
    # b: -1 toward its goal row or column, +1 away (entry 0 is never read).
    # Tile t's goal row is (t - 1) >> 2 and its goal column (t - 1) & 3.
    N = {}
    for b in range(16):
        r = b >> 2
        c = b & 3
        m = []
        if r < 3:  # D: the tile below moves up into row r
            m.append((b + 4, [-1] * (4 * r + 5) + [1] * (11 - 4 * r)))
        if c:  # L: the tile on the left moves right into column c
            m.append((b - 1, ([-1] + [1] * c + [-1] * (3 - c)) * 4))
        if c < 3:  # R: the tile on the right moves left into column c
            m.append((b + 1, ([1] + [-1] * (c + 1) + [1] * (2 - c)) * 4))
        if r:  # U: the tile above moves down into row r
            m.append((b - 4, [1] * (4 * r + 1) + [-1] * (15 - 4 * r)))
        for p, _ in m + [(16, 0)]:
            k = N.setdefault((b, p), [])
            for nb, d in m:
                if nb != p:
                    k.append((nb, d, N.setdefault((nb, b), [])))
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

    def two(b, kids, h):
        # h + 2 moves left: every move stays within the bound, one that lowers
        # h keeps this slack, one that raises it leaves none
        for nb, d, nk in kids:
            t = s[nb]
            s[b] = t
            if d[t] < 0:
                if two(nb, nk, h - 1):
                    path.append(nb - b)
                    return True
            elif tight(nb, nk, h + 1):
                path.append(nb - b)
                return True
            s[nb] = t
        return False

    def dfs(b, kids, r, h):
        # r moves left, h <= r - 4: every move stays within the bound, and
        # the child keeps slack 4 or more unless its estimate is r - 3
        q = r - 1
        p = r - 3
        for nb, d, nk in kids:
            t = s[nb]
            nh = h + d[t]
            s[b] = t
            if nh < p:
                if dfs(nb, nk, q, nh):
                    path.append(nb - b)
                    return True
            elif two(nb, nk, nh):
                path.append(nb - b)
                return True
            s[nb] = t
        return False

    # slack (moves left - h) is even: 0 at the first bound, 2 at the next
    b = s.index(0)
    kids = N[b, 16]
    if not tight(b, kids, h) and not two(b, kids, h):
        bound = h + 4
        while not dfs(b, kids, bound, h):
            bound += 2
    # nb - b is 4, -1, 1 or -4: index " RU DL" for D, L, R, U
    return "".join(map(" RU DL".__getitem__, reversed(path)))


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
