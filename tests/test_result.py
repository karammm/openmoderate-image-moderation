import pytest

from openmoderate.result import Label, ModerationResult


def make_result() -> ModerationResult:
    return ModerationResult(
        [
            Label("weapons", 0.91, parent="violence", threshold=0.5),
            Label("nudity", 0.40, threshold=0.5),
            Label("neutral", 0.05),
        ],
        source="a.jpg",
    )


def test_label_flagged_requires_threshold_and_is_inclusive():
    assert Label("x", 0.5, threshold=0.5).flagged
    assert not Label("x", 0.49, threshold=0.5).flagged
    assert not Label("x", 1.0).flagged


def test_violations_and_is_safe():
    res = make_result()
    assert [v.name for v in res.violations] == ["weapons"]
    assert not res.is_safe


def test_empty_result_is_safe():
    res = ModerationResult()
    assert res.is_safe
    assert res.violations == []


def test_score_lookup_and_missing_name():
    res = make_result()
    assert res.score("nudity") == pytest.approx(0.40)
    with pytest.raises(KeyError):
        res.score("missing")


def test_to_dict_shape():
    d = make_result().to_dict()
    assert d["source"] == "a.jpg"
    assert d["is_safe"] is False
    assert [v["name"] for v in d["violations"]] == ["weapons"]
    assert d["violations"][0]["parent"] == "violence"
    assert [x["name"] for x in d["labels"]] == ["weapons", "nudity", "neutral"]


def test_repr_lists_only_violations():
    assert repr(make_result()) == "ModerationResult(is_safe=False, violations=[weapons=0.91])"
    assert repr(ModerationResult()) == "ModerationResult(is_safe=True, violations=[])"
