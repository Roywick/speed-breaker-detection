import io
from urllib.request import Request
import pytest
from app import private


def test_redirect():
    req = Request("https://huggingface.co/test")
    req.add_unredirected_header("Authorization", "Bearer placeholder")
    redirect = private.StorageRedirect().redirect_request
    assert not redirect(req, None, 302, "", {}, "https://cdn.hf.co/object").has_header(
        "Authorization"
    )
    for url in ("http://cdn.hf.co/object", "https://hf.co.example.com/file"):
        with pytest.raises(ValueError):
            redirect(req, None, 302, "", {}, url)


def test_wrong_digest(monkeypatch):
    monkeypatch.setenv("HF_REPO_ID", "test/model")
    monkeypatch.setenv("HF_REVISION", "b" * 40)
    monkeypatch.setenv("HF_TOKEN", "placeholder")

    class Offline:
        def open(self, request, timeout):
            return io.BytesIO(b"unverified")

    monkeypatch.setattr(private, "build_opener", lambda *args: Offline())
    with pytest.raises(ValueError, match="hash"):
        private.private_session(lambda path: pytest.fail("Unverified artifact loaded"))
