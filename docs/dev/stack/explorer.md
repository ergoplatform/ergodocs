# Explorers

## Overview

The Ergo Explorer is a tool that serves as an interface with the Ergo blockchain. It helps users explore and monitor the activities happening on the Ergo blockchain.

## Recent updates

- The explorer backend was updated to Sigma 6.0.x, with versioned serializers, DEX API removal, and a fallback path for unparsable ErgoTrees.
- If Rust parsing fails, the indexer tries `sigmastate-js` before giving up, which keeps older or irregular trees readable.
- Frontend i18n work also moved forward in [PR #198](https://github.com/ergoplatform/explorer-frontend/pull/198).
- Testnet explorer work includes [andrehafner/p2p-explorer-TESTNET](https://github.com/andrehafner/p2p-explorer-TESTNET), a testnet-oriented explorer clone used during the `testnet.ergoplatform.com` infrastructure move.

The backend changes keep the explorer syncing when it encounters old or unusual ErgoTree templates. The fallback path hashes raw bytes instead of crashing, and custom indexer support was added for unparsable trees.

The DEX-related API removal reflects a split between general explorer indexing and DEX-specific services. DEX consumers should use current DEX/Sigmaspace APIs rather than relying on removed explorer endpoints.

Operator note: during the November 2025 infrastructure incident, API, GraphQL, and explorer traffic were temporarily redirected toward the p2p explorer pool. Heavy `/boxes/unspent/byErgoTree/...` calls were the fragile path. Public API operators should treat explorer failover as a capacity and query-shape problem, not only a DNS/redirect problem.

There are several public explorer available:

- [explorer.ergoplatform.com](https://explorer.ergoplatform.com/)
- [ergexplorer.com](https://ergexplorer.com/)
- [sigmaspace.io](https://sigmaspace.io/)
- [ErgoScan](https://ergoscan.me/) — explorer covering blocks, transactions, addresses, tokens, NFTs, mempool, DeFi protocols, oracle pools, the Rosen bridge, and storage rent, with statistics charts (CSV download). Its [public API](https://api.ergoscan.me/docs) is compatible with the Ergo Explorer API (`/api/v1` and `/api/v0`), and [node.ergoscan.me](https://node.ergoscan.me/swagger) is a public node with indexed `/blockchain/...` routes ([limits](https://api.ergoscan.me/docs#limits)).

## Kadia Explorer

[Kadia Explorer](https://github.com/arkadianet/kadia-explorer) is a standalone Rust indexer/JSON API with a SvelteKit interface and its own embedded redb database. It synchronizes through an Ergo node's REST API without requiring the Rust node's extra index. Its source covers boxes, transactions, addresses, tokens, script templates and storage rent, plus mempool/application investigation tools. Explorer interpretation is a separate layer from consensus validation; verify raw box/transaction data when checking a contract or transfer.

## Toolkits

- [Ergo Nix Toolkit](https://github.com/ergoplatform/ergo-nix) provides Nix derivations for packages and services on Ergo.
- [Ergo Bootstrap](https://github.com/ergoplatform/ergo-bootstrap), built on top of ergo-nix, will help you to quickly deploy an Ergo blockchain cluster with a handful of useful tools you might need to start developing your dApps.
- [ergo-setup](https://github.com/abchrisxyz/ergo-setup) is a Docker based Ergo setup (Node, Explorer & GraphQL). Somewhat similar to Ergo Bootstrap except it offers much less options and is not NixOS-based.

## uExplorer

- [uExplorer](https://github.com/pragmaxim/ergo-uexplorer/) is a supplementary, lightweight Ergo explorer with CassandraDB backend :

For production workloads, prefer the maintained [Explorer API](https://api.ergoplatform.com/api/v1/docs/) or run an [indexed node](indexed-node.md) instead of depending on an unmaintained public mirror.
