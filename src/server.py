"""FastAPI server serving a modern UI for the EcoSmart agent."""

from __future__ import annotations

import uuid
from typing import Dict, List

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ecosmart_agent import EcoSmartAgent

app = FastAPI(title="EcoSmart Assistant", version="1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


class SessionContext:
    def __init__(self) -> None:
        self.agent = EcoSmartAgent()
        self.thread: List[Dict[str, str]] = []


class SessionStore:
    def __init__(self) -> None:
        self._sessions: Dict[str, SessionContext] = {}

    def get(self, session_id: str) -> SessionContext:
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionContext()
        return self._sessions[session_id]

    def reset(self, session_id: str) -> None:
        if session_id in self._sessions:
            self._sessions[session_id] = SessionContext()


store = SessionStore()


@app.middleware("http")
async def attach_session(request: Request, call_next):
    cookie_session_id = request.cookies.get("session_id")
    created = False
    if not cookie_session_id:
        cookie_session_id = uuid.uuid4().hex
        created = True
    request.state.session_id = cookie_session_id
    response = await call_next(request)
    if created:
        response.set_cookie(
            key="session_id",
            value=cookie_session_id,
            httponly=True,
            samesite="lax",
            max_age=30 * 24 * 3600,
        )
    return response


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    session = store.get(request.state.session_id)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "request": request,
            "thread": session.thread,
            "history_length": len(session.agent.history),
        },
    )


@app.post("/chat")
async def chat(request: Request, message: str = Form(...)):
    cleaned = message.strip()
    if not cleaned:
        return RedirectResponse("/", status_code=303)

    session = store.get(request.state.session_id)
    reply = session.agent.reply(cleaned)
    session.thread.append({"role": "user", "content": cleaned})
    session.thread.append({"role": "agent", "content": reply})

    if "hx-request" in request.headers:  # HTMX partial update
        return templates.TemplateResponse(
            request,
            "partials/thread.html",
            {"request": request, "thread": session.thread},
        )

    return RedirectResponse("/", status_code=303)


@app.post("/reset")
async def reset_session(request: Request):
    store.reset(request.state.session_id)
    if "hx-request" in request.headers:
        return JSONResponse({"status": "reset"})
    return RedirectResponse("/", status_code=303)


if __name__ == "__main__":
    import uvicorn  # type: ignore[import-not-found]

    uvicorn.run(app, host="0.0.0.0", port=8000)
