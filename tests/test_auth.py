import app.auth as auth


def test_verify_password_accepts_exact_secret(monkeypatch):
    monkeypatch.setattr(auth.st, "secrets", {"auth": {"password": "test-secret"}})
    assert auth.verify_password("test-secret")
    assert not auth.verify_password("wrong-secret")


def test_verify_password_requires_configuration(monkeypatch):
    monkeypatch.setattr(auth.st, "secrets", {})
    try:
        auth.verify_password("test-secret")
    except RuntimeError as exc:
        assert "not configured" in str(exc)
    else:
        raise AssertionError("Missing authentication configuration should fail safely")
