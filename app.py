from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="HTTP Header Auditor Lab")


@app.get("/")
def home():
    return {"message": "Header auditor ready"}


@app.get("/before")
def before():
    response = JSONResponse({"document": "Sample report"})
    response.set_cookie("lab_session", "dummy-value", samesite="lax")
    return response


@app.get("/after")
def after():
    response = JSONResponse(
        {"document": "Sample report"},
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )
    response.set_cookie(
        "lab_session",
        "dummy-value",
        httponly=True,
        samesite="lax",
    )
    return response