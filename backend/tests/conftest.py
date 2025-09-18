import sys
from pathlib import Path
from dotenv import load_dotenv
import types
import sys as _sys


def pytest_configure():
    # Ensure backend directory is on sys.path for absolute imports like capital_agent.*
    repo_root = Path(__file__).resolve().parents[2]
    backend_dir = repo_root / "backend"
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))

    # Load environment variables from .env at project root if present
    load_dotenv()

    # Provide lightweight stubs for google.adk modules used in callbacks
    # to avoid importing the real package during unit tests.
    def _ensure_module(name: str):
        if name in _sys.modules:
            return _sys.modules[name]
        mod = types.ModuleType(name)
        _sys.modules[name] = mod
        return mod

    google_pkg = _ensure_module("google")
    adk_pkg = _ensure_module("google.adk")

    # Submodules required by callbacks
    agents_pkg = _ensure_module("google.adk.agents")
    models_pkg = _ensure_module("google.adk.models")
    tools_pkg = _ensure_module("google.adk.tools")
    sessions_pkg = _ensure_module("google.adk.sessions")

    # Define leaf modules
    cb_ctx_mod = _ensure_module("google.adk.agents.callback_context")
    inv_ctx_mod = _ensure_module("google.adk.agents.invocation_context")
    tool_ctx_mod = _ensure_module("google.adk.tools.tool_context")
    state_mod = _ensure_module("google.adk.sessions.state")

    # Minimal classes used only for typing/attribute access in tests
    class _CallbackContext:
        def __init__(self):
            self.state = {}

    class _InvocationContext:
        def __init__(self, state=None):
            self.state = state or {}

    class _LlmRequest:
        def __init__(self, contents=None):
            self.contents = contents or []

    class _BaseTool:
        name: str = ""

    class _ToolContext:
        def __init__(self):
            self.state = {}

    class _State(dict):
        pass

    # Attach stubs
    cb_ctx_mod.CallbackContext = _CallbackContext
    inv_ctx_mod.InvocationContext = _InvocationContext
    models_pkg.LlmRequest = _LlmRequest
    tools_pkg.BaseTool = _BaseTool
    tool_ctx_mod.ToolContext = _ToolContext
    state_mod.State = _State

    # Stub Google Cloud modules used by the db client so imports succeed
    cloud_pkg = _ensure_module("google.cloud")
    firestore_mod = _ensure_module("google.cloud.firestore")
    # Provide a placeholder Client type; tests monkeypatch it anyway
    class _FirestoreClient:
        def __init__(self, *_, **__):
            pass
    firestore_mod.Client = _FirestoreClient

    oauth2_pkg = _ensure_module("google.oauth2")
    svc_account_mod = _ensure_module("google.oauth2.service_account")
    class _Credentials:
        @staticmethod
        def from_service_account_file(_):
            return _Credentials()
    svc_account_mod.Credentials = _Credentials
