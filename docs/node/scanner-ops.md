---
tags:
  - Deploy
  - Scanner
  - Indexing
  - Node API
owner: docs
last_reviewed: 2026-10-21
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/api/openapi.yaml
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
---

# Scanner Operations

Node scans are useful for lightweight event tracking when you do not need a full custom indexer.

## When Scans Fit

- track boxes created after scan registration
- monitor one contract template or address pattern
- avoid separate database/indexer for small services
- use wallet/scanner API as operational glue

## When Scans Do Not Fit

- backfilling new rules without rebuilding the wallet registry
- complex joins across addresses, tokens, and registers
- analytics workloads
- high-volume public queries

Use [Indexed Node API](indexed-node.md), [Explorer Stack](explorer-stack.md), or [Custom Indexer](custom-indexer.md) for those cases.

## Core Routes

- `POST /scan/register`
- `POST /scan/deregister`
- `GET /scan/listAll`
- `GET /scan/unspentBoxes/{scanId}`
- `GET /scan/spentBoxes/{scanId}`
- `POST /scan/stopTracking`
- `POST /scan/p2sRule`
- `POST /scan/addBox`
- `GET /wallet/transactionsByScanId/{scanId}`

Use the `scanId` returned by registration. For [manual updates](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/ScanApiRoute.scala#L87-L99), `POST /scan/addBox` takes a complete `box` and a `scanIds` array. It returns the box ID. `POST /scan/stopTracking` takes a single `scanId` and `boxId` in the JSON body. See the [scan examples](eip1.md) for wallet interaction settings.

## Operator Notes

In v6.0.8, the [spent and unspent box routes](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/ScanApiRoute.scala#L66-L85) return one page at a time. They use the [wallet's pagination settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiOperations.scala#L21-L45). For example, request `?offset=0&limit=500`, then `?offset=500&limit=500` if the first page is full. The maximum page size is 2500. If results can change during a scan, reconcile by box ID.

Registration alone does not search earlier blocks. In node v6.0.8, `POST /wallet/rescan` [rebuilds the wallet registry](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala#L416-L425) and reapplies [registered rules](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/WalletScanLogic.scala#L190-L198) from the requested height. This affects the whole wallet. Starting too late can omit earlier funds from the rebuilt balance. The node [skips missing full blocks](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletActor.scala#L235-L257), including blocks discarded by pruning. Check your backup and available history before a rescan.

- Register scans before expected events occur.
- Store scan IDs in service config.
- Back up node wallet/scanner state if service depends on it.
- Monitor scan results after node upgrades or rescans.
- Do not expose scan-management routes publicly.
