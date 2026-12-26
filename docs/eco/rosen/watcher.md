---
tags:
  - Rosen Bridge
  - Watcher
  - Setup
  - Guide
  - FAQ
  - Troubleshooting
  - Cross-chain
  - Oracle
owner: docs
last_reviewed: 2026-12-23
source_repos:
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/watcher/deploy-docker.md
  - repo: rosen-bridge/utils
    branch: dev
    paths:
      - packages/cli
source_of_truth:
  - https://github.com/rosen-bridge/operation/tree/dev/docs/watcher/deploy-docker.md
  - https://github.com/rosen-bridge/utils/tree/dev/packages/cli
  - https://github.com/rosen-bridge/watcher/releases/tag/6.2.2
  - https://github.com/rosen-bridge/watcher/releases/tag/6.4.0
  - https://github.com/rosen-bridge/watcher/releases/tag/6.4.1
---

# Ergo Rosen Bridge Watcher Setup

Watchers are integral to Rosen Bridge, serving as cross-chain oracles. They observe and report deposit events on their network to Ergo, contributing to the network's security and expansion.

The current Docker deployment source supports watcher configurations for `ergo`, `cardano`, `bitcoin`, `ethereum`, `binance`, `doge`, `bitcoin-runes`, `firo`, and `handshake`. Every watcher still needs Ergo configuration because permit, reporting, and reward logic is Ergo-based.

### Handshake watchers

For Handshake, use [watcher 6.4.1](https://github.com/rosen-bridge/watcher/releases/tag/6.4.1) or a later release with the lock-address detection fix. Set `network: handshake`. Handshake watchers use an RPC connection only: set `handshake.rpc.url` and, if the endpoint requires it, `timeout`, `username` and `password`; under Docker you can supply `HANDSHAKE_RPC_USERNAME` and `HANDSHAKE_RPC_PASSWORD` instead of putting credentials in `local.yaml`. Set `handshake.initial.height` to the latest Handshake block and `observation.confirmation: 2`. Changing the initial height does not reset an existing database. For a fresh scan, [back up and test a restore](backups.md#rosen-postgresql-backups) first, then configure both initial heights with a new, empty database.

```yaml
network: handshake
ergo:
  type: node
  initialHeight: 1234567
  node:
    url: https://ergo-node.example.org
handshake:
  type: rpc
  rpc:
    url: https://handshake-rpc.example.org
    timeout: 10
  initial:
    height: 200000
observation:
  confirmation: 2
```

Replace both sample heights and URLs. This example uses the [shared environment settings](#docker-deployment-shape) for credentials. See the upstream [Handshake configuration](https://github.com/rosen-bridge/operation/blob/dev/docs/watcher/deploy-docker.md#handshake-config-just-for-handshake-watchers).

See also:

- [Concepts & Assumptions](concepts-assumptions.md)
- [Token Transfer Flows](token-transfer-flows.md)
- [Rosen Guards](rosen-guard.md)

### Flow Overview

```mermaid
sequenceDiagram
    participant ChainX
    participant Watcher as Watchers
    participant Ergo
    participant Guards

    ChainX-->>Watcher: Confirmed deposit (observed via RPC/indexer)
    Watcher->>Ergo: Create event box (per watcher)
    Watcher->>Ergo: Approved event box (after consensus)
    Guards->>ChainX: Independently verify source event
    Guards->>Ergo: Sign resulting tx (mint/burn) after checks
    Guards->>Ergo: Monitor confirmations to finality
```

## Watcher Setup Guides

Use the [current Docker setup](#docker-deployment-shape) for credentials, permissions and configuration, and follow the [PostgreSQL backup instructions](backups.md#rosen-postgresql-backups) before upgrades. The community tutorials below include older releases and may show different commands.

//// details | Tutorials
     {type: info, open: true}
/// details | Pre-requisites
     {type: danger, open: true}
See the [pre-requisites page](rosen-preq.md) for information on setting up a local node, as well as minimal hardware and software requirements. (Docker)
///
There is a [General Watchers app Tutorials Playlist](https://youtube.com/playlist?list=PLyQeADPK2PWgztdc9lCvAyqjknPaN9woQ&si=SNYxoZMv2iID610o), and more tailored guides for each platform available:

/// details | Windows
     {type: info, open: false}

- Follow along as QX guides you through a [Windows Watcher installation](https://www.youtube.com/watch?time_continue=2&v=bQ2sviHtOQA&embeds_referring_euri=https%3A%2F%2Fwww.therefour.org%2F&embeds_referring_origin=https%3A%2F%2Fwww.therefour.org&source_ve_path=Mjg2NjY&feature=emb_logo)
- [Rosen Bridge Watcher — Windows Setup Guide](https://medium.com/@goatspark/rosen-bridge-watcher-windows-setup-guide-4040815e0a74) (2023)
///
/// details | Mac
     {type: info, open: false}
- [Rosen Watcher with Mac (ErgoTutorials)](https://ergotutorials.com/video/rosen-bridge)
///
/// details | Linux
     {type: info, open: false}
mgpai walks through a Watcher instance in [Linux and Cloud](https://www.youtube.com/watch?time_continue=1&v=1dpfLWdWMLs&embeds_referring_euri=https%3A%2F%2Fwww.therefour.org%2F&embeds_referring_origin=https%3A%2F%2Fwww.therefour.org&source_ve_path=MjM4NTE&feature=emb_title)
///

Below you'll find some frequently asked questions as well as common issues and troubleshooting tips.
////

## Docker Deployment Shape

For a **new** installation, check the [watcher Compose file](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) and [environment template](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/env.template). If you already have a watcher, back up your files and compare them with the template. Do not overwrite an existing `.env` or `config/local.yaml`.

```shell
git clone https://github.com/rosen-bridge/operation.git &&
  cd operation/watcher &&
  (
    umask 077
    printf '%s\n' '/watcher/.env.logger' '/watcher/.env.monitoring' >> ../.git/info/exclude &&
      cp env.template .env &&
      cp env.logger.template .env.logger &&
      cp env.monitoring.template .env.monitoring
  )
```

The [Compose override](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.override.yaml) references `.env.logger` and `.env.monitoring`. Some Compose versions read them even with the profiles off. These copies stay private and the local Git exclusions keep them out of new commits. Leave `COMPOSE_PROFILES` empty for the basic setup.

Stay in `operation/watcher`. Edit `.env` privately. These are file entries, not commands. Replace every placeholder and keep the other template settings you need.

```dotenv
POSTGRES_PASSWORD=REPLACE_WITH_RANDOM_ALPHANUMERIC_PASSWORD
POSTGRES_USER=REPLACE_WITH_DATABASE_USER
POSTGRES_DB=REPLACE_WITH_DATABASE_NAME
POSTGRES_PORT=5432
API_KEY_HASH='REPLACE_WITH_COMPLETE_WATCHER_HASH'
MNEMONIC='REPLACE_WITH_DEDICATED_WATCHER_MNEMONIC'
WATCHER_HOST=127.0.0.1
WATCHER_PORT=3030
```

- Use a new, empty wallet dedicated to the watcher. Back up its mnemonic offline. Never reuse a personal wallet or a collateral wallet. The [operator guide](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#ergo-config-essential-for-all-watchers) warns against loading this mnemonic into a multi-address wallet.
- Follow the [watcher API key instructions](rosen-preq.md#secure-api-key-hash-blake2b). Preserve the single quotes around the entire salted value. Compose can interpret unquoted `$` sequences as variables.
- In the supplied stack, **both `db` and `service` receive `.env`**. Protect the file, backups and Docker access. Never post the file, raw logs or expanded Compose configuration. Keep the dashboard on loopback and use [SSH forwarding](rosen-preq.md#networking) for remote access.
- Keep the database on its internal port, `5432`, unless you have also configured PostgreSQL to listen elsewhere. `WATCHER_PORT` changes the published UI port. The database has no host port in this stack.

The [watcher image](https://github.com/rosen-bridge/watcher/blob/6.4.1/Dockerfile) runs as UID 3000. Give it write access to the logs directory and read access to the configuration. On Linux with the default UID mapping, for a fresh checkout you can use `sudo chown 3000:3000 logs`. With Docker Desktop or user namespaces, check the bind-mount permissions for your setup. Avoid world-writable logs.

## `local.yaml` Essentials

Save the following as `config/local.yaml` for an Ergo watcher. Replace the sample height with a recent integer and the reserved example URL with a node reachable from **inside** the service container. The example assumes the [Docker environment mappings](https://github.com/rosen-bridge/watcher/blob/6.4.1/docker/custom-environment-variables.yaml) above.

```yaml
network: ergo
ergo:
  type: node
  initialHeight: 1234567
  node:
    url: https://ergo-node.example.org
observation:
  confirmation: 9
```

A container's `127.0.0.1` points to the container itself. Use a private, reachable endpoint. If the node runs in the same Docker network, use its [service name and container port](https://docs.docker.com/compose/how-tos/networking/). Keep node administration off the public Internet.

Every watcher needs the Ergo section. For another network, use the relevant [chain settings](#source-and-confirmation-matrix) and its own observation count. For example, a [Bitcoin watcher](bitcoin-watcher.md#example-configuration-for-bitcoin-watcher) needs both `ergo.initialHeight` and `bitcoin.initial.height`. Changing a starting height does not rewind an existing database.

Only after configuring both files, validate the Compose model, start the stack and check its health:

```shell
docker compose config -q &&
  docker compose pull &&
  docker compose up -d &&
  docker compose ps
```

[`config -q`](https://docs.docker.com/reference/cli/docker/compose/config/) checks Compose configuration without printing secrets. It cannot check the watcher's YAML or your endpoints. Check the `db` and `service` health status before opening `http://127.0.0.1:3030`.

## Source and Confirmation Matrix

| Watched network | Source options | Recommended confirmations in source docs |
| --- | --- | --- |
| Ergo | `node` or `explorer` | `9` |
| Cardano | `koios`, `ogmios` or [`blockfrost`](https://github.com/rosen-bridge/watcher/blob/6.4.1/src/config/config.ts#L390-L432) | `25` |
| Bitcoin | `rpc` or `esplora` | `1` |
| Ethereum | `rpc` | `20` |
| Binance | `rpc` | `300` |
| Doge | `rpc` list | `10` |
| Bitcoin Runes | Bitcoin source plus `unisat` or `ordiscan` | `1` |
| Handshake | `rpc` | `2` |
| Firo | `electrumx` (recommended) or `rpc` | `8` |

For Firo, current source docs recommend ElectrumX because direct JSON-RPC support may be removed. The default ElectrumX port is `50002`; `reconnectDelay` is optional. RPC credentials can be supplied through `FIRO_RPC_USERNAME` and `FIRO_RPC_PASSWORD`. A Firo watcher uses `network: firo`, a recent `firo.initial.height`, and still includes the shared Ergo node, mnemonic, and initial-height settings.

If using an Ergo node as a source, enable `ergo.node.extraIndex = true`. The watcher can still run without it, but watcher health fields such as WID and asset health can fail to update correctly.

For Cardano Ogmios, source docs require encoded transaction data in `cbor` form for raw observation storage. Run Ogmios with `--include-cbor` or `--include-transaction-cbor`, or disable raw-data storage:

```yaml
observation:
  storeRawData: false
```

## July 2026 Cardano scanner update

[Watcher service 6.2.2](https://github.com/rosen-bridge/watcher/releases/tag/6.2.2) introduced the Cardano scanner fix. Use a supported release that includes the fix. Rosen's release notes report that guards rejected 84 invalid Cardano events during an unsuccessful July 21 attack. That release added final transaction-result checks to the Koios and Ogmios scanners so failed on-chain transactions are ignored, and included a rescan of affected blocks to redeem related commitments where possible.

Review the [upgrade procedure](#working-with-docker) before changing images.

## Monitoring Agents

The watcher Compose override includes optional monitoring agents:

- `COMPOSE_PROFILES=logger` starts Alloy to ship JSON file logs to Loki.
- `COMPOSE_PROFILES=monitoring` starts Prometheus Agent, Node Exporter, and cAdvisor for host and container metrics.
- `COMPOSE_PROFILES=logger,monitoring` enables both profiles.

For same-host monitoring, set `IS_SAME_HOST=true` and deploy the observability stack first so the external networks exist. For a remote stack, set `IS_SAME_HOST=false`. Configure the following files before enabling a profile.

| File | Settings |
| --- | --- |
| `.env` | Set `COMPOSE_PROFILES` and `IS_SAME_HOST` here. For remote logging set `LOKI_URL` here too. The Compose override sets the URL from the project environment and overrides the value in the logger file. |
| `.env.logger` | Use `LOKI_USERNAME` and `LOKI_PASSWORD` if required. |
| `.env.monitoring` | Set `PROMETHEUS_URL` for remote write, `PROMETHEUS_LABEL_HOST` and any required credentials. |

Use HTTPS for remote credentials. For Alloy, enable [JSON file logging](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#monitoring-agents-configuration) with `createSymlink: true` and verify that `logs/current.log` is readable through the mount.

!!! warning "Review host access before enabling metrics"
    The `monitoring` profile mounts the host filesystem read-only and `/var/run` read-write into cAdvisor. Review these mounts and the host PID namespace used by Node Exporter before enabling it.

For the supplied agent configuration files, allow the container users to read the templates and execute the entrypoint. Keep credentials in the private environment files outside these directories.

```shell
chmod a+rx ./alloy ./prometheus-agent ./prometheus-agent/entrypoint.sh
chmod a+r ./alloy/config.alloy ./prometheus-agent/prometheus-agent.yaml.template
```

## Watcher FAQs

### Operational

/// details | Role and Rewards
     {type: question, open: false}
Watchers are essential for accurate reporting and receive 70% of transaction fees as rewards for successful and accurate reporting. (while 30% goes to the guard set). 25% of the emission is also reserved for *'Event-Based Emission (Rewards)'*
///

/// details | Who can become a Watcher?
     {type: question, open: false}
Anyone. You can actively contribute to the expansion and security audit of the Rosen Bridge by becoming a Watcher. Watchers receive rewards for accurate reporting.

- Configure and run the Watcher app for your desired network (In progress, so stay tuned!).
- Top it off with enough RSN and ERG.
- Put in collateral and receive reporting permits.
- Enjoy reporting and getting rewards.
///

/// details | Is there a limit on the number of watchers?
     {type: question, open: false}
77 is the one repo's capacity and cannot be changed, but we'll open other repos. So technically, we can have any number of repos that each has 77 watchers. However, in long run I assume one or two repos is sufficient for each network.

A minimum of 60%+1 of the total number of watchers is required to trigger an event, adjustable by the guard set.
///

/// details | Can I run multiple watchers?
     {type: question, open: false}
Yes, but it incurs financial considerations to prevent abuse. Each instance needs a unique folder and WATCHER_PORT.
///

### Collateral, Permits and Reporting

/// details | Collateral Requirements
     {type: question, open: false}
Each instance requires 800 ERG and 30,000 RSN as collateral. This collateral is fully redeemable and the amount is adjustable.
///

/// details | How do I redeem my collateral?
     {type: question, open: false}
You can redeem it after redeeming your last permit token, but if you have unsettled reports, you must wait until those permits are returned.
///

/// details | Permit Acquisition
     {type: question, open: false}
To report, watchers must acquire permits, costing an additional 3,000 RSN. Multiple permits are necessary for reporting concurrent events, and permits can be seized if reports are found fraudulent.
///

/// details | Reporting Process
     {type: question, open: false}

- Watchers report deposit events as part of a collective effort.
- A consensus among watchers on an event triggers a final report and guard intervention.
- Guards take necessary actions based on these reports.
- Watchers involved in successful cross-chain settlements are rewarded.
///

/// details | What if my report is successful?
     {type: question, open: false}
You'll receive rewards and your staked amount will be returned.
///

/// details | What if my report is incorrect and uncorroborated?
     {type: question, open: false}
You'll get a refund of your stake without any additional penalties.
///

/// details | What are the consequences of collusion and fraud in reporting?
     {type: question, open: false}
Colluding watchers will lose the amount they staked.
///

/// details | Are permits spent or staked for reporting?
     {type: question, open: false}
Permits are staked, not spent, and can be managed through your dashboard.
///

/// details | Can I adjust my permits?
     {type: question, open: false}
Yes, you can increase or decrease your permits at any time and redeem them when leaving.
///

/// details | How many permits are needed for concurrent reporting?
     {type: question, open: false}
The number depends on bridge activity, with about 160 needed to report one transaction per minute.
///

/// details | Do I still need RSN on Ergo to be a watcher on another chain?
     {type: question, open: false}
Yes, all permit operations are conducted on the Ergo platform, and Rosen's logic is Ergo-based.
///

## Operational

/// details | Do I need to do anything after setup?
     {type: question, open: false}
You don't need to manually watch and approve transactions, the software will handle everything automatically, you just need to ensure the watcher keeps running.

1. Observe an event and wait a bit.
2. Create a commitment using report permits.
3. Aggregate all participating watchers commitment (into something called event trigger).
4. Wait for guards stuff, especially target chain tx and reward tx submission.
5. Get rewards.
///

/// details | Interacting with a headless server
     {type: info, open: false}

To interact with a headless server, you can use SSH (Secure Shell) to establish a secure connection. You can also forward ports to access specific services on the server. In the example below, we are using SSH to forward the local port 3030 to port 3030 on the server. This allows us to access a service running on port 3030 of the server as if it was running on our local machine.

```bash
ssh -N -L 127.0.0.1:3030:127.0.0.1:3030 user@watcher-server
```

In this command:

- `ssh` is the command to start the SSH client program.
- `-N` skips the remote shell. `-L 127.0.0.1:3030:127.0.0.1:3030` specifies that the local port 3030 should be forwarded to port 3030 on the server. `127.0.0.1` is the loopback IP address, which refers to the server itself in this context.
- `user@watcher-server` specifies the username and the server to connect to. Replace `user` with your actual username and `watcher-server` with the actual hostname or IP address of your server.
///

/// details | Security Considerations
    {type: warning, open: false}

- Keep your watcher machine and Docker installation updated with the latest security patches.
- Do not reuse your watcher's RPC password anywhere else.
- Secure your machine's SSH login with a strong password and/or public key authentication.
- Consider running the watcher in a dedicated VM or container for isolation.
- Regularly monitor your watcher's logs and web UI for any signs of issues.
- Keep your collateral wallet secure, as the wallet owner has control over unstaking collateral.
///

/// details | Monitoring and Alerting
    {type: info, open: false}
Monitor the watcher from a trusted host. Check service health, scanner progress and the chain tip. Send alerts on downtime or a stalled scanner. Keep the dashboard private and exclude credentials and raw logs from alerts.
///

/// details | Using a Config File for Environment Variables
    {type: info, open: false}
Use the [upstream template](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/env.template) and [shared setup](#docker-deployment-shape). The stack runs separate `service` and PostgreSQL `db` containers. Leave their images in place. Set `network` in `config/local.yaml` and `WATCHER_PORT` in `.env`. The legacy SQLite `DATABASE_URL`, `CURRENT_NETWORK` and `HTTP_PORT` example does not configure this stack.
///

## Troubleshooting

### UI Errors

/// details | scanner is out of sync
     {type: danger, open: false}

Compare the scanner height with its source over several polling intervals. Check connectivity and service logs. A slow catch-up alone is not a reason to delete persistent data. If a fresh scan is necessary, first [back up and verify the database](backups.md#rosen-postgresql-backups) and preserve the original installation.
///

/// details | Permit Health Broken
     {type: danger, open: false}

Check the number of permits available for commitments. [Watcher 6.4.1 defaults](https://github.com/rosen-bridge/watcher/blob/6.4.1/config/default.yaml#L162-L178) set `healthCheck.permit.warnCommitmentCount` to `4` and `criticalCommitmentCount` to `0`. Changing an alert threshold does not replenish permits.
///
/// details | watcher-db-1 is unhealthy
     {type: danger, open: false}
> dependency failed to start: container watcher-db-1 is unhealthy

From the correct watcher directory, check `docker compose ps` and `docker compose logs --tail=100 db` privately. Verify the PostgreSQL settings in `.env`, disk space, storage permissions and the database image version. The [database health check](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml#L3-L17) uses `pg_isready`. Changing the chain height cannot fix it.
///

/// details | Lock, Unlock 500 Error
     {type: danger, open: false}

Check the private service logs for the underlying error before retrying. If the error concerns a minimum box value, compare your overrides with [the release defaults](https://github.com/rosen-bridge/watcher/blob/6.4.1/config/default.yaml#L106-L119). Version 6.4.1 already sets `ergo.minBoxValue` to `'2000000'` nanoERG.
///

/// details | Scanner error after a rollback
     {type: danger, open: false}
Check source synchronization and the watcher release notes. Preserve the database, record the affected height and share only redacted diagnostics with maintainers.
///

/// details | The requested image's platform (linux/amd64) does not match the detected host platform
     {type: danger, open: false}
Incompatiblility with certain ARM chips in Rasberry Pi's and (ARM mac mini m1 Asahi linux: see [this PR](https://github.com/rosen-bridge/operation/issues/6))
///

### Working with docker

/// details | Checking logs
     {type: info, open: false}

```bash
docker compose logs
```

///

/// details | Updating your watcher
     {type: info, open: false}

Back up configuration and [PostgreSQL](backups.md#rosen-postgresql-backups). Review the target release and any migrations. Check image pins in `.env`. For a compatible image update:

```bash
docker compose config -q && docker compose pull && docker compose up -d
docker compose ps
```

///

/// details | Restarting your watcher
     {type: info, open: false}
For a process restart with unchanged settings, use `docker compose restart service`. [Restart does not apply changed environment variables](https://docs.docker.com/reference/cli/docker/compose/restart/). Use `docker compose up -d` after changing `.env`. Restart the service after changing the contents of its mounted `config/local.yaml`.
///

/// details | no configuration files provided: not found
     {type: danger, open: false}

Check you're in the correct directory. You should be executing `docker compose` commands from within the `operation/watcher` folder
///

/// details | Dumping databases
     {type: info, open: false}
Follow [Rosen PostgreSQL backups](backups.md#rosen-postgresql-backups) with `db` running. Removing `watcher_postgres-data` deletes the volume and produces no dump.
///

/// details | Clearing volumes or rebuilding
     {type: danger, open: false}
The [Compose project](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) stores PostgreSQL and Nginx logs in named volumes. Removing them destroys persistent data. Keep verified backups and use an isolated replacement for a planned migration. A routine restart or update does not need volume removal. Do not run a second active watcher with the same wallet.
///
