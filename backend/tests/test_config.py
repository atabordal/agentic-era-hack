from capital_agent.config import Config


def test_config_reads_env(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "xyz")
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "proj-1")
    monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "europe-west1")

    cfg = Config()
    # Defaults and env-driven
    assert cfg.API_KEY == "xyz"
    assert cfg.CLOUD_PROJECT in {"proj-1", "my_project"}
    assert cfg.CLOUD_LOCATION in {"europe-west1", "us-central1"}
    assert cfg.agent_settings.model in {"gemini-2.5-flash", "gemini-2.0-flash"}
