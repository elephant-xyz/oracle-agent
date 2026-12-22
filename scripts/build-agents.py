#!/usr/bin/env python3
"""Generate every per-tool Oracle agent file from agents/oracle.md.

Usage: python3 scripts/build-agents.py [sync|check]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "agents" / "oracle.md"
HEADER = "Generated from agents/oracle.md by scripts/build-agents.py. Do not edit directly."


def parse(path: Path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise SystemExit(f"{path}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise SystemExit(f"{path}: malformed YAML frontmatter")
    fields = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    body = text[end + len("\n---\n"):].lstrip("\n")
    for key in ("name", "description"):
        if not fields.get(key):
            raise SystemExit(f"{path}: frontmatter must include {key}")
    if "'''" in body:
        raise SystemExit(f"{path}: body must not contain '''")
    return fields, body if body.endswith("\n") else body + "\n"


def yaml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render(fields, body):
    name, desc = fields["name"], fields["description"]
    return {
        # OpenAI Codex custom agent: .codex/agents/oracle.toml
        ROOT / "platforms" / "codex" / "oracle.toml": (
            f"# {HEADER}\n"
            f"name = {json.dumps(name, ensure_ascii=False)}\n"
            f"description = {json.dumps(desc, ensure_ascii=False)}\n"
            f"developer_instructions = '''\n{body}'''\n"
        ),
        # GitHub Copilot custom agent: .github/agents/oracle.agent.md
        ROOT / "platforms" / "copilot" / "oracle.agent.md": (
            f"---\nname: {name}\ndescription: {yaml_str(desc)}\n---\n\n<!-- {HEADER} -->\n\n{body}"
        ),
        # OpenCode subagent: .opencode/agent/oracle.md
        ROOT / "platforms" / "opencode" / "oracle.md": (
            f"---\ndescription: {yaml_str(desc)}\nmode: subagent\n---\n\n<!-- {HEADER} -->\n\n{body}"
        ),
        # Tools with skills but no subagents (Amp, Gemini CLI, Windsurf, Cline, ...)
        ROOT / "skills" / "use-oracle" / "reference" / "oracle-workflow.md": (
            f"<!-- {HEADER} -->\n\n# Oracle workflow\n\n"
            "Follow this when you act as Oracle in a tool without the `oracle` subagent.\n\n"
            f"{body}"
        ),
    }


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "sync"
    if command not in {"sync", "check"}:
        raise SystemExit(__doc__)
    outputs = render(*parse(SOURCE))
    stale = [p for p, c in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != c]
    if command == "check":
        if stale:
            for p in stale:
                print(f"out of sync: {p.relative_to(ROOT)}")
            raise SystemExit("run: python3 scripts/build-agents.py sync")
        print(f"agent files are in sync ({len(outputs)})")
        return
    for p, c in outputs.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(c, encoding="utf-8", newline="\n")
    print(f"wrote {len(outputs)} agent files")


if __name__ == "__main__":
    main()
