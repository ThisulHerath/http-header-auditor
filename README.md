# HTTP Security Header Auditor

A Python and FastAPI project that checks HTTP response headers and cookie
attributes on a local demo app. It compares two routes and saves the results
as JSON and Markdown.

## What it checks

| Check | Expected setting | Purpose |
| --- | --- | --- |
| `X-Content-Type-Options` | `nosniff` | Tells the browser to respect the declared content type. |
| `Cache-Control` | `no-store` | Tells HTTP caches to avoid storing the sample response. |
| `lab_session` cookie | `HttpOnly` | Prevents browser JavaScript from reading the dummy cookie. |

The `/before` and `/after` routes return the same JSON body and `200 OK`.
The difference is in their response settings. This demonstrates how a
response can work normally while a required security setting is missing.

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Runs the local FastAPI server and defines the two demo routes. |
| `audit.py` | Requests both routes, checks their settings, and generates reports. |
| `requirements.txt` | Lists the Python dependencies. |
| `reports/header-audit.md` | Shows a side-by-side comparison for readers. |
| `reports/header-audit.json` | Records the HTTP status and expected and observed values for each check. |

## Run on Windows

Open PowerShell in the project folder. Create a virtual environment and
install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the FastAPI server and leave this terminal open:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open a second PowerShell terminal in the same project folder and run:

```powershell
.\.venv\Scripts\python.exe audit.py
```

Open the [Markdown report](reports/header-audit.md) or the
[JSON report](reports/header-audit.json). Each successful run replaces
both files. Press Ctrl+C in the first terminal to stop the server.

## Expected results

| Route | HTTP status | Audit result |
| --- | --- | --- |
| `/before` | `200 OK` | Three `REVIEW` results |
| `/after` | `200 OK` | Three `PASS` results |

`PASS` means the response matches the expected setting. `REVIEW` means
the setting was missing or differed from the policy for this lab.

## What I learned

- How to inspect HTTP response headers in browser DevTools and Python.
- How to use HTTPX to make requests to a local FastAPI service.
- How to compare a response against a defined policy and verify a change.
- How to export the same results to JSON for programs and Markdown for readers.

## Scope 

This auditor checks two fixed localhost routes over HTTP. It uses a dummy
cookie and does not save its value. The results apply to the three settings
listed above.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The six test cases cover expected, missing, and unexpected headers,
cookie handling with and without `HttpOnly`, and a simulated timeout.
The tests run without starting the FastAPI server..