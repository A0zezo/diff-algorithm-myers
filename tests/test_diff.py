import difflib

import pytest

from myers import apply_edits, edit_distance, lcs_diff, myers_diff

CASES = [
    ("abcabba", "cbabac"),
    ("the quick brown fox", "the quick red fox"),
    ("", "abc"),
    ("abc", ""),
    ("same", "same"),
    ("abcdef", "uvwxyz"),
    ([1, 2, 3, 4, 5], [1, 3, 5, 6]),
]


def test_both_algorithms_rebuild_the_target():
    for a, b in CASES:
        for algorithm in (lcs_diff, myers_diff):
            edits = algorithm(a, b)
            assert apply_edits(a, edits) == list(b), (algorithm.__name__, a, b)


def test_both_algorithms_agree_on_the_edit_count():
    for a, b in CASES:
        assert edit_distance(lcs_diff(a, b)) == edit_distance(myers_diff(a, b)), (a, b)


def test_edit_count_is_minimal_and_no_worse_than_difflib():
    for a, b in CASES:
        a, b = list(a), list(b)
        edits = myers_diff(a, b)
        lcs_length = sum(1 for kind, _ in lcs_diff(a, b) if kind == "equal")
        assert edit_distance(edits) == (len(a) - lcs_length) + (len(b) - lcs_length), (a, b)
        reference = difflib.SequenceMatcher(a=a, b=b)
        # a replace of i tokens by j tokens costs i deletions plus j insertions
        difflib_edits = sum((i2 - i1) + (j2 - j1)
                            for tag, i1, i2, j1, j2 in reference.get_opcodes() if tag != "equal")
        assert edit_distance(edits) <= difflib_edits, (a, b)


def test_identical_sequences_have_no_edits():
    edits = myers_diff("abcdef", "abcdef")
    assert edit_distance(edits) == 0
    assert all(kind == "equal" for kind, _ in edits)


def test_empty_cases():
    assert lcs_diff("", "") == []
    assert myers_diff("", "") == []
    assert [kind for kind, _ in myers_diff("", "ab")] == ["insert", "insert"]
    assert [kind for kind, _ in myers_diff("ab", "")] == ["delete", "delete"]


def test_apply_edits_rejects_an_inconsistent_script():
    with pytest.raises(ValueError):
        apply_edits("abc", [("equal", "x")])
    with pytest.raises(ValueError):
        apply_edits("abc", [("equal", "a")])
    with pytest.raises(ValueError):
        apply_edits("abc", [("sideways", "a")])


def test_a_realistic_line_diff():
    old = "alpha\nbeta\ngamma\ndelta\n".splitlines()
    new = "alpha\nbeta changed\ngamma\ndelta\nepsilon\n".splitlines()
    edits = myers_diff(old, new)
    assert apply_edits(old, edits) == new
    assert edit_distance(edits) == 3
