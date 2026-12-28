import httpx
import pytest

import audit


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        (
            {
                "X-Content-Type-Options": "nosniff",
                "Cache-Control": "no-store",
            },
            ["PASS", "PASS"],
        ),
        ({}, ["REVIEW", "REVIEW"]),
        (
            {
                "X-Content-Type-Options": "unexpected",
                "Cache-Control": "public",
            },
            ["REVIEW", "REVIEW"],
        ),
    ],
)
def test_header_checks(headers, expected):
    response = httpx.Response(200, headers=headers)
    results = audit.check_headers(response)

    assert [check["result"] for check in results] == expected


def test_cookie_with_httponly_passes():
    response = httpx.Response(
        200,
        headers=[
            ("Set-Cookie", "other=demo; Path=/"),
            ("Set-Cookie", "lab_session=dummy-value; HttpOnly; SameSite=Lax"),
        ],
    )

    result = audit.check_session_cookie(response)

    assert result["result"] == "PASS"
    assert "dummy-value" not in str(result)


def test_cookie_without_httponly_needs_review():
    response = httpx.Response(
        200,
        headers={"Set-Cookie": "lab_session=dummy-value; SameSite=Lax"},
    )

    assert audit.check_session_cookie(response)["result"] == "REVIEW"


def test_timeout_reports_failure(monkeypatch, capsys, tmp_path):
    def simulate_timeout(self, url):
        raise httpx.ReadTimeout("Simulated timeout")

    monkeypatch.setattr(httpx.Client, "get", simulate_timeout)
    monkeypatch.setattr(audit, "REPORT_DIR", tmp_path)

    assert audit.main() == 1
    assert "Could not reach the local FastAPI server" in capsys.readouterr().out
    assert not (tmp_path / "header-audit.json").exists()