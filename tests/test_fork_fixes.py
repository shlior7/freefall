"""Gateway base URL without /v1, and the default checker following the planner."""

from freefall.config import load_config
from freefall.providers.anthropic import versioned


def test_anthropic_base_url_gets_v1():
    assert versioned("https://gw.example.com/anthropic") == "https://gw.example.com/anthropic/v1"
    assert versioned("https://api.anthropic.com/v1") == "https://api.anthropic.com/v1"
    assert versioned("") == ""


def _cfg(tmp_path, monkeypatch, body, **env):
    for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "FREEFALL_DECIDER", "FREEFALL_PROVIDER"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    p = tmp_path / "config.toml"
    p.write_text(body)
    return load_config(p)


def test_decider_follows_planner_without_openai_key(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, monkeypatch, 'provider = "anthropic:claude-haiku-5-5"\n', ANTHROPIC_API_KEY="k")
    assert cfg.decider == "structured:anthropic:claude-haiku-5-5"


def test_decider_default_kept_with_openai_key(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, monkeypatch, 'provider = "anthropic:claude-haiku-5-5"\n', ANTHROPIC_API_KEY="k", OPENAI_API_KEY="o")
    assert cfg.decider == "openai:gpt-6-luna"


def test_named_decider_untouched(tmp_path, monkeypatch):
    body = 'provider = "anthropic:claude-haiku-5-5"\ndecider = "local"\n'
    assert _cfg(tmp_path, monkeypatch, body, ANTHROPIC_API_KEY="k").decider == "local"



def test_media_keys_parse():
    from freefall.act.keys import parse_combo

    assert parse_combo("play") == ["playpause"]
    assert parse_combo("next_track") == ["nexttrack"]
    assert parse_combo("prevtrack") == ["previoustrack"]
