# EcoSmart Assistant

EcoSmart Assistant is a local-first sustainability copilot. It parses plain text about your day-to-day habits—commutes, showers, device usage—and responds with pragmatic insights. Everything runs with deterministic heuristics; no external LLMs or APIs are required.

## Features
- **Modular specialist roster**: carbon, energy, water agents plus a progress coach fallback.
- **Elegant web UI**: glassmorphism layout, HTMX interactions, session persistence via cookies.
- **Pure Python analytics**: transparent detectors and metrics in `src/ecosmart_agent/`.
- **Tests included**: detector, agent, and server smoke tests for easy regression checks.

## Quick start
1. Create a virtual environment (recommended):
	```bash
	python -m venv .venv
	source .venv/bin/activate  # Windows: .venv\Scripts\activate
	```
2. Install dependencies:
	```bash
	pip install -r requirements.txt
	```
3. Launch the web UI:
	```bash
	uvicorn src.server:app --reload
	```
4. Open `http://127.0.0.1:8000` and share a habit snapshot (e.g., “I drive 18 miles each weekday” or “My PC uses 400W for 5 hours”).

## CLI mode
Prefer the terminal? Run the lightweight REPL:
```bash
python -m src.cli
```

## Tests
Run all tests with:
```bash
pytest
```

## Code map
| Path | Description |
| --- | --- |
| `src/ecosmart_agent/detectors.py` | Regex heuristics turning text into structured facts. |
| `src/ecosmart_agent/metrics.py` | Deterministic calculators (CO₂, water, kWh, cost). |
| `src/ecosmart_agent/agents/` | Specialist agents (energy, water, carbon, coach). |
| `src/ecosmart_agent/agent.py` | Orchestrator that routes messages to specialists. |
| `src/server.py` | FastAPI app + HTMX UI surfaces. |
| `templates/`, `static/` | Modern UI layout and styling. |

## Roadmap
- Add additional specialists (solar, incentives, waste) using the same pattern.
- Persist conversations to disk for long-term tracking.
- Surface uncertainty bounds for each metric.

Feel free to fork, tweak the heuristics, or wire the agent into other interfaces. Sustainability nerds unite! :)
