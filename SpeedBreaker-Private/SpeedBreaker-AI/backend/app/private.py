"""Fetch only the validated E4 export. Never forward authorization on redirects."""

import hashlib
import os
import re
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

DIGEST = "53033e167ebe3a85b2df301a3d1d44ebd945a04cd0b43da63527dfec4f76e155"


class StorageRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        host = target.hostname or ""
        if target.scheme != "https" or not (
            host == "huggingface.co" or host.endswith((".huggingface.co", ".hf.co"))
        ):
            raise ValueError("Unexpected artifact redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def private_session(session):
    repo = os.environ["HF_REPO_ID"]
    revision = os.environ["HF_REVISION"]
    token = os.environ["HF_TOKEN"]
    if (
        not re.fullmatch(r"[\w.-]+/[\w.-]+", repo)
        or ".." in repo
        or not re.fullmatch(r"[a-f0-9]{40}", revision)
        or not token
    ):
        raise ValueError("Invalid private configuration")
    request = Request(f"https://huggingface.co/{repo}/resolve/{revision}/e4.onnx")
    request.add_unredirected_header("Authorization", "Bearer " + token)
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "e4.onnx")
        with (
            build_opener(StorageRedirect).open(request, timeout=45) as response,
            open(path, "xb") as out,
        ):
            while block := response.read(256 * 1024):
                if out.tell() + len(block) > 42 * 1024**2:
                    raise ValueError("Unexpected artifact size")
                digest.update(block)
                out.write(block)
        if digest.hexdigest() != DIGEST:
            raise ValueError("Unexpected artifact hash")
        return session(path)
