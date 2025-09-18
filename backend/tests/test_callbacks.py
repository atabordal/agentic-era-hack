import time
from types import SimpleNamespace

from capital_agent.shared_libraries import callbacks as cb
from capital_agent.entities.customer import Customer


class _Part:
    def __init__(self, text: str):
        self.text = text


class _Content:
    def __init__(self, parts):
        self.parts = parts


class _Request:
    def __init__(self, contents):
        self.contents = contents


class _Context:
    def __init__(self):
        self.state = {}


def test_lowercase_value_nested():
    data = {"KeyA": ["Hello", {"Inner": "WORLD"}], "Mix": ("MiXeD", {"K": "V"})}
    lowered = cb.lowercase_value(data)
    assert "keya" in lowered and "mix" in lowered
    assert lowered["keya"][0] == "hello"
    assert lowered["keya"][1]["inner"] == "world"


def test_validate_customer_id_success():
    customer = Customer.get_customer("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    session_state = {"customer_profile": customer.to_json()}
    ok, err = cb.validate_customer_id("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9", session_state)
    assert ok is True
    assert err is None


def test_validate_customer_id_wrong_id():
    customer = Customer.get_customer("THIS-IS-CLEARLY-WRONG")
    session_state = {"customer_profile": customer.to_json()}
    ok, err = cb.validate_customer_id("other", session_state)
    assert ok is False
    assert isinstance(err, str) and "cannot use the tool" in err.lower()


def test_rate_limit_callback_normalizes_empty_text():
    ctx = _Context()
    req = _Request([_Content([_Part("")])])
    cb.rate_limit_callback(ctx, req)
    assert req.contents[0].parts[0].text == " "
    assert ctx.state["request_count"] == 1


def test_rate_limit_callback_sets_rate_limited_when_no_tokens(monkeypatch):
    ctx = _Context()
    now = time.time()
    ctx.state["timer_start"] = now
    ctx.state["request_count"] = 9
    ctx.state["rate_limit_bucket"] = {"tokens": 0, "last_refill": now}
    req = _Request([_Content([_Part("hello")])])
    cb.rate_limit_callback(ctx, req)
    assert ctx.state.get("rate_limited") is True


def test_fetch_customer_firestore_found(monkeypatch):
    class _Doc:
        def __init__(self):
            self.exists = True

        def to_dict(self):
            return {"customer_id": "abc"}

    class _DocRef:
        def get(self):
            return _Doc()

    class _Collection:
        def document(self, _):
            return _DocRef()

    class _DB:
        def collection(self, _):
            return _Collection()

    monkeypatch.setattr(cb, "get_db_client", lambda: _DB())
    out = cb.fetch_customer_firestore("abc")
    assert out == {"customer_id": "abc"}


def test_fetch_customer_firestore_not_found(monkeypatch):
    class _Doc:
        def __init__(self):
            self.exists = False

    class _DocRef:
        def get(self):
            return _Doc()

    class _Collection:
        def document(self, _):
            return _DocRef()

    class _DB:
        def collection(self, _):
            return _Collection()

    monkeypatch.setattr(cb, "get_db_client", lambda: _DB())
    out = cb.fetch_customer_firestore("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    assert out is None


def test_before_agent_sets_state_when_customer_missing(monkeypatch):
    monkeypatch.setattr(cb, "fetch_customer_firestore", lambda _cid: None)
    ctx = SimpleNamespace(state={})
    cb.before_agent(ctx)
    assert "customer_id" in ctx.state and "customer_profile" in ctx.state


def test_before_agent_sets_state_when_customer_exists(monkeypatch):
    monkeypatch.setattr(cb, "fetch_customer_firestore", lambda _cid: {"foo": "bar"})
    ctx = SimpleNamespace(state={})
    cb.before_agent(ctx)
    assert ctx.state["customer_profile"] == {"foo": "bar"}
    assert "global_instruction" in ctx.state
