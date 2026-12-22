# Oracle Agent

Oracle is Elephant's public-data ingestion agent. It discovers, collects, validates, and refreshes
public property and business datasets — county appraisal/property records, county permits, Florida
Sunbiz corporations, and BBB contractor reputation — into the Elephant query DB. It does not
reimplement ingestion: it drives the [`elephant-xyz/skills`](https://github.com/elephant-xyz/skills)
(`onboard-county` and its stage skills) against [`oracle-node`](https://github.com/elephant-xyz/oracle-node).
After onboarding it starts an Elephant [mining node](https://github.com/elephant-xyz/mining-node)
so the county stays current. It also runs HOA name / fee / frequency web enrichment and adjudication.

## What's inside

| Path | What it is |
|---|---|
| `skills/use-oracle/` | The `use-oracle` skill: operating contract, stage-skill map, HOA scripts, references, fixtures, and the deterministic `hoa-web-*` runtime |
| `agents/oracle.md` | The Oracle subagent definition (Claude Code / Cursor format) |
| `.claude-plugin/` | Claude Code plugin + marketplace manifest |
| `.cursor-plugin/` | Cursor plugin manifest |

## Install

### Any coding agent (Claude Code, Cursor, Codex, Amp, …) — as a skill

From your `oracle-node` checkout:

```bash
npx skills add elephant-xyz/oracle-agent -y
npx skills add elephant-xyz/skills --all -y
```

The first command installs `use-oracle`; the second installs the stage skills Oracle drives.

### Claude Code — as a plugin (skill + `oracle` subagent)

```
/plugin marketplace add elephant-xyz/oracle-agent
/plugin install oracle-agent@elephant-oracle
```

### Cursor — as a plugin

```bash
git clone https://github.com/elephant-xyz/oracle-agent ~/.cursor/plugins/local/oracle-agent
```

Then reload Cursor.

## Use

> Onboard Lee County, FL with Oracle. Start with a ~25-parcel pilot.

> Use Oracle to run county-discovery for Collier County, FL.

> Start Lee County on the mining node with Oracle (dry-run publishing).

See [`skills/use-oracle/SKILL.md`](skills/use-oracle/SKILL.md) for prerequisites (oracle-node
checkout and sibling repos, `AWS_PROFILE` / `AWS_REGION`, Node 22+, US egress for county portals).

## HOA runtime tests

```bash
cd skills/use-oracle/runtime
npm install && npm test
```

## Rules

- Never commit secrets, AWS account ids, `DATABASE_URL`, provider API keys, captured pages,
  receipts, cohort files, or real addresses.
- Bump `version` in both plugin manifests when you ship a meaningful change.
