# Oracle Agent

Oracle is Elephant's public-data ingestion agent for coding agents. You ask it in plain language
("onboard Lee County", "start Lee on the mining node") and it does the work by driving Elephant's
existing tools:

1. **Onboard a county**: discover its sources, then ingest appraisal/property records, permits,
   Florida Sunbiz corporations and BBB contractor reputation into the Elephant query DB. Oracle uses
   the [`elephant-xyz/skills`](https://github.com/elephant-xyz/skills) stage skills (`onboard-county`
   and friends) against [`oracle-node`](https://github.com/elephant-xyz/oracle-node).
2. **Validate it**: check that transforms capture 100% of available data and reconcile counts.
3. **Start a mining node**: hand the county to an
   [Elephant mining node](https://github.com/elephant-xyz/mining-node) so it stays current.
4. **HOA enrichment** (optional): HOA name, fee and frequency web capture and adjudication.

Oracle never invents ingestion commands. It runs the skills and reports what it verified.

It comes in two parts:

| Part | What it is | Works in |
|---|---|---|
| **`use-oracle` skill** | The operating guide, scripts, references and HOA runtime | Every tool below |
| **`oracle` subagent** | A named agent you can call ("use the oracle agent…") | Claude Code, Cursor, Codex, GitHub Copilot, OpenCode |

Tools without subagents (Amp, Gemini CLI, Windsurf, Cline, …) use the skill alone. It contains the
same workflow in [`reference/oracle-workflow.md`](skills/use-oracle/reference/oracle-workflow.md).

---

## Before you start

Oracle works inside an `oracle-node` workspace. You need:

- **Node.js 22+** and **`gh`** signed in to GitHub.
- An **`oracle-node` checkout** with its sibling repos next to it:

  ```bash
  mkdir elephant && cd elephant
  gh repo clone elephant-xyz/oracle-node
  gh repo clone elephant-xyz/elephant-query-db
  gh repo clone elephant-xyz/Counties-trasform-scripts
  gh repo clone elephant-xyz/lexicon   # optional
  cd oracle-node
  ```

- The **Elephant stage skills** installed in that checkout. Oracle drives these:

  ```bash
  npx skills add elephant-xyz/skills --all -y
  ```

- **AWS** access to the Oracle account: `export AWS_PROFILE=… AWS_REGION=…`. Without it, Oracle can
  still do source discovery and planning, but stops before any live run.
- A **US network egress** for probing county portals (many geo-block).
- **For the mining node**: a machine running (or able to run) `elephant-miner`. See
  [`reference/mining-node.md`](skills/use-oracle/reference/mining-node.md).

Run every install command below **from the `oracle-node` folder**, unless it says `-g` (global).

---

## Install

### Quick install (any tool)

```bash
npx skills add elephant-xyz/oracle-agent -y
```

This detects your coding agent and installs the `use-oracle` skill for it. Add `-g` to install for
your user instead of this project, or `-a <tool>` to pick the tool (for example `-a amp`). Then follow
your tool's section below to add the `oracle` subagent where one is supported.

### Claude Code

**Option A: plugin (skill + subagent, recommended).** Inside Claude Code:

```
/plugin marketplace add elephant-xyz/oracle-agent
/plugin install oracle-agent@elephant-oracle
```

Or from a terminal:

```bash
claude plugin marketplace add elephant-xyz/oracle-agent
```

```bash
claude plugin install oracle-agent@elephant-oracle
```

Restart Claude Code. Check with `/agents` (you should see `oracle`) and `/plugin` (shows
`oracle-agent` enabled).

**Option B: skill only.**

```bash
npx skills add elephant-xyz/oracle-agent -a claude-code -y
```

Installs to `.claude/skills/use-oracle/`.

**Use it:**

```
Use the oracle agent to onboard Lee County, FL. Start with a ~25-parcel pilot.
```

Update the plugin with `/plugin marketplace update elephant-oracle`.

### Cursor

**Option A: plugin (skill + subagent).**

```bash
git clone https://github.com/elephant-xyz/oracle-agent ~/.cursor/plugins/local/oracle-agent
```

Reload Cursor (Command Palette → *Developer: Reload Window*). Update with
`git -C ~/.cursor/plugins/local/oracle-agent pull`.

**Option B: skill + project subagent.**

```bash
npx skills add elephant-xyz/oracle-agent -a cursor -y
mkdir -p .cursor/agents
curl -fsSL https://raw.githubusercontent.com/elephant-xyz/oracle-agent/main/agents/oracle.md -o .cursor/agents/oracle.md
```

**Use it** in Agent chat:

```
/oracle onboard Lee County, FL with a ~25-parcel pilot
```

Or just describe the task. Cursor picks the skill up from its description.

### OpenAI Codex (CLI and IDE)

```bash
npx skills add elephant-xyz/oracle-agent -a codex -y
mkdir -p .codex/agents
curl -fsSL https://raw.githubusercontent.com/elephant-xyz/oracle-agent/main/platforms/codex/oracle.toml -o .codex/agents/oracle.toml
```

For every project, put the agent in `~/.codex/agents/` and use `npx skills add … -g`.

**Use it:**

```
Use the oracle agent to run county-discovery for Collier County, FL.
```

### GitHub Copilot (VS Code, Copilot CLI, coding agent)

```bash
npx skills add elephant-xyz/oracle-agent -a github-copilot -y
mkdir -p .github/agents
curl -fsSL https://raw.githubusercontent.com/elephant-xyz/oracle-agent/main/platforms/copilot/oracle.agent.md -o .github/agents/oracle.agent.md
```

Commit `.github/agents/oracle.agent.md` and `.agents/skills/use-oracle/` if you want the Copilot
coding agent on github.com to use Oracle too.

**Use it:**
- **VS Code:** in Copilot Chat, pick **oracle** from the agent dropdown, then type your request.
- **Copilot CLI:** run `/agent`, choose `oracle`, or say "use the oracle agent to …".

### Amp

```bash
npx skills add elephant-xyz/oracle-agent -a amp -y
```

Amp has no subagent file, so the skill is all you need. **Use it:**

```
Use the use-oracle skill and act as Oracle: onboard Lee County, FL with a 25-parcel pilot.
```

### Gemini CLI

```bash
npx skills add elephant-xyz/oracle-agent -a gemini-cli -y
```

**Use it:** `Act as Oracle using the use-oracle skill: start Lee County on the mining node.`

### Windsurf

```bash
npx skills add elephant-xyz/oracle-agent -a windsurf -y
```

**Use it** in Cascade: `Using the use-oracle skill, act as Oracle and run county-discovery for Lee County, FL.`

### OpenCode

```bash
npx skills add elephant-xyz/oracle-agent -a opencode -y
mkdir -p .opencode/agent
curl -fsSL https://raw.githubusercontent.com/elephant-xyz/oracle-agent/main/platforms/opencode/oracle.md -o .opencode/agent/oracle.md
```

**Use it:** `@oracle onboard Lee County, FL with a 25-parcel pilot`.

### Cline, Roo Code, Kilo, Goose, Aider and others

`npx skills` supports about 80 coding agents. Run it without `-a`. It detects yours, or asks:

```bash
npx skills add elephant-xyz/oracle-agent
```

Then ask your agent to act as Oracle using the `use-oracle` skill.

### Any agent that reads files (no skill support)

Point it at the playbook:

```
Read .agents/skills/use-oracle/SKILL.md and .agents/skills/use-oracle/reference/oracle-workflow.md, then act as Oracle and …
```

Or clone this repo and reference `skills/use-oracle/` directly.

---

## What to ask Oracle

| Goal | Example prompt |
|---|---|
| Full county onboarding | `Onboard Lee County, FL with Oracle. Start with a ~25-parcel pilot.` |
| Research sources only (no AWS) | `Use Oracle to run county-discovery for Collier County, FL.` |
| One stage | `Use Oracle to run sunbiz-corporate-ingest.` |
| Status | `Use Oracle to report Lee County ingestion status with monitoring-county-ingestion.` |
| Start a mining node | `Start Lee County on the mining node with Oracle. Keep publishing in dry run.` |
| Check a running miner | `Use Oracle to check elephant-miner status and Lee County heartbeats.` |
| HOA enrichment | `Use Oracle to run the HOA pass-1 smoke test on 10 homes.` |

Oracle reports what it targeted, which skills it ran, per-stage counts, validation results, blockers
with the exact fix, and, for the mining node, the entry, input, heartbeat state and whether publishing
is dry or live.

**Safety defaults:** Oracle stops before live runs without AWS access. It keeps mining-node publishing
in dry run until you approve going live. It never runs one county on two nodes, and never bypasses
portal challenges or logins.

---

## Update and remove

| Install method | Update | Remove |
|---|---|---|
| `npx skills` | `npx skills update use-oracle` | `npx skills remove use-oracle` |
| Claude Code plugin | `/plugin marketplace update elephant-oracle` | `/plugin uninstall oracle-agent@elephant-oracle` |
| Cursor plugin | `git -C ~/.cursor/plugins/local/oracle-agent pull` | delete that folder |
| Copied agent files | run the `curl` line again | delete the file |

---

## Repository layout

| Path | What it is |
|---|---|
| `agents/oracle.md` | **Source** of the Oracle subagent (Claude Code / Cursor format) |
| `skills/use-oracle/` | The skill: `SKILL.md`, `reference/`, `scripts/`, `fixtures/`, `runtime/` |
| `platforms/codex/oracle.toml` | Codex agent, generated |
| `platforms/copilot/oracle.agent.md` | GitHub Copilot agent, generated |
| `platforms/opencode/oracle.md` | OpenCode agent, generated |
| `skills/use-oracle/reference/oracle-workflow.md` | Agent workflow for tools without subagents, generated |
| `.claude-plugin/` | Claude Code plugin and marketplace manifests |
| `.cursor-plugin/` | Cursor plugin manifest |
| `scripts/build-agents.py` | Regenerates every generated file from `agents/oracle.md` |

## Contributing

1. Edit `agents/oracle.md` or files in `skills/use-oracle/`. Never edit generated files.
2. Run `python3 scripts/build-agents.py`.
3. Run the HOA tests: `cd skills/use-oracle/runtime && npm ci && npm test`.
4. Bump `version` in `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json`.
5. Open a PR. CI checks generated files, manifests, skill discovery and tests.

Never commit secrets, AWS account ids, `DATABASE_URL`, provider API keys, captured pages, receipts,
cohort files or real addresses.
