# nano-os

**Mission control web dashboard for your autonomous agent organization.**

Not a desktop app. A lightweight web UI you access from any browser — runs alongside your org 24/7.

## Install

```bash
pip install fastapi uvicorn jinja2 python-multipart
python main.py
# Open http://localhost:7770
```

## Dashboard Pages

| Page | Shows |
|---|---|
| **Overview** | Org health, live feed, pending decisions, costs |
| **Agents** | All running agents, status, task counts |
| **Activity Feed** | Real-time log of org activity |
| **Org Knowledge** | Search/browse nano-mind, add entries manually |
| **Decisions** | ⚠️ Approve/reject pending agent decisions |
| **Skills** | External AI workers (Claude Code, Gemini, Ollama...) |
| **Budget** | Total cost, per-agent breakdown |
| **Sensors** | nano-sense sensor status |

## Human-in-the-loop

When an agent needs a decision, it appears in **Decisions** and **Overview**. One click to approve or reject. The org never gets stuck.

## Architecture

```
nano-sense  →  world events
nano-bus    →  agent communication
nano-life   →  persistent daemons
nano-agent  →  task execution
nano-skill  →  Claude Code / Gemini / Ollama
nano-mind   →  org knowledge
nano-decide →  human approvals
nano-os     →  you see everything here
```
