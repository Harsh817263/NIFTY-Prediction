import os
from pathlib import Path

import scripts.refresh_dhan_token as refresh


def test_refresh_token_posts_credentials_and_writes_only_to_github_env(monkeypatch, tmp_path):
    env_file = tmp_path / "github_env"
    monkeypatch.setenv("DHAN_CLIENT_ID", "test-client")
    monkeypatch.setenv("DHAN_PIN", "123456")
    monkeypatch.setenv("DHAN_TOTP_SECRET", "JBSWY3DPEHPK3PXP")
    monkeypatch.setenv("GITHUB_ENV", str(env_file))
    monkeypatch.setattr(refresh.pyotp, "TOTP", lambda secret: type("T", (), {"now": lambda self: "123456"})())

    captured = {}

    class Response:
        ok = True
        status_code = 200

        @staticmethod
        def json():
            return {"accessToken": "x" * 40}

    def fake_post(url, *, params, timeout):
        captured.update(url=url, params=params, timeout=timeout)
        return Response()

    monkeypatch.setattr(refresh.requests, "post", fake_post)
    assert refresh.main() == 0
    assert captured["url"] == "https://auth.dhan.co/app/generateAccessToken"
    assert set(captured["params"]) == {"dhanClientId", "pin", "totp"}
    assert captured["params"]["dhanClientId"] == "test-client"
    assert env_file.read_text().startswith("DHAN_JOB_ACCESS_TOKEN=")
    assert "x" * 40 in env_file.read_text()
