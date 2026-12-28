# HTTP Security Header Auditor

A Python and FastAPI learning project that compares HTTP response headers
and cookie settings on two routes in a local web app.

## What the demo shows

`/before` and `/after` return the same JSON and HTTP status. `/after` adds
`X-Content-Type-Options: nosniff`, `Cache-Control: no-store`, and the
`HttpOnly` attribute on a dummy cookie. The exercise shows how to inspect
those differences in browser DevTools and then check them using Python.

## Run locally on Windows

From the project folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open these routes in your browser:

- `http://127.0.0.1:8000/` — check that the app is running.
- `http://127.0.0.1:8000/before` — view the baseline response.
- `http://127.0.0.1:8000/after` — view the response with the lab settings applied.

Open DevTools → Network, reload each page, and compare the response headers.
Press Ctrl+C in PowerShell to stop the server.

## Project progress

- [x] Add local FastAPI routes for the comparison.
- [ ] Build a Python checker for the two localhost responses.
- [ ] Export before-and-after results to JSON and Markdown.
- [ ] Add tests for missing headers, unexpected values, and timeouts.

## Scope

This lab runs over HTTP on localhost and uses fictional data and a dummy
cookie. The checks describe the responses in this exercise. HTTPS-only
settings and broader application security are outside its scope.