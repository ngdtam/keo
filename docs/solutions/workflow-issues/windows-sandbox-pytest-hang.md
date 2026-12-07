---
title: Windows sandbox hangs uv run pytest and blocks Docker or network commands
date: 2026-12-07
category: workflow-issues
module: Local Dev & Agent Tooling
problem_type: workflow_issue
component: tooling
tags: [windows, sandbox, pytest, uv, docker, agent-workflow]
---

# Windows sandbox hangs `uv run pytest` and blocks Docker or network commands

## Context

On Windows, running `uv run pytest -q` inside the standard agent terminal sandbox (`BypassSandbox: false`) hangs indefinitely after printing initial progress dots (observed hanging for 50+ minutes on `task-63`), whereas running the exact same command with `BypassSandbox: true` completes the full 433-test suite in ~38s. Networked checks (e.g., querying `api.deezer.com`) and Docker rebuilds (`docker compose ... up -d --build`) also fail or cannot reach the daemon inside the sandbox.

## Guidance

- When running `uv run pytest -q`, `docker compose`, `graphify update .`, or HTTP probes against `localhost:8000` / external APIs on Windows in this repo, use `BypassSandbox: true` rather than letting `pytest` hang in the Windows sandbox.
- Fast read-only PowerShell file/text commands (`Get-ChildItem`, `Select-String`) and local `sqlite3` queries work fine inside the sandbox.
