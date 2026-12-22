---
name: use-oracle
description: "Operating guide for the Oracle public-data ingestion agent: install and drive the elephant-xyz/skills (onboard-county + stage skills) against the oracle-node pipeline to discover, ingest, validate, and refresh county property/permit plus Sunbiz/BBB data into the Neon query DB. Covers the oracle-node checkout layout, sibling repos, AWS_PROFILE/AWS_REGION setup, the stage-skill map, and the milestone scope boundary (Lee County, four sources, query DB; IPFS/indexing/MCP/NEO out). Triggers on: oracle, onboard county, ingest county data, refresh Lee County, appraisal/permit/Sunbiz/BBB ingestion, oracle-node, county-discovery, mining node, elephant-miner, start mining, HOA name/fee/frequency scrape, HOA adjudication, Prism vs NetSuite HOA accuracy."
---

# Use Oracle

Oracle is the public-data ingestion agent. It does NOT contain its own ingestion code — it
**drives the existing `elephant-xyz/skills`** (the `onboard-county` orchestrator and its stage
skills) against the `oracle-node` pipeline, and reads results from the Neon query DB. This skill
is the operating contract: where the work happens, how to install the skills, the stage map, and
the milestone scope boundary.

If your tool has no `oracle` subagent (Amp, Gemini CLI, Windsurf, Cline, and others), act as Oracle by
following [`reference/oracle-workflow.md`](./reference/oracle-workflow.md): the same steps, rules and
report as the subagent.

## What Oracle drives

`elephant-xyz/skills` implements the pipeline: appraisal scrape → lexicon transform → permit
harvest → Sunbiz/BBB enrichment → Neon query DB. Lee County, FL is the first full implementation;
the skills generalize it to any county. Oracle is the named entry point that runs them; it never
re-implements a stage.

## Prerequisites

- Work happens in a checkout of **`oracle-node`** with sibling repos next to it:
  `elephant-query-db`, `Counties-trasform-scripts`, and `lexicon` (optional). The skills assume
  this layout.
- **AWS**: an `AWS_PROFILE` with access to the target account (the existing `elephant-oracle-node`
  stack, or permission to deploy one) and `AWS_REGION` set. Skills never hardcode accounts.
- `gh` authenticated, Node 22+, and — for local portal probing — a **US egress IP** (many county
  portals geo-block; use a VPN/proxy if outside the US).
- If AWS access has not been granted yet, you can still run **`county-discovery`** and dry
  planning (no AWS). STOP before any deploy/ingest run and report that AWS access is required.

## Install the skills

Run from the `oracle-node` checkout (skills land in `./.agents/skills/` and are picked up by
Cursor, Claude Code, Codex, Amp):

```bash
npx skills add elephant-xyz/skills --all -y
```

(or `--skill onboard-county` for just the orchestrator.)

## Stage-skill map

| Skill | Purpose |
|---|---|
| `onboard-county` | Orchestrator: operator intake, then sequences every stage below for a county |
| `bootstrap-oracle-infra` | Verify/bootstrap AWS stacks, buckets, secrets, Neon DB prerequisites |
| `county-discovery` | Research a county: appraiser portal, permit vendor, parcel format, anti-bot posture (no AWS) |
| `county-seed-data` | Produce and stage the parcel seed CSV |
| `county-appraisal-onboarding` | Browser flow, per-county prepare queue, transform-script wiring |
| `validate-county-transform` | Prove transforms extract 100% of available data across variability |
| `county-permit-adapter` | Build the county permit-portal harvester (Accela template + generic path) |
| `county-ingest-run` | Deploy, start the backpressure-aware seed feeder, run end-to-end |
| `monitoring-county-ingestion` | Queue health, S3 artifact counts, Neon counts, ETAs for any county |
| `sunbiz-corporate-ingest` | Florida statewide Sunbiz corporate bulk ingest + lexicon transform |
| `bbb-harvest` | BBB contractor category harvest for reputation/quality enrichment |
| `query-db-loading-matching` | Load artifacts into Neon and cross-match by parcel id / address hash |
| `transform-v2-builder` | Author/repair county transform handler packages for elephant-cli transform v2 |

## How to run

- **Full county (default path):** invoke `onboard-county`. It begins with a one-time operator
  intake (AWS profile/region, seed data, existing assets, sources, additional sources, scope,
  target DB). Answer once; it then runs all stages autonomously, interrupting only for genuine
  blockers. Example prompt:

  > Onboard Lee County, FL with the `onboard-county` skill. Start with a ~25-parcel pilot.

- **Single stage:** invoke a stage skill directly, e.g. `Run county-discovery for Lee County, FL`
  or `Use monitoring-county-ingestion to report Lee County status`.

## Start a mining node

Once a county is onboarded and `validate-county-transform` passes, hand it to an Elephant mining node
([`elephant-xyz/mining-node`](https://github.com/elephant-xyz/mining-node)) so it stays current. Follow
[`reference/mining-node.md`](./reference/mining-node.md):

1. Run `elephant-miner status` on the miner; install from a reviewed checkout if it is missing.
2. Write `counties/<entry>.yaml` with a `prepare:` block: `prepare.source` is the cli-configurations
   script host, `prepare.list` is the seed CSV (County, Tax, Sales History); permits use `recent`/`backfill`.
3. Run `elephant-miner start <entry>` and confirm `RUNNING` heartbeats and rising prepare counts.

Keep `publish.dryRun: true` until the operator approves live IPFS/Atlas publishing. Never run one
county on two nodes, and never bypass a portal challenge.

## Read the query DB

To read ingested data (parcels, permits, Sunbiz companies, BBB, addresses), use the
**`use-elephant-query-db`** skill — the Neon resource is `elephant-query-db`; read credentials
from `DATABASE_URL`; never hardcode or print them.

## HOA name, fee, and frequency enrichment

Run HOA web enrichment as an enrichment track; it never establishes official identity.

- Use the cheap path. Run all web searches through Serper and use Firecrawl only for
  `/scrape`; never call Firecrawl `/search` or structured extraction.
- Capture fee gaps in pass 2 with [`scripts/hoa-serper-pass2.mjs`](./scripts/hoa-serper-pass2.mjs):
  gap homes only; unread pass-1 links, the period matrix, then host-targeted queries, at most
  4 searches and 4 pages per home by default.
- Capture pass 1 with [`scripts/hoa-serper-run.mjs`](./scripts/hoa-serper-run.mjs) (Serper search, Firecrawl pages) per
  [`reference/hoa-serper-run.md`](./reference/hoa-serper-run.md): offline pilot replay,
  10-home smoke test, 1,000-home confirmation checked in `summary.json`, then one county
  at a time; rerun the same command to resume.
- Follow [`reference/hoa-web-ingestion.md`](./reference/hoa-web-ingestion.md) in order:
  freeze the cohort and gap fields, pilot 8–12 rows, then pass 1 (cheap capture only: one
  Serper search per home, at most 2 address-in-URL pages read with Firecrawl), offline
  adjudication, pass 2 for gap rows only (unopened pass-1 links, address variants on
  host-targeted queries, Sunbiz ACTIVE exact base, validated association pages, neighbour
  listings for names only), re-adjudication, verification, and a new versioned output.
- Resolve official HOA/manager identity (Sunbiz, CTMH) with
  [`reference/hoa-property-management.md`](./reference/hoa-property-management.md); keep it
  separate from web observations.
- Accept fees only from tier-2 exact-property pages (address, unit, and city or ZIP agree).
  Keep raw receipts and every explicit amount/frequency tuple. Keep master and
  sub-association fees separate.
- Treat NetSuite `-unit_holding_hoa_dues_cost` as paid-cost truth; never use `actual_dip`.
  Target missing/nonpositive fees and gaps over 7.5%.
- Replay [`fixtures/hoa-web-evidence-cases.json`](./fixtures/hoa-web-evidence-cases.json)
  (synthetic cases) before any broad run.
- Do not publish HOA web enrichment without immutable raw receipts, the adjudicated
  regression set, and a full-cohort shadow run that improves both coverage and NetSuite
  paid-HOA MAE/RMSE.

The deterministic `hoa-web-*` rules live in [`runtime/src/enrichment/`](./runtime/src/enrichment/);
run `npm install && npm test` in `runtime/` to replay the fixtures. The pilot sample and its
cached pages for the free offline replay are in the HOA story's `hoa-serper-run-with-replay.zip`;
keep them, and every cohort and run folder, outside Git.

## Milestone scope (this story)

**In:** Oracle agent + skill packaging; discover Lee County sources; refresh all four source
categories (appraisal/property, permits, Sunbiz, BBB) into the local Neon query DB; validate
completeness against source availability.

**Out (separate story `1215644141347714` — "Oracle Open Data Index and MCP Layer"):** public
IPFS publishing, on-chain / blockchain-style indexing, MCP exposure of Oracle data, NEO rewiring,
and any Elephant.xyz UI. Do not build these here; just do not foreclose them — data lands in S3 +
Neon in a structure that story builds on.

## Rules

- Drive the skills; never improvise ingestion commands a skill does not define.
- Never hardcode or print AWS account ids, secrets, or `DATABASE_URL`.
- Report completeness honestly — name gaps; never claim a refresh not verified against the source.
- Never stamp an HOA name, fee, or frequency from a search snippet or a
  same-community/different-property page, and never default a missing frequency to monthly.
