# Start a mining node for a county

After Oracle onboards a county, it hands the county to an Elephant mining node
([`elephant-xyz/mining-node`](https://github.com/elephant-xyz/mining-node)). The node then keeps the
county's data current: it prepares each parcel or date with elephant-cli, transforms and validates
it, and publishes to Atlas. The mining-node README is the source of truth. Re-read the sections named
below before each install or config change, because the node changes often.

## When

Start a county on a mining node only after all of these are true:

- `onboard-county` (or the stage skills) finished, and `validate-county-transform` passed.
- The county's elephant-cli script is merged in
  [`cli-configurations`](https://github.com/elephant-xyz/cli-configurations) at
  `states/<STATE>/<County>/<Data_group>/<source host>/` (for example
  `states/FL/Lee/County/services2.arcgis.com`), or you have reviewed workflow and transform ZIPs.
- The operator approved county access and any portal disclaimer.
- You know which machine is the miner (its `nodeId`), and no other node owns this county.

If one of these is missing, stop and report what is missing. Do not start a partial run.

## 1. Find or install the node

On the miner, run `elephant-miner status`.

- **It answers:** the node is installed and running. Use its `nodeId` from `config.yaml` as the county's `owner`.
- **The command is missing:** install from a reviewed checkout. Follow README "Standalone installation":
  Node.js 24.10+, Restate Server 1.8.1, Kubo (`brew install kubo`), the release-archive sequence, then
  `bash deploy/install-macos.sh`. Shared settings go in `config.yaml` with `counties: {}`, a unique
  `nodeId`, and an absolute `storage.root` on a persistent volume.
- **The node is not running:** say so and stop. Do not restart someone else's miner without the operator.
- **Testing an unreleased node or CLI:** use README "Isolated side-by-side run". That means a separate
  working directory, Restate data directory, ports, `nodeId`, and `platform: false`. Never touch the
  installed `xyz.elephant.miner.*` agents.

Add a heartbeat block (`heartbeat: { intervalMs: 60000 }`) to `config.yaml` if it is missing, then
run `elephant-miner apply`.

## 2. Write the county file

Save `counties/<entry>.yaml` in the node's config folder. The file name is the county's entry name.
Saving the file changes nothing until you run a command.

Use a seed CSV for data about known parcels: County, Tax, Sales History. Point `prepare.list` at the
seed CSV that `county-seed-data` produced, using an absolute path on the miner.

```yaml
# counties/lee.yaml
owner: <nodeId>
generation: 1
state: FL
site: lee-arcgis
hosts: [services2.arcgis.com]
dataGroup: County
prepare:
  source: services2.arcgis.com # last folder of the cli-configurations script path
  list: /absolute/path/to/lee-seed.csv # parcel_id plus any column the script reads
  batchSize: 10
pacing: { minGapMs: 1500, concurrency: 1, clearChallenge: 0 }
publish:
  enabled: true
  dryRun: true
  atlasRepo: elephant-xyz/atlas
```

Use dates for data that appears over time, such as permits (`dataGroup: Property Improvement`). Use
`recent` and `backfill` instead of `list`. See README "Continuous mining with elephant-cli".

When one source feeds several groups (County, Tax, Sales History from one appraiser fetch), use the
shared-input `dataGroups` form only if README "Shared-input multi-group mining" says the required CLI
build is released. Otherwise, run one single-group entry per group, such as `lee-tax` and
`lee-sales-history`.

## 3. Start and verify

```bash
elephant-miner start lee
elephant-miner status
```

- `start` checks the file and either begins mining or says what is wrong. Fix the file and run it again.
- Confirm progress through Restate (`/MiningWorker/lee-prepare/status`, `-transform`, `-publish`) and the
  heartbeat. The county should report `RUNNING`, and with a list the prepare count should rise toward the
  number of distinct CSV rows.
- For a quick bounded check before the scheduled run, use
  `npm run prepare-run -- lee --limit 5` from the node's working directory, but not while scheduled workers use the same site.
- Check the dry-run publish: `npm run publish-run -- lee --dry-run`.

## Publishing gate

Leave `publish.dryRun: true` until the operator explicitly approves live publishing for this county.
Live publishing uploads a CAR and tables to IPFS and opens or updates an Atlas PR. Before going live:

- `IPFS_API` points at the node's Kubo (`http://127.0.0.1:5001`), and `ATLAS_GITHUB_TOKEN` is in the
  service environment, never in YAML.
- For an E2E check, use `publish.verificationId` (a fresh lowercase slug) so the node opens an Atlas
  **draft** PR. Never mark it ready or merge it.
- A dry run is never E2E. Report it as partial verification.

## Rules

- One county runs on one node. To move a county, `elephant-miner stop` it on the old node, let it drain,
  then start it on the new one with the new `owner`.
- Never bypass a challenge, CAPTCHA, login, payment prompt, or access denial. A challenge pauses the site.
  Advance `pacing.clearChallenge` only after a person has reviewed and cleared it.
- Keep secrets out of county YAML and handler params: Restate journals them.
- Stop with `elephant-miner stop <entry>`. It keeps all progress. Never delete `data/prepare/` or
  `data/publish-runs/`.
- Report the node, entry name, data group, input (CSV rows or date range), heartbeat state, per-stage
  counts, and whether publishing is dry or live.
