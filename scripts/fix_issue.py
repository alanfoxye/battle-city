#!/usr/bin/env python3
"""Invoke Cursor Cloud Agent to fix a GitHub Issue (used by GitHub Actions)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from cursor_sdk import Agent, AgentOptions, CloudAgentOptions, CursorAgentError


def _load_issue_context() -> dict:
    path = Path(os.environ.get("ISSUE_CONTEXT_FILE", "issue_context.json"))
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "number": os.environ.get("ISSUE_NUMBER", ""),
        "title": os.environ.get("ISSUE_TITLE", ""),
        "body": os.environ.get("ISSUE_BODY", ""),
    }


def main() -> int:
    api_key = os.environ.get("CURSOR_API_KEY")
    if not api_key:
        print("CURSOR_API_KEY is not set", file=sys.stderr)
        return 1

    repo = os.environ.get("GITHUB_REPOSITORY", "alanfoxye/battle-city")
    issue = _load_issue_context()
    number = issue.get("number", "")
    title = issue.get("title", "")
    body = issue.get("body", "") or "(no description)"

    prompt = f"""Fix GitHub Issue #{number} in the Battle City (坦克大战) Pygame project.

Repository: {repo}
Title: {title}

Issue description:
{body}

Requirements:
1. Read the issue and locate the root cause in the codebase.
2. Implement a minimal, focused fix matching existing code style.
3. Verify with: python -c "from src.game import Game; print('ok')"
4. Commit with a message like: fix: <summary> (fixes #{number})
5. Open a pull request that references fixes #{number}
6. In the PR description, summarize what changed and how to test."""

    try:
        result = Agent.prompt(
            prompt,
            AgentOptions(
                api_key=api_key,
                model="composer-2.5",
                cloud=CloudAgentOptions(
                    repos=[repo],
                    auto_create_pr=True,
                    skip_reviewer_request=True,
                ),
            ),
        )
    except CursorAgentError as err:
        print(f"Cursor Agent startup failed: {err}", file=sys.stderr)
        return 1

    print(f"status={result.status}")
    if result.result:
        print(result.result)

    if result.status == "error":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
