import httpx
from http.cookies import CookieError, SimpleCookie

BASE_URL = "http://127.0.0.1:8000"

EXPECTED_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}

def check_session_cookie(response):
    for header in response.headers.get_list("set-cookie"):
        cookies = SimpleCookie()
        try:
            cookies.load(header)
        except CookieError:
            print("  REVIEW | Could not parse a Set-Cookie header")
            continue

        session = cookies.get("lab_session")
        if session is None:
            continue

        if session["httponly"]:
            print("  PASS | lab_session has HttpOnly")
        else:
            print("  REVIEW | lab_session is missing HttpOnly")
        return

    print("  REVIEW | Expected lab_session cookie was not found")


def audit_route(client, route):
    response = client.get(f"{BASE_URL}/{route}")
    response.raise_for_status()
    print(f"\n/{route} — HTTP {response.status_code}")

    for name, expected in EXPECTED_HEADERS.items():
        actual = response.headers.get(name)
        result = "PASS" if actual == expected else "REVIEW"
        value = actual if actual is not None else "(missing)"
        print(f"  {result} | {name} | found {value} | expected {expected}")

    


def main():
    with httpx.Client(timeout=3.0, follow_redirects=False, trust_env=False) as client:
        for route in ("before", "after"):
            try:
                audit_route(client, route)
            except httpx.RequestError as error:
                print(f"/{route} — request failed: {error}")
                return 1
            except httpx.HTTPStatusError as error:
                print(f"/{route} — unexpected HTTP status: {error.response.status_code}")
                return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())