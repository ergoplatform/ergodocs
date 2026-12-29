---
tags:
  - Rosen Bridge
  - Bridge
  - Cross-Chain
  - Interoperability
  - dApp
  - dApp-Beta
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: rosen-bridge/watcher
    branch: master
    release_watch: true
    paths:
      - README.md
  - repo: rosen-bridge/guard-service
    branch: master
    release_watch: true
    paths:
      - README.md
  - repo: rosen-bridge/ui
    branch: master
    release_watch: true
    paths:
      - README.md
  - repo: rosen-bridge/rosen-sdk
    branch: dev
    paths:
      - README.md
  - repo: rosen-bridge/rosenet
    branch: dev
    paths:
      - README.md
  - repo: rosen-bridge/sign-protocols
    branch: dev
    paths:
      - README.md
  - repo: rosen-bridge/cleanup-service
    branch: dev
    paths:
      - README.md
  - repo: rosen-bridge/network-client
    branch: dev
    paths:
      - README.md
  - repo: SavonarolaLabs/rosen-ui
    branch: main
    paths:
      - src/routes
      - src/lib
source_of_truth:
  - https://github.com/rosen-bridge/guard-service/releases/tag/13.0.0
  - https://github.com/rosen-bridge/guard-service/releases/tag/13.0.1
  - https://github.com/rosen-bridge/guard-service/releases/tag/13.0.2
  - https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.7
  - https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.7
  - https://github.com/rosen-bridge/ui/releases/tag/rosen-service-5.2.0
  - https://rosen.tech
  - https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.0
  - https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.0
  - https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.1
  - https://github.com/rosen-bridge/watcher/releases/tag/6.3.2
  - https://github.com/rosen-bridge/guard-service/releases/tag/11.0.0
  - https://github.com/rosen-bridge/guard-service/releases/tag/11.0.1
  - https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.1
  - https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.1
  - https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.2
  - https://github.com/rosen-bridge/watcher/releases/tag/6.3.1
  - https://github.com/rosen-bridge/watcher/releases/tag/6.3.0
  - https://github.com/rosen-bridge/watcher/releases/tag/6.2.2
  - https://github.com/rosen-bridge/guard-service/releases/tag/10.0.1
  - https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.4.2
  - https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.4.2
  - https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.4.1
  - https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.4.1
  - https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.0
  - https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.3.7
  - https://github.com/rosen-bridge/rosen-sdk
  - https://github.com/rosen-bridge/rosenet
  - https://github.com/rosen-bridge/sign-protocols
  - https://github.com/rosen-bridge/rosen-chains
  - https://github.com/rosen-bridge/rosen-chains/tree/153-runes-network
  - https://github.com/rosen-bridge/ui/tree/runes-network
  - https://github.com/rosen-bridge/ui/tree/runes-rename
  - https://github.com/rosen-bridge/ui/tree/runes-wallet
  - https://github.com/rosen-bridge/cleanup-service
  - https://github.com/rosen-bridge/network-client
  - https://github.com/SavonarolaLabs/rosen-ui
---
# Rosen Bridge

[Rosen Bridge](https://rosen.tech) is an open-source cross-chain bridge centered on Ergo. It lets users move supported assets between Ergo and other chains while keeping bridge consensus and auditability on Ergo.
/// details | Check your route before sending
     {type: tip, open: true}
Choose the source chain and then the target chain in the [Rosen app](https://app.rosen.tech/). The token list depends on the [selected route](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L54-L60). Check any warning banner before sending. If you already sent a transfer, [track it by its source transaction ID](events-and-status.md).
///

## Project Profile

| Field | Details |
| --- | --- |
| Status | Check the [bridge app](https://app.rosen.tech/) for route availability and the [Events page](https://app.rosen.tech/events) for individual transfers. |
| Category | Cross-chain bridge, infrastructure, interoperability. |
| Links | [Website](https://rosen.tech), [GitHub organization](https://github.com/rosen-bridge), [Telegram](https://t.me/rosenbridge_erg). |
| Source | Rosen watcher, guard-service, UI/service, SDK, and supporting package repositories listed in page metadata. |
| Caveats | Bridge operations depend on watcher/guard infrastructure, chain-specific confirmation rules, fees, and supported-token configuration. |

## Start Here

| Goal | Page |
| --- | --- |
| Understand the trust model | [Concepts & Assumptions](concepts-assumptions.md) |
| Follow a transfer flow | [Token Transfer Flows](token-transfer-flows.md) |
| Debug a user issue | [Troubleshooting](rosen-troubleshooting.md) |
| Understand fees | [Fees & Dust](fees-and-dust.md) |
| Integrate a new chain | [New Chain Integration](new-chain-integration.md) |
| Run bridge infrastructure | [Watcher operations](watcher.md) and [Guard operations](guard.md) |

## Welcome to RosenBridge

RosenBridge connects Cardano and Ergo with Ethereum, EVM chains, and beyond. The bridge enables secure, efficient, and user‑friendly cross‑chain transfers by keeping consensus and auditability on Ergo, while external chains rely only on multisig or threshold signatures controlled by Guards.

/// details | Video introduction
     {type: info, open: false}
Please see [this video](https://www.youtube.com/watch?v=Xsiy-yPJQ6w) for a visual introduction.
///

## Recent updates

- [Guard service 13.0.2](https://github.com/rosen-bridge/guard-service/releases/tag/13.0.2) adds HTTP timeouts and updates the last check height when a sent transaction is missing but still valid.
- [Guard service 13.0.0](https://github.com/rosen-bridge/guard-service/releases/tag/13.0.0) derives cold-storage thresholds from the minimum bridge fee and fixes approval checks between guards running different minor or patch protocol versions. Follow the [guard configuration changes](guard.md) before upgrading. [13.0.1](https://github.com/rosen-bridge/guard-service/releases/tag/13.0.1) updates chain dependencies.
- The [watcher app](https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.7) and [guard app](https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.7) 4.5.7 update their shared UI kit to 6.3.3. The backend has separate versions. [rosen-service 5.2.0](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-5.2.0) refreshes the event list at startup and when its source tables change. It stores wrapped-token supply in the database instead of Redis.
- [Watcher 6.4.1](https://github.com/rosen-bridge/watcher/releases/tag/6.4.1) and [guard service 12.0.1](https://github.com/rosen-bridge/guard-service/releases/tag/12.0.1) correct Handshake lock address detection. Use the [Handshake configuration](watcher.md#handshake-watchers) for watchers observing that chain.
- [rosen-service 5.1.1](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-5.1.1) skips invalid EIP-7702 authorization tuples so a malformed entry no longer prevents the entire block from loading. [Watcher app](https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.5) and [guard app 4.5.5](https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.5) update Next.js to 16.4.6.
- [rosen-service 5.0.0](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-5.0.0) changes service lifecycle and configuration: service-manager startup, an on-chain TokenMap with Redis caching, per-chain activation/endpoints and cleanup, and per-extractor initialization controls. [5.1.0](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-5.1.0) adds Handshake integration. Reconcile configuration before upgrading across the major version.
- [Watcher](https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.3) and [guard app 4.5.3](https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.3) change Next.js/static-export and Nginx setup, validate environment variables, make `API_BASE_URL` optional, and remove Tauri desktop support. Their 4.5.4 releases update dependencies.
- [Watcher 6.4.0](https://github.com/rosen-bridge/watcher/releases/tag/6.4.0) integrates the Handshake watcher, adds Firo ElectrumX TLS selection, optional permit/commitment initial synchronization with bounded parallel requests, and configurable old-block cleanup. [Guard service 12.0.0](https://github.com/rosen-bridge/guard-service/releases/tag/12.0.0) integrates Handshake, adds commitment initialization and matching cleanup/TLS controls, and hardens event synchronization and cross-network response checks. These releases establish component support, not by themselves a live public bridge route.
- [Guard service 11.0.2](https://github.com/rosen-bridge/guard-service/releases/tag/11.0.2) fixes nonce reuse in the Ergo multisig package and removes `maxPriorityFeePerGas` verification from EVM transaction-fee validation.
- [Watcher 6.3.2](https://github.com/rosen-bridge/watcher/releases/tag/6.3.2) changes the RSN token configuration for Binance, Ethereum, and Cardano and fixes forked-transaction validation. [rosen-service 4.4.2](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.2) applies the same RSN token configuration change; [rosen-service 4.4.1](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.1) removed the redundant Bitcoin Runes `initialHeight` setting.
- [Guard service 11.0.0](https://github.com/rosen-bridge/guard-service/releases/tag/11.0.0) gives `TxAgreement`, `EventReprocess`, and `EventSynchronization` explicit protocol versions, makes guards sign and verify the hash of the serialized payment transaction they independently hold, and moves trust-key validation to the `Api-Key` header on P2P and TSS callback routes. [11.0.1](https://github.com/rosen-bridge/guard-service/releases/tag/11.0.1) updates the associated communication, detection, multisig, and TSS dependencies.
- [Watcher app 4.5.1](https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.5.1) and [guard app 4.5.1](https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.5.1) update shared UI dependencies. Follow the upstream release notes when upgrading bridge operators, especially where guard protocol and authentication behavior changed.
- `Jul 21` to `Jul 24`: Rosen reported that guards rejected 84 invalid Cardano events from an unsuccessful attack. [Watcher 6.2.2](https://github.com/rosen-bridge/watcher/releases/tag/6.2.2) and [rosen-service 4.3.7](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.3.7) now verify final Cardano transaction results in Koios and Ogmios data so failed transactions are ignored.
- [Guard service 10.0.0](https://github.com/rosen-bridge/guard-service/releases/tag/10.0.0) integrated Firo, public event-status reporting, rejected-event storage, API rate limits, and scanner/API changes. [10.0.1](https://github.com/rosen-bridge/guard-service/releases/tag/10.0.1) followed with a Firo ElectrumX dependency fix. Released component support does not by itself prove that every Firo route or asset is enabled in the public bridge app.
- `Feb 11` to `Apr 22`: Firo and Handshake integrations moved through watcher, guard-service, and rosen-service updates.
- [Watcher 6.3.0](https://github.com/rosen-bridge/watcher/releases/tag/6.3.0) integrated Firo, added file-logger options, and updated observation extractors; Rosen asked all watcher operators, not only Firo operators, to update. [6.3.1](https://github.com/rosen-bridge/watcher/releases/tag/6.3.1) fixed YAML/YML node-config parsing.
- Guard and watcher apps have moved through [guard-app-4.4.2](https://github.com/rosen-bridge/ui/releases/tag/guard-app-4.4.2) and [watcher-app-4.4.2](https://github.com/rosen-bridge/ui/releases/tag/watcher-app-4.4.2). These `4.4.2` releases only update the shared UI-kit dependency; the `4.4.1` releases contain the user-facing manual-transaction and protected-action fixes.
- [rosen-service 4.4.0](https://github.com/rosen-bridge/ui/releases/tag/rosen-service-4.4.0) integrated Firo and added file-logger options.
- Rosen shared packages also moved through [rosen-sdk](https://github.com/rosen-bridge/rosen-sdk), [rosenet](https://github.com/rosen-bridge/rosenet), and [sign-protocols](https://github.com/rosen-bridge/sign-protocols) updates. The older [rosen-chains](https://github.com/rosen-bridge/rosen-chains) package repository is archived; chain packages moved into guard-service.
- [Scanner](https://github.com/rosen-bridge/scanner) tracks network blocks. The [address extractor](https://github.com/rosen-bridge/scanner/tree/dev/packages/address-extractor) follows boxes at a selected address, while the [watcher data extractor](https://github.com/rosen-bridge/scanner/tree/dev/packages/watcher-data-extractor) tracks watcher records such as permits and commitments.
- [network-client](https://github.com/rosen-bridge/network-client) is the Rosen client-library monorepo used by `@rosen-clients/*` packages.
- [cleanup-service](https://github.com/rosen-bridge/cleanup-service) is Rosen infrastructure for cleanup flows such as fraud and slash transactions.
- [SavonarolaLabs/rosen-ui](https://github.com/SavonarolaLabs/rosen-ui) is a small Svelte-based Rosen UI/widget prototype. Treat it as community interface reference, separate from the maintained Rosen UI/service repository.
- `Apr 22`: Rosen stats work added TVL, volume, locked-assets, and user-count metrics, while the app also picked up React 19, Sentry, and live-data improvements.
- The new rosen-service also added Bitcoin Runes support.
- `Jun 3`: Firo work moved from RPC toward ElectrumX across scanner, guard-service, health-check, utilities, and UI paths. Firo reached released guard-service support in July; public route availability still depends on bridge configuration and the app's asset list. Handshake component support is now released, but public route availability still requires separate bridge configuration and asset-list confirmation; Base remains expansion work under review.
- `Aug 27` 2025: Rosen test updates reported guard-service testing over Rosenet, testing of a new Ergo multisig package integrated into guard-service, and ongoing BalanceHandler / watcher-node upgrade work. The same update said Bitcoin Runes UI work was split across network, rename, and wallet branches, with `rosen-chains` support relying on Bitcoin JSON-RPC and Unisat APIs.

## Integration Proposals

A design, local round trip, or open implementation PR does not establish a supported live bridge route. Current research includes:

| Chain | Published scope and remaining gates |
| --- | --- |
| [Bitcoin Cash](https://github.com/rosen-bridge/guard-service/pull/29) | Native BCH Guard processing and coordinated scanner/watcher/UI candidates; accepted producer releases, ordinary consumer installation/startup and deployment remain to be established. |
| [Zcash](https://github.com/rosen-bridge/guard-service/pull/22) | Transparent settlement proposal; experimental Orchard code in submitted sources is outside that release scope. Design acceptance and source corrections remain pending. |
| [Monero](https://github.com/rosen-bridge/docs/pull/1) | Output-specific agreement and signing review, with scoped local round-trip evidence; production qualification and upstream acceptance remain open. See [Monero research](bringing-monero.md). |
| [Solana](https://github.com/a-shannon/rosen-solana-proposal) | SOL and allowlisted original SPL-token design and fork candidates; protocol/configuration decisions, released dependencies and a complete operational round trip remain open. |
| [Avalanche C-Chain](https://github.com/a-shannon/operation/blob/a-shannon/avalanche-rcs-20261006/docs/avalanche-rcs-integration.md) | AVAX and mapped ERC20 candidates with scoped local tests. Deployment is disabled; private dependency overlays and synthetic transport do not qualify a deployed bridge. |

Use the configured bridge application's supported asset list for transfers. These proposals do not expand it.

## Why RosenBridge

- Decentralized security: Guard‑based m‑of‑n/threshold signatures with independent validation by each Guard.
- User‑friendly: Intuitive UI to initiate cross‑chain transfers with clear fee visibility.
- Broad compatibility: Initially Cardano, Ergo, and Ethereum/EVMs; extensible to new chains supporting multisig/threshold signing.
- Community‑driven: Open source with community feedback and contributions welcomed.

## Explore RosenBridge

- [Concepts & security model](concepts-assumptions.md)
- [How transfers work end‑to‑end](token-transfer-flows.md)
- [Fees and dust collection on Ergo](fees-and-dust.md)
- [Add a new chain](new-chain-integration.md)
- [Benefits at a glance](benefits.md)
- [Events & status](events-and-status.md)
- [Security model details](security-model.md)
- [Troubleshooting guide](rosen-troubleshooting.md)
- [Glossary](rosen-glossary.md)
- [Monero PoC design](bringing-monero.md)
- Roles:
  - [Guards](rosen-guard.md)
  - [Watchers](watcher.md)
- [Tokenomics (RSN)](rosen-tokenomics.md)

/// details | References
     {type: tip, open: false}
- Contracts: https://docs.rosen.tech/rosen/readme-1/rosen/contracts/contract
- Guard: Keygen (Docker): https://docs.rosen.tech/rosen/readme-1/guard/keygen-docker
- Guard: Production Setup: https://docs.rosen.tech/rosen/readme-1/guard/setup
- Watcher: Deploy (Docker): https://docs.rosen.tech/rosen/readme-1/watcher/deploy-docker
///

## Key Features

Rosen Bridge is an [open-source](https://github.com/rosen-bridge) protocol, primarily focused on Ergo, that allows users to seamlessly transfer coins and tokens between Ergo and any other compatible blockchain. The compatibility of the other blockchain, referred to as chainX, is determined by its support for multi-signature transactions or threshold signatures.

One of the unique aspects of this bridge is that it eliminates the need for deploying and using smart contracts on the other chains. This is because consensus on any action is achieved on the Ergo platform by a group of entities known as [Guards](rosen-guard.md). These Guards generate a signed transaction (either for Ergo or chainX) which can then be broadcasted to the other chain by any party, including the Guards themselves.

- **Architecture**: The architecture of the bridge comprises of Watchers and Guards. [Watchers](watcher.md) are responsible for monitoring blockchain activities and reporting them to Guards. The Guards process these events and execute actions, thereby ensuring a high level of security and functionality.
- **Smart Contract Reduction**: The Ergo-centric logic of Rosen Bridge significantly reduces the need for smart contracts on the chains it bridges.
- **RSN Token**: The Rosen Token (RSN) plays a crucial role in the operation of the bridge. It serves as a mechanism for sybil resistance, a system for fee distribution, and a means to access the services of the bridge. (See the [Tokenomics](rosen-tokenomics.md) section)
- **Scalability and User Safety**: The design of Rosen Bridge allows for the addition of new chains through independent modules. It also prioritizes the success of user transactions by waiting for a sufficient number of confirmations.

## Rosen Bridge Operations and Features

/// details | What is the bridge fee structure?
     {type: info, open: false}
Check the quote in the [Rosen app](https://app.rosen.tech/). The **Bridge Fee** is the greater of a minimum and a percentage. The **Transaction Fee** covers the destination payment. Both reduce the amount received. Your wallet also pays the source chain's network fee. See [Rosen's fee calculation](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L401-L442).
///

/// details | Why is the fee so high?
     {type: info, open: false}
The bridge fee supports Watchers, Guards and the bridge. A fixed minimum can make the fee a large share of a small transfer. Check the amount you would receive before confirming.
///

/// details | Is there a maximum amount for a single transaction on Rosen Bridge?
     {type: info, open: false}
Rosen's [FAQ](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L68-L70) lists no fixed maximum. Allow for fees and check the app's current limits. Large transfers can take longer if funds must move from offline storage.
///

/// details | How is ADA managed within the system for transactions to Cardano?
     {type: info, open: false}
Network fees in the transaction token on Ergo are sent to a dedicated address for covering network fees on different chains. Currently, the Rosen team manually manages this, with plans for future automation.

///

/// details | How can a project add new token options to the bridge?
     {type: info, open: false}
Projects pay a listing fee to the Rosen Fund, with potential discounts for open-source projects. This involves minting wrapped tokens and updating the token map. Fees are distributed to watchers and guards.
///

/// details | How do I check a proposed integration?
     {type: info, open: false}
See [integration proposals](#integration-proposals) for work under review. A code change alone does not mean the app offers transfers.
///

/// details | Who works on the bridge?
     {type: info, open: false}

See the [team overview](rosen-team.md) and [Rosen repositories](https://github.com/rosen-bridge) for contributors and project roles.
///
