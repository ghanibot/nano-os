"""nano-os web dashboard — FastAPI + Jinja2."""
from __future__ import annotations
import json, os, sys
from datetime import datetime
from typing import Optional

# Resolve nano-eco packages
_HERE = os.path.dirname(__file__)
_BASE = os.path.join(_HERE, "..", "..")
for pkg in ["nano-agent", "nano-bus", "nano-budget", "nano-cache", "nano-eval",
            "nano-flow", "nano-guard", "nano-log", "nano-memory", "nano-orchestrator",
            "nano-proxy", "nano-schema", "nano-tools", "nano-life", "nano-sense",
            "nano-mind", "nano-skill", "nano-decide"]:
    p = os.path.abspath(os.path.join(_BASE, pkg))
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

app = FastAPI(title="nano-os")
templates = Jinja2Templates(directory=os.path.join(_HERE, "templates"))

# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_decide():
    try:
        from nano_decide import DecisionQueue
        return DecisionQueue()
    except Exception:
        return None

def _get_mind():
    try:
        from nano_mind import Mind
        return Mind()
    except Exception:
        return None

def _get_budget():
    try:
        from nano_budget import Budget
        return Budget()
    except Exception:
        return None

def _get_life():
    try:
        from nano_life import LifeManager
        return LifeManager()
    except Exception:
        return None

def _get_skills():
    try:
        from nano_skill import SkillRegistry
        return SkillRegistry()
    except Exception:
        return None

def _pending_count():
    q = _get_decide()
    return len(q.pending()) if q else 0

def _base_ctx(active: str, request: Request) -> dict:
    return {"request": request, "active": active, "pending_count": _pending_count()}

# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def overview(request: Request):
    ctx = _base_ctx("home", request)

    # Agents (nano-life)
    agents = []
    life = _get_life()
    if life:
        status = life.status()
        for agent_id, health in status.items():
            agents.append(health)
    ctx["agents"] = agents
    ctx["agents_alive"] = sum(1 for a in agents if a.get("status") in ("idle", "running"))
    ctx["agents_total"] = len(agents)

    # Feed (nano-log)
    feed = []
    try:
        from nano_log import NanoLogger
        logger = NanoLogger()
        if hasattr(logger, "recent"):
            for entry in logger.recent(limit=20):
                feed.append({
                    "time": entry.get("timestamp", "")[:8],
                    "agent": entry.get("source", "system"),
                    "message": entry.get("message", ""),
                    "badge": "blue",
                })
    except Exception:
        pass
    ctx["feed"] = feed

    # Decisions
    q = _get_decide()
    pending_list = q.pending() if q else []
    for d in pending_list:
        d["options_list"] = json.loads(d.get("options", "[]"))
        d["context_dict"] = json.loads(d.get("context", "{}"))
    ctx["pending_decisions"] = len(pending_list)
    ctx["pending_decision_list"] = pending_list

    # Cost
    b = _get_budget()
    ctx["session_cost"] = 0.0
    if b and hasattr(b, "summary"):
        try:
            s = b.summary()
            ctx["session_cost"] = s.get("total_cost", 0.0)
        except Exception:
            pass

    return templates.TemplateResponse("overview.html", ctx)


@app.get("/decide", response_class=HTMLResponse)
async def decide_page(request: Request):
    ctx = _base_ctx("decide", request)
    q = _get_decide()
    pending = []
    history = []
    if q:
        pending = q.pending()
        for d in pending:
            d["options_list"] = json.loads(d.get("options", "[]"))
            d["context_dict"] = json.loads(d.get("context", "{}"))
        history = q.history(limit=30)
    ctx["pending"] = pending
    ctx["history"] = history
    return templates.TemplateResponse("decide.html", ctx)


@app.post("/decide/{decision_id}/approve")
async def decide_approve(decision_id: str, choice: str = Form(...)):
    q = _get_decide()
    if q:
        q.approve(decision_id, choice)
    return RedirectResponse("/decide", status_code=303)


@app.post("/decide/{decision_id}/reject")
async def decide_reject(decision_id: str):
    q = _get_decide()
    if q:
        q.reject(decision_id)
    return RedirectResponse("/decide", status_code=303)


@app.get("/mind", response_class=HTMLResponse)
async def mind_page(request: Request, q: str = "", topic: str = ""):
    ctx = _base_ctx("mind", request)
    mind = _get_mind()
    records = []
    topics = []
    stats = {"total_records": 0, "topics": 0, "contributing_agents": 0}
    if mind:
        topics = mind.topics()
        stats = mind.stats()
        if q or topic:
            records = mind.recall(q or "*", topic=topic, limit=20) if q else mind.by_topic(topic, limit=20)
        else:
            records = mind.by_topic("", limit=20) if not topic else mind.by_topic(topic)
    ctx.update({"records": records, "topics": topics, "stats": stats,
                "query": q, "topic_filter": topic})
    return templates.TemplateResponse("mind.html", ctx)


@app.post("/mind/add")
async def mind_add(topic: str = Form(...), content: str = Form(...), source: str = Form("")):
    mind = _get_mind()
    if mind:
        mind.learn(topic, content, source=source or "manual", agent_id="human")
    return RedirectResponse("/mind", status_code=303)


@app.post("/mind/{record_id}/delete")
async def mind_delete(record_id: str):
    mind = _get_mind()
    if mind:
        mind.forget(record_id)
    return RedirectResponse("/mind", status_code=303)


@app.get("/skills", response_class=HTMLResponse)
async def skills_page(request: Request):
    ctx = _base_ctx("skills", request)
    registry = _get_skills()
    ctx["skills"] = registry.list_skills() if registry else []
    return templates.TemplateResponse("skills.html", ctx)


@app.get("/budget", response_class=HTMLResponse)
async def budget_page(request: Request):
    ctx = _base_ctx("budget", request)
    b = _get_budget()
    ctx["total_cost"] = 0.0
    ctx["by_agent"] = []
    if b:
        try:
            if hasattr(b, "summary"):
                s = b.summary()
                ctx["total_cost"] = s.get("total_cost", 0.0)
            if hasattr(b, "by_source"):
                ctx["by_agent"] = b.by_source()
        except Exception:
            pass
    return templates.TemplateResponse("budget.html", ctx)


@app.get("/feed", response_class=HTMLResponse)
async def feed_page(request: Request):
    ctx = _base_ctx("feed", request)
    feed = []
    try:
        from nano_log import NanoLogger
        logger = NanoLogger()
        if hasattr(logger, "recent"):
            for entry in logger.recent(limit=100):
                feed.append({
                    "time": entry.get("timestamp", "")[:16],
                    "agent": entry.get("source", "system"),
                    "message": entry.get("message", ""),
                    "badge": "blue",
                })
    except Exception:
        pass
    ctx["feed"] = feed
    return templates.TemplateResponse("feed.html", ctx)


@app.get("/agents", response_class=HTMLResponse)
async def agents_page(request: Request):
    ctx = _base_ctx("agents", request)
    life = _get_life()
    agents = []
    if life:
        status = life.status()
        for aid, health in status.items():
            agents.append(health)
    ctx["agents"] = agents
    return templates.TemplateResponse("agents.html", ctx)


@app.get("/sensors", response_class=HTMLResponse)
async def sensors_page(request: Request):
    ctx = _base_ctx("sensors", request)
    ctx["sensors"] = []
    return templates.TemplateResponse("sensors.html", ctx)
