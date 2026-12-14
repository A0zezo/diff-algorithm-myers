"""Two diff algorithms: an LCS table, and Myers' O(ND) search.

Both return the same thing, a list of ("equal" | "delete" | "insert", token) edits that turns
the first sequence into the second. The LCS version is easy to read and quadratic in memory;
the Myers version walks diagonals and is fast when the sequences are similar.
"""
from __future__ import annotations


def lcs_diff(a, b):
    """Diff through a full LCS table. O(n*m) time and memory."""
    a, b = list(a), list(b)
    n, m = len(a), len(b)
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        row, next_row = table[i], table[i + 1]
        for j in range(m - 1, -1, -1):
            row[j] = next_row[j + 1] + 1 if a[i] == b[j] else max(next_row[j], row[j + 1])
    edits = []
    i = j = 0
    while i < n and j < m:
        if a[i] == b[j]:
            edits.append(("equal", a[i]))
            i += 1
            j += 1
        elif table[i + 1][j] >= table[i][j + 1]:
            edits.append(("delete", a[i]))
            i += 1
        else:
            edits.append(("insert", b[j]))
            j += 1
    edits.extend(("delete", a[i]) for i in range(i, n))
    edits.extend(("insert", b[j]) for j in range(j, m))
    return edits


def myers_diff(a, b):
    """Myers' greedy diff. O((n+m)*D) time, where D is the number of edits."""
    a, b = list(a), list(b)
    n, m = len(a), len(b)
    if n == 0:
        return [("insert", token) for token in b]
    if m == 0:
        return [("delete", token) for token in a]
    max_d = n + m
    frontier = {1: 0}
    trace = []
    final_d = None
    for d in range(max_d + 1):
        trace.append(dict(frontier))
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and frontier.get(k - 1, -1) < frontier.get(k + 1, -1)):
                x = frontier.get(k + 1, 0)
            else:
                x = frontier.get(k - 1, 0) + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            frontier[k] = x
            if x >= n and y >= m:
                final_d = d
                break
        if final_d is not None:
            break

    edits = []
    x, y = n, m
    for d in range(final_d, 0, -1):
        previous = trace[d]
        k = x - y
        if k == -d or (k != d and previous.get(k - 1, -1) < previous.get(k + 1, -1)):
            previous_k = k + 1
        else:
            previous_k = k - 1
        previous_x = previous.get(previous_k, 0)
        previous_y = previous_x - previous_k
        while x > previous_x and y > previous_y:
            edits.append(("equal", a[x - 1]))
            x -= 1
            y -= 1
        if x == previous_x:
            edits.append(("insert", b[y - 1]))
            y -= 1
        else:
            edits.append(("delete", a[x - 1]))
            x -= 1
    while x > 0 and y > 0:
        edits.append(("equal", a[x - 1]))
        x -= 1
        y -= 1
    while x > 0:
        edits.append(("delete", a[x - 1]))
        x -= 1
    while y > 0:
        edits.append(("insert", b[y - 1]))
        y -= 1
    return edits[::-1]


def edit_distance(edits) -> int:
    """Number of non-equal edits in a script."""
    return sum(1 for kind, _ in edits if kind != "equal")


def apply_edits(a, edits):
    """Rebuild the second sequence from the first and a script, checking it is consistent."""
    a = list(a)
    out = []
    position = 0
    for kind, token in edits:
        if kind == "equal":
            if a[position] != token:
                raise ValueError(f"equal edit does not match the source at {position}")
            out.append(token)
            position += 1
        elif kind == "delete":
            if a[position] != token:
                raise ValueError(f"delete edit does not match the source at {position}")
            position += 1
        elif kind == "insert":
            out.append(token)
        else:
            raise ValueError(f"unknown edit kind {kind!r}")
    if position != len(a):
        raise ValueError("script does not consume the whole source")
    return out
