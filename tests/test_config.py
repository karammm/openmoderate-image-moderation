import pytest

from openmoderate import ModerationConfig


def _names(cfg):
    return [c.name for c in cfg.categories]


def test_with_overrides_unknown_category_raises():
    cfg = ModerationConfig()
    for kwargs in ({"thresholds": {"nope": 0.1}}, {"enabled": ["nope"]}, {"disabled": ["nope"]}):
        with pytest.raises(KeyError, match="Unknown category"):
            cfg.with_overrides(**kwargs)


def test_with_overrides_enabled_and_disabled():
    cfg = ModerationConfig()
    first, second = _names(cfg)[:2]
    only = cfg.with_overrides(enabled=[first, second])
    assert _names(only) == [first, second]
    assert _names(only.with_overrides(disabled=[first])) == [second]
    # The original config is not modified.
    assert len(cfg.categories) > 2


def test_with_overrides_threshold_coerced_to_float():
    cfg = ModerationConfig()
    name = _names(cfg)[0]
    updated = cfg.with_overrides(thresholds={name: 1})
    assert updated.categories[0].threshold == 1.0
    assert isinstance(updated.categories[0].threshold, float)


def test_from_dict_model_overrides_preset():
    cfg = ModerationConfig.from_dict({"preset": "accurate", "model": "ViT-B-32", "trim_borders": 0})
    assert cfg.model_name == "ViT-B-32"
    assert cfg.margin_bias == 3.0
    assert cfg.trim_borders is False


def test_from_dict_custom_category_defaults():
    cfg = ModerationConfig.from_dict({"custom_categories": [{"name": "mine", "prompts": ["a b"]}]})
    mine = cfg.categories[-1]
    assert mine.name == "mine" and mine.threshold == 0.5 and mine.parent is None
    assert mine.prompts == ("a b",)


def test_from_dict_unknown_preset_raises():
    with pytest.raises(ValueError, match="Unknown preset"):
        ModerationConfig.from_dict({"preset": "ultra"})


def test_default_honours_environment_preset(monkeypatch):
    monkeypatch.setenv("OPENMODERATE_PRESET", "accurate")
    assert ModerationConfig.default().model_name == "ViT-L-14"
    monkeypatch.delenv("OPENMODERATE_PRESET")
    assert ModerationConfig.default().model_name == ModerationConfig().model_name


def test_from_yaml_empty_file_gives_default(tmp_path):
    path = tmp_path / "policy.yaml"
    path.write_text("")
    assert ModerationConfig.from_yaml(path).model_name == ModerationConfig().model_name


def test_from_yaml_reads_thresholds(tmp_path):
    name = _names(ModerationConfig())[0]
    path = tmp_path / "policy.yaml"
    path.write_text(f"thresholds:\n  {name}: 0.25\n")
    assert ModerationConfig.from_yaml(path).categories[0].threshold == 0.25
