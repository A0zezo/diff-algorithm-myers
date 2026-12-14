"""LCS diff against Myers diff: same answer, very different cost."""
import random
import time

from myers import apply_edits, edit_distance, lcs_diff, myers_diff


def similar_pair(length, changes, seed=0):
    rng = random.Random(seed)
    base = [str(rng.randint(0, 50)) for _ in range(length)]
    edited = list(base)
    for _ in range(changes):
        position = rng.randrange(len(edited))
        if rng.random() < 0.5:
            edited[position] = str(rng.randint(0, 50))
        else:
            edited.insert(position, str(rng.randint(0, 50)))
    return base, edited


print(f"{'length':>7}{'changes':>9}{'edits':>7}{'lcs ms':>9}{'myers ms':>10}{'speedup':>9}")
for length, changes in ((100, 5), (500, 20), (2000, 50), (5000, 100)):
    a, b = similar_pair(length, changes)
    t0 = time.perf_counter()
    lcs_edits = lcs_diff(a, b)
    lcs_ms = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    myers_edits = myers_diff(a, b)
    myers_ms = (time.perf_counter() - t0) * 1000
    assert apply_edits(a, myers_edits) == b
    assert edit_distance(lcs_edits) == edit_distance(myers_edits)
    print(f"{length:>7}{changes:>9}{edit_distance(myers_edits):>7}"
          f"{lcs_ms:>9.1f}{myers_ms:>10.1f}{lcs_ms / myers_ms:>8.1f}x")

print()
print("when the sequences are unrelated, both degenerate to n + m edits")
for length in (200, 1000):
    a = [str(i) for i in range(length)]
    b = [f"x{i}" for i in range(length)]
    t0 = time.perf_counter()
    myers_edits = myers_diff(a, b)
    myers_ms = (time.perf_counter() - t0) * 1000
    print(f"  length {length}: {edit_distance(myers_edits)} edits in {myers_ms:.1f} ms")

print()
print("a line diff, as you would see in a terminal")
old = """def total(items):
    result = 0
    for item in items:
        result += item.price
    return result""".splitlines()
new = """def total(items, tax=0.0):
    result = 0
    for item in items:
        result += item.price
    result *= 1 + tax
    return round(result, 2)""".splitlines()
for kind, line in myers_diff(old, new):
    marker = {"equal": "  ", "delete": "- ", "insert": "+ "}[kind]
    print(f"  {marker}{line}")
print(f"  {edit_distance(myers_diff(old, new))} edits across {len(old)} and {len(new)} lines")
