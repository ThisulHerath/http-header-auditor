from http.cookies import CookieError, SimpleCookie

import httpx

BASE_URL = "http://127.0.0.1:8000"
ROUTES = ("before", "after")
SESSION_COOKIE = "lab_session"

EXPECTED_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


def check_headers(response):
    for name, expected in EXPECTED_HEADERS.items():
        actual = response.headers.get(name)

        if actual == expected:
            print(f"  PASS   | {name} | {actual}")
        else:
            found = actual if actual is not None else "(missing)"
            print(f"  REVIEW | {name} | found {found} | expected {expected}")


def check_session_cookie(response):
    for header in response.headers.get_list("set-cookie"):
        cookies = SimpleCookie()

        try:
            cookies.load(header)
        except CookieError:
            continue

        session_cookie = cookies.get(SESSION_COOKIE)

        if session_cookie is None:
            continue

        # Print the flag only. Keep the cookie value out of the output.
        if session_cookie["httponly"]:
            print(f"  PASS   | {SESSION_COOKIE} has HttpOnly")
        else:
            print(f"  REVIEW | {SESSION_COOKIE} is missing HttpOnly")
        return

    print(f"  REVIEW | Could not read the expected {SESSION_COOKIE} cookie")


def audit_route(client, route):
    response = client.get(f"{BASE_URL}/{route}")
    response.raise_for_status()

    print(f"\n/{route} | HTTP {response.status_code}")
    check_headers(response)
    check_session_cookie(response)


def main():
    with httpx.Client(
        timeout=3.0,
        follow_redirects=False,
        trust_env=False,
    ) as client:
        for route in ROUTES:
            try:
                audit_route(client, route)
            except httpx.RequestError:
                print(f"/{route} | Could not reach the local FastAPI server.")
                return 1
            except httpx.HTTPStatusError as error:
                print(f"/{route} | Unexpected HTTP {error.response.status_code}")
                return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())