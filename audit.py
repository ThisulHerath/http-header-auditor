import json
from http.cookies import CookieError, SimpleCookie
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8000"
ROUTES = ("before", "after")
REPORT_DIR = Path(__file__).resolve().parent / "reports"

EXPECTED_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


def check_headers(response):
    results = []

    for name, expected in EXPECTED_HEADERS.items():
        actual = response.headers.get(name)
        results.append({
            "name": name,
            "result": "PASS" if actual == expected else "REVIEW",
            "expected": expected,
            "actual": actual,
        })

    return results


def check_session_cookie(response):
    actual = "Cookie missing or unreadable"

    for header in response.headers.get_list("set-cookie"):
        cookies = SimpleCookie()
        try:
            cookies.load(header)
        except CookieError:
            continue

        session = cookies.get("lab_session")
        if session is not None:
            actual = "Present" if session["httponly"] else "Missing"
            break

    return {
        "name": "lab_session HttpOnly",
        "result": "PASS" if actual == "Present" else "REVIEW",
        "expected": "Present",
        "actual": actual,
    }


def audit_route(client, route):
    response = client.get(f"{BASE_URL}/{route}")
    response.raise_for_status()

    checks = check_headers(response)
    checks.append(check_session_cookie(response))

    return {
        "route": f"/{route}",
        "status": response.status_code,
        "checks": checks,
    }


def save_reports(audits):
    REPORT_DIR.mkdir(exist_ok=True)

    json_path = REPORT_DIR / "header-audit.json"
    json_path.write_text(json.dumps(audits, indent=2) + "\n", encoding="utf-8")

    before, after = audits
    after_checks = {check["name"]: check for check in after["checks"]}

    lines = [
        "# Local HTTP header audit",
        "",
        f"`{before['route']}` returned HTTP {before['status']}. "
        f"`{after['route']}` returned HTTP {after['status']}.",
        "",
        "| Check | Before | After |",
        "| --- | --- | --- |",
    ]

    for check in before["checks"]:
        name = check["name"]
        lines.append(
            f"| {name} | {check['result']} | {after_checks[name]['result']} |"
        )

    lines.extend([
        "",
        "REVIEW means the response differs from the local lab policy.",
        "See the JSON report for the expected and observed values.",
    ])

    markdown_path = REPORT_DIR / "header-audit.md"
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    audits = []

    with httpx.Client(timeout=3.0, follow_redirects=False, trust_env=False) as client:
        for route in ROUTES:
            try:
                audit = audit_route(client, route)
            except httpx.RequestError:
                print(f"/{route} | Could not reach the local FastAPI server.")
                return 1
            except httpx.HTTPStatusError as error:
                print(f"/{route} | Unexpected HTTP {error.response.status_code}")
                return 1

            audits.append(audit)
            print(f"\n{audit['route']} | HTTP {audit['status']}")
            for check in audit["checks"]:
                print(f"  {check['result']} | {check['name']}")

    save_reports(audits)
    print("\nSaved reports/header-audit.json and reports/header-audit.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())