import pytest
import os
from types import SimpleNamespace

from capital_agent.db.client import get_db_client
from dotenv import load_dotenv



def test_get_db_client_requires_env_vars(monkeypatch, tmp_path):

    # Load environment variables from .env at project root if present
    load_dotenv()


    # Unset envs first
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)

    with pytest.raises(RuntimeError):
        get_db_client()

    load_dotenv()


    # Set credentials path but file missing
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", str(tmp_path / "missing.json"))
    with pytest.raises(FileNotFoundError):
        get_db_client()


def test_get_db_client_success(monkeypatch, tmp_path):

    load_dotenv()

    # monkeypatch firestore and credentials constructors
    class _FakeCreds:
        @staticmethod
        def from_service_account_file(_):
            return object()

    class _FakeFirestoreClient:
        def __init__(self, project, credentials):
            self.project = project
            self.credentials = credentials

    import capital_agent.db.client as dbc

    monkeypatch.setattr(dbc.service_account, "Credentials", _FakeCreds)
    monkeypatch.setattr(dbc, "firestore", SimpleNamespace(Client=_FakeFirestoreClient))

    client = get_db_client()
    assert isinstance(client, _FakeFirestoreClient)
    assert client.project == os.getenv("GOOGLE_CLOUD_PROJECT")
