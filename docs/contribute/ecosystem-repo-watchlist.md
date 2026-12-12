---
title: Ecosystem Repo Watchlist
description: Broad Source Watch coverage for Ergo ecosystem repositories that do not always have dedicated documentation pages.
tags:
  - documentation
  - automation
  - source-watch
owner: docs
last_reviewed: 2026-09-07
repo_inventory_note: Broad maintainer inventory derived from ecosystem repo lists. These entries are not active Source Watch refs.
---

# Ecosystem Repo Watchlist

This page records broad ecosystem repository coverage for maintainer reference. These entries are not active Source Watch refs unless they also appear in dedicated page metadata.

Dedicated docs pages should use their own `source_repos` entries with narrow watched paths when upstream changes should trigger review. This page is a reference list for long-tail ecosystem repos, not a scan target.

## Scope

- Records repository-level project links without making them active scan targets.
- Keeps org-only and non-GitHub project links separate from active `source_repos`; Source Watch should use concrete `owner/repo` targets only on pages that need ongoing review.

## Research Leads

[Skunkyard](https://github.com/cafebedouin/skunkyard) is an Ergo research and measurement repository covering a Winternitz-signature verifier pilot and stealth-payment specification work. These are research artifacts, not activated mainnet features. The [Rosen Solana proposal](https://github.com/a-shannon/rosen-solana-proposal) publishes design and scoped implementation candidates for SOL and allowlisted original SPL tokens. Protocol decisions, upstream integration, independent review, and a complete operational bridge round trip remain open; it is not a supported live Rosen route.

[Ergo Quantum Vault](https://github.com/a-shannon/ergo-quantum-vault) explores hash-based custody designs. The related [EIP-0055 proposal](https://github.com/ergoplatform/eips/pull/112) describes key derivation and wallet descriptor backups at the application layer. [Ergo Private eCash](https://github.com/a-shannon/ergo-private-ecash) experiments with linkable ring signatures and vouchers. These prototypes are useful for reviewing contract assumptions. Neither establishes wallet support or an activated protocol change.

## Reference Repositories

These repositories are retained as a broad maintainer reference list. They are not active Source Watch inputs unless another docs page declares them in `source_repos`.

| Repository | Branch | Reference paths |
| --- | --- | --- |
| [`4EYESLabs/psyworkshop-contracts`](https://github.com/4EYESLabs/psyworkshop-contracts) | `default` | `README.md` |
| [`arcadiancomp/lithos_dashboard`](https://github.com/arcadiancomp/lithos_dashboard) | `default` | `README.md` |
| [`arkadianet/kadia-explorer`](https://github.com/arkadianet/kadia-explorer) | `default` | `README.md` |
| [`cafebedouin/peeryard`](https://github.com/cafebedouin/peeryard) | `default` | `README.md` |
| [`cruxfinance/ergotree-lean`](https://github.com/cruxfinance/ergotree-lean) | `default` | `README.md` |
| [`kii-dot/rosen-port`](https://github.com/kii-dot/rosen-port) | `default` | `README.md` |
| [`Lithos-Protocol/Eidos`](https://github.com/Lithos-Protocol/Eidos) | `default` | `README.md` |
| [`a-shannon/rosen-solana-proposal`](https://github.com/a-shannon/rosen-solana-proposal) | `default` | `README.md`, `docs/integration` |
| [`abchrisxyz/OraclePoolHub`](https://github.com/abchrisxyz/OraclePoolHub) | `default` | `README.md` |
| [`ach2swift/ErgoStats`](https://github.com/ach2swift/ErgoStats) | `default` | `README.md` |
| [`AcoSmrkas/ErgExplorer`](https://github.com/AcoSmrkas/ErgExplorer) | `default` | `README.md` |
| [`anon-br/ergo-paper-wallet`](https://github.com/anon-br/ergo-paper-wallet) | `default` | `README.md` |
| [`anon-real/contract-testing`](https://github.com/anon-real/contract-testing) | `default` | `README.md` |
| [`anon-real/ergo-assembler`](https://github.com/anon-real/ergo-assembler) | `default` | `README.md` |
| [`anon-real/ergo-js-template`](https://github.com/anon-real/ergo-js-template) | `default` | `README.md` |
| [`anon-real/ErgoUtils`](https://github.com/anon-real/ErgoUtils) | `default` | `README.md` |
| [`ApexTheory/appkit-by-example`](https://github.com/ApexTheory/appkit-by-example) | `default` | `README.md` |
| [`aRobSn/ErgoUtilsUploadService`](https://github.com/aRobSn/ErgoUtilsUploadService) | `default` | `README.md` |
| [`aRobSn/sigmajs-crypto-facade`](https://github.com/aRobSn/sigmajs-crypto-facade) | `default` | `README.md` |
| [`aRobSn/tslib-template`](https://github.com/aRobSn/tslib-template) | `default` | `README.md` |
| [`aragogi/scanner`](https://github.com/aragogi/scanner) | `default` | `README.md` |
| [`arkadianet/ergo-forge`](https://github.com/arkadianet/ergo-forge) | `default` | `README.md` |
| [`aslesarenko/bouncycastle-js`](https://github.com/aslesarenko/bouncycastle-js) | `default` | `README.md` |
| [`aslesarenko/ergo-appkit-examples`](https://github.com/aslesarenko/ergo-appkit-examples) | `default` | `README.md` |
| [`aslesarenko/rust-benchmarks`](https://github.com/aslesarenko/rust-benchmarks) | `default` | `README.md` |
| [`aslesarenko/sigma-rust-mini`](https://github.com/aslesarenko/sigma-rust-mini) | `default` | `README.md` |
| [`babygrenade/ergo-tokenautics`](https://github.com/babygrenade/ergo-tokenautics) | `default` | `README.md` |
| [`bitdomains/plasma`](https://github.com/bitdomains/plasma) | `default` | `README.md` |
| [`cafebedouin/skunkyard`](https://github.com/cafebedouin/skunkyard) | `main` | `README.md` |
| [`celaut-project/ergo-reputation-system`](https://github.com/celaut-project/ergo-reputation-system) | `default` | `README.md` |
| [`chriswill/ergonode-spyder`](https://github.com/chriswill/ergonode-spyder) | `default` | `README.md` |
| [`cornbelt-dev/sigma-subscriptions-manager`](https://github.com/cornbelt-dev/sigma-subscriptions-manager) | `default` | `README.md` |
| [`cruxfinance/crux-harmony`](https://github.com/cruxfinance/crux-harmony) | `default` | `README.md` |
| [`cruxfinance/ergo-node-zmqpub`](https://github.com/cruxfinance/ergo-node-zmqpub) | `default` | `README.md` |
| [`darkdrag00nv2/ergo-indexer-rust`](https://github.com/darkdrag00nv2/ergo-indexer-rust) | `default` | `README.md` |
| [`dav009/ergo-puppet`](https://github.com/dav009/ergo-puppet) | `default` | `README.md` |
| [`dav009/ergo-scala-skeleton-app`](https://github.com/dav009/ergo-scala-skeleton-app) | `default` | `README.md` |
| [`dav009/strainer`](https://github.com/dav009/strainer) | `default` | `README.md` |
| [`DeCo-Education/ErgoScript-Developer-Course`](https://github.com/DeCo-Education/ErgoScript-Developer-Course) | `default` | `README.md` |
| [`Eeysirhc/ergo-intelligence`](https://github.com/Eeysirhc/ergo-intelligence) | `default` | `README.md` |
| [`Eeysirhc/tidyergo`](https://github.com/Eeysirhc/tidyergo) | `default` | `README.md` |
| [`ERGnomes/ergo-basic-template`](https://github.com/ERGnomes/ergo-basic-template) | `default` | `README.md` |
| [`Ergo-Lend/edge`](https://github.com/Ergo-Lend/edge) | `default` | `README.md` |
| [`ergo-pad/nft-market`](https://github.com/ergo-pad/nft-market) | `default` | `README.md` |
| [`ergopad/danaides`](https://github.com/ergopad/danaides) | `default` | `README.md` |
| [`ergopad/more-scala-sdk`](https://github.com/ergopad/more-scala-sdk) | `default` | `README.md` |
| [`ergopad/onchain-notifications-service`](https://github.com/ergopad/onchain-notifications-service) | `default` | `README.md` |
| [`ergopad/pratir-frontend`](https://github.com/ergopad/pratir-frontend) | `default` | `README.md` |
| [`ergopool-io/ergotxverify`](https://github.com/ergopool-io/ergotxverify) | `default` | `README.md` |
| [`ergoplatform/ergo`](https://github.com/ergoplatform/ergo) | `default` | `README.md` |
| [`ergoplatform/ergo-appkit`](https://github.com/ergoplatform/ergo-appkit) | `default` | `README.md` |
| [`ergoplatform/ergo-headless-dapp-framework`](https://github.com/ergoplatform/ergo-headless-dapp-framework) | `default` | `README.md` |
| [`ergoplatform/ergo-jde`](https://github.com/ergoplatform/ergo-jde) | `default` | `kiosk/src/test/scala/kiosk/schnorr/SchnorrSpec.scala` |
| [`ergoplatform/ergo-lib-wasm`](https://github.com/ergoplatform/ergo-lib-wasm) | `default` | `README.md` |
| [`ergoplatform/ergo-node-interface-rust`](https://github.com/ergoplatform/ergo-node-interface-rust) | `default` | `README.md` |
| [`ergoplatform/ergo-playgrounds`](https://github.com/ergoplatform/ergo-playgrounds) | `default` | `README.md` |
| [`ergoplatform/ergo-tool`](https://github.com/ergoplatform/ergo-tool) | `default` | `README.md` |
| [`ergoplatform/eips`](https://github.com/ergoplatform/eips) | `default` | `eip-0005.md`<br>`eip-0044.md`<br>`eip-0045.md` |
| [`ergoplatform/ergoscript-by-example`](https://github.com/ergoplatform/ergoscript-by-example) | `default` | `README.md` |
| [`ergoplatform/ergoscript-compiler`](https://github.com/ergoplatform/ergoscript-compiler) | `default` | `README.md` |
| [`ergoplatform/oracle-core`](https://github.com/ergoplatform/oracle-core) | `default` | `README.md` |
| [`ergoplatform/sigma-rust`](https://github.com/ergoplatform/sigma-rust) | `default` | `README.md`<br>`bindings/ergo-lib-wasm/examples/address-generation-demo`<br>`bindings/ergo-lib-wasm/examples/create-transaction-demo` |
| [`FlyingPig5/SigmaFleet`](https://github.com/FlyingPig5/SigmaFleet) | `default` | `README.md` |
| [`FlyingPig69/YAAT`](https://github.com/FlyingPig69/YAAT) | `default` | `README.md` |
| [`freeboy0/ergo-token-analysis`](https://github.com/freeboy0/ergo-token-analysis) | `default` | `README.md` |
| [`gsblabsio/ergo-analytics`](https://github.com/gsblabsio/ergo-analytics) | `default` | `README.md` |
| [`GuapSwap/sigma-builders`](https://github.com/GuapSwap/sigma-builders) | `default` | `README.md` |
| [`GuapSwap/vscode-ergoscript-language-support`](https://github.com/GuapSwap/vscode-ergoscript-language-support) | `default` | `README.md` |
| [`iandebeer/ergo-castanet`](https://github.com/iandebeer/ergo-castanet) | `default` | `README.md` |
| [`ergoplatform/scrypto`](https://github.com/ergoplatform/scrypto) | `default` | `README.md` |
| [`Itaggergaard/Ergo-node-TUI-installer`](https://github.com/Itaggergaard/Ergo-node-TUI-installer) | `default` | `README.md` |
| [`jaysee260/ergo-playground`](https://github.com/jaysee260/ergo-playground) | `default` | `README.md` |
| [`jellymlg/ErgoSphere`](https://github.com/jellymlg/ErgoSphere) | `default` | `README.md` |
| [`jellymlg/ergo-vanitygen`](https://github.com/jellymlg/ergo-vanitygen) | `default` | `README.md` |
| [`jlsachse/ergo-audit-backend`](https://github.com/jlsachse/ergo-audit-backend) | `default` | `README.md` |
| [`K-Singh/Plasma-Toolkit`](https://github.com/K-Singh/Plasma-Toolkit) | `default` | `README.md` |
| [`kii-dot/ergo-play-boilerplate`](https://github.com/kii-dot/ergo-play-boilerplate) | `default` | `README.md` |
| [`kii-dot/scala-play-next-ergo`](https://github.com/kii-dot/scala-play-next-ergo) | `default` | `README.md` |
| [`knizhnik/scorex_crypto_avltree`](https://github.com/knizhnik/scorex_crypto_avltree) | `default` | `README.md` |
| [`kushti/ergo-simple-addresses`](https://github.com/kushti/ergo-simple-addresses) | `default` | `README.md` |
| [`ladopixel/ErgoToolsBot`](https://github.com/ladopixel/ErgoToolsBot) | `default` | `README.md` |
| [`ladopixel/fleet-sdk-burntokens`](https://github.com/ladopixel/fleet-sdk-burntokens) | `default` | `README.md` |
| [`ladopixel/fleet-sdk-createtoken`](https://github.com/ladopixel/fleet-sdk-createtoken) | `default` | `README.md` |
| [`ladopixel/fleet-sdk-sendnft`](https://github.com/ladopixel/fleet-sdk-sendnft) | `default` | `README.md` |
| [`ladopixel/mobilERG`](https://github.com/ladopixel/mobilERG) | `default` | `README.md` |
| [`ladopixel/schedulERG`](https://github.com/ladopixel/schedulERG) | `default` | `README.md` |
| [`ladopixel/tERGminal`](https://github.com/ladopixel/tERGminal) | `default` | `README.md` |
| [`Luivatra/indexed-node-explorer`](https://github.com/Luivatra/indexed-node-explorer) | `default` | `README.md` |
| [`lucagdangelo/flowcardLib`](https://github.com/lucagdangelo/flowcardLib) | `default` | `README.md` |
| [`lucagdangelo/trade-in`](https://github.com/lucagdangelo/trade-in) | `default` | `README.md` |
| [`marctheshark3/sigmanaut-mining-pool-ui`](https://github.com/marctheshark3/sigmanaut-mining-pool-ui) | `default` | `README.md` |
| [`mgpai22/Ergo-OffChain-Bot-Template`](https://github.com/mgpai22/Ergo-OffChain-Bot-Template) | `default` | `README.md` |
| [`mgpai22/ergo-miner-reward-consolidator`](https://github.com/mgpai22/ergo-miner-reward-consolidator) | `default` | `README.md` |
| [`mgpai22/ergo-mining-pool`](https://github.com/mgpai22/ergo-mining-pool) | `default` | `README.md` |
| [`mgpai22/ergo-nft-bulk-minter`](https://github.com/mgpai22/ergo-nft-bulk-minter) | `default` | `README.md` |
| [`mgpai22/ergo-synced-node`](https://github.com/mgpai22/ergo-synced-node) | `default` | `README.md` |
| [`mgpai22/ergpy`](https://github.com/mgpai22/ergpy) | `default` | `README.md` |
| [`mgpai22/fleet-ergo-chained-token-sender`](https://github.com/mgpai22/fleet-ergo-chained-token-sender) | `default` | `README.md` |
| [`mgpai22/miner-rewarder`](https://github.com/mgpai22/miner-rewarder) | `default` | `README.md` |
| [`mhssamadani/Autolykos-GPU-miner`](https://github.com/mhssamadani/Autolykos-GPU-miner) | `default` | `README.md` |
| [`mhssamadani/Autolykos2_AMD_Miner`](https://github.com/mhssamadani/Autolykos2_AMD_Miner) | `default` | `README.md` |
| [`mhssamadani/Autolykos2-CPUMiner`](https://github.com/mhssamadani/Autolykos2-CPUMiner) | `default` | `README.md` |
| [`mhssamadani/Autolykos2_NV_Miner`](https://github.com/mhssamadani/Autolykos2_NV_Miner) | `default` | `README.md` |
| [`mhssamadani/ergoAMDminer`](https://github.com/mhssamadani/ergoAMDminer) | `default` | `README.md` |
| [`mhssamadani/ErgoStratumProxy`](https://github.com/mhssamadani/ErgoStratumProxy) | `default` | `README.md` |
| [`mhssamadani/ErgoStratumServer`](https://github.com/mhssamadani/ErgoStratumServer) | `default` | `README.md` |
| [`mhssamadani/ErgoWell`](https://github.com/mhssamadani/ErgoWell) | `default` | `README.md` |
| [`minotaur-ergo/minotaur-wallet`](https://github.com/minotaur-ergo/minotaur-wallet) | `default` | `README.md` |
| [`mowreez/ergo-asset-locker`](https://github.com/mowreez/ergo-asset-locker) | `default` | `README.md` |
| [`MrStahlfelge/ergo-offchain`](https://github.com/MrStahlfelge/ergo-offchain) | `default` | `README.md` |
| [`MrStahlfelge/ergopay-frontend-example`](https://github.com/MrStahlfelge/ergopay-frontend-example) | `default` | `README.md` |
| [`MrStahlfelge/ergopay-payment-portal`](https://github.com/MrStahlfelge/ergopay-payment-portal) | `default` | `README.md` |
| [`MrStahlfelge/ergopay-server-example`](https://github.com/MrStahlfelge/ergopay-server-example) | `default` | `README.md` |
| [`MrStahlfelge/mosaik`](https://github.com/MrStahlfelge/mosaik) | `default` | `README.md` |
| [`MrStahlfelge/mosaik-demo-tokenburn`](https://github.com/MrStahlfelge/mosaik-demo-tokenburn) | `default` | `README.md` |
| [`nautls/ergo-graphql`](https://github.com/nautls/ergo-graphql) | `default` | `README.md` |
| [`nautls/ergomatic`](https://github.com/nautls/ergomatic) | `default` | `README.md` |
| [`nautls/ergsnap`](https://github.com/nautls/ergsnap) | `default` | `README.md`<br>`packages/snap/src/ergo/ergoSchnorr.ts` |
| [`nautls/machina-finance`](https://github.com/nautls/machina-finance) | `default` | `README.md` |
| [`nautls/nautilus-wallet`](https://github.com/nautls/nautilus-wallet) | `default` | `README.md` |
| [`networkspore/Netnotes-Linux`](https://github.com/networkspore/Netnotes-Linux) | `default` | `README.md` |
| [`nirvanush/txbuilder-service`](https://github.com/nirvanush/txbuilder-service) | `default` | `README.md` |
| [`nitram147/ergo_mainnet_p2s_to_testnet_p2s`](https://github.com/nitram147/ergo_mainnet_p2s_to_testnet_p2s) | `default` | `README.md` |
| [`noob77777/ergoexplorer-websockets-demo`](https://github.com/noob77777/ergoexplorer-websockets-demo) | `default` | `README.md` |
| [`pragmaxim/ergo-uexplorer`](https://github.com/pragmaxim/ergo-uexplorer) | `default` | `README.md` |
| [`reqlez/ergo-easy-oracle`](https://github.com/reqlez/ergo-easy-oracle) | `default` | `README.md` |
| [`reqlez/ergo-setup`](https://github.com/reqlez/ergo-setup) | `default` | `README.md` |
| [`reqlez/ErgoStratumServer`](https://github.com/reqlez/ErgoStratumServer) | `default` | `README.md` |
| [`reqlez/tn-ergo-easy-oracle`](https://github.com/reqlez/tn-ergo-easy-oracle) | `default` | `README.md` |
| [`robkorn/ergo-utilities-rust`](https://github.com/robkorn/ergo-utilities-rust) | `default` | `README.md` |
| [`ross-weir/chain-name-service`](https://github.com/ross-weir/chain-name-service) | `default` | `README.md` |
| [`ross-weir/ergo_client`](https://github.com/ross-weir/ergo_client) | `default` | `README.md` |
| [`ross-weir/ergo-portable`](https://github.com/ross-weir/ergo-portable) | `default` | `README.md` |
| [`ross-weir/ergo-script-re`](https://github.com/ross-weir/ergo-script-re) | `default` | `README.md`<br>`ergotree-pseudo-code` |
| [`ross-weir/ergo-stealth-address-example`](https://github.com/ross-weir/ergo-stealth-address-example) | `default` | `README.md` |
| [`ross-weir/ergohack-sidechain`](https://github.com/ross-weir/ergohack-sidechain) | `default` | `README.md` |
| [`ross-weir/go-ergo-example`](https://github.com/ross-weir/go-ergo-example) | `default` | `README.md` |
| [`ross-weir/ogre`](https://github.com/ross-weir/ogre) | `default` | `README.md` |
| [`ross-weir/rosetta-ergo`](https://github.com/ross-weir/rosetta-ergo) | `default` | `README.md` |
| [`SabaunT/ergo-monitoring`](https://github.com/SabaunT/ergo-monitoring) | `default` | `README.md` |
| [`sachindayl/ErgoStatsAndroid`](https://github.com/sachindayl/ErgoStatsAndroid) | `default` | `README.md` |
| [`satsen/yoroi-ergo-wallet-recover`](https://github.com/satsen/yoroi-ergo-wallet-recover) | `default` | `README.md` |
| [`SavonarolaLabs/ergobay-org`](https://github.com/SavonarolaLabs/ergobay-org) | `default` | `README.md` |
| [`SavonarolaLabs/ergo-web-template`](https://github.com/SavonarolaLabs/ergo-web-template) | `default` | `README.md` |
| [`SavonarolaLabs/escript-online`](https://github.com/SavonarolaLabs/escript-online) | `default` | `README.md` |
| [`SavonarolaLabs/multisig-input`](https://github.com/SavonarolaLabs/multisig-input) | `default` | `README.md` |
| [`Satergo/Ergonnection`](https://github.com/Satergo/Ergonnection) | `default` | `README.md` |
| [`scalahub/erg-urlwallet`](https://github.com/scalahub/erg-urlwallet) | `default` | `README.md` |
| [`scalahub/jde`](https://github.com/scalahub/jde) | `default` | `README.md` |
| [`scalahub/Kiosk`](https://github.com/scalahub/Kiosk) | `default` | `README.md` |
| [`scalahub/OraclePool`](https://github.com/scalahub/OraclePool) | `default` | `README.md` |
| [`scalahub/oracle-pool-bootstrap`](https://github.com/scalahub/oracle-pool-bootstrap) | `default` | `README.md` |
| [`ScorexFoundation/sigmastate-interpreter`](https://github.com/ScorexFoundation/sigmastate-interpreter) | `default` | `README.md` |
| [`sigmaspace-io/ergo-lib-go`](https://github.com/sigmaspace-io/ergo-lib-go) | `default` | `README.md` |
| [`sininen-taivas/ergo-oracle`](https://github.com/sininen-taivas/ergo-oracle) | `default` | `README.md` |
| [`techraed/ergo-handshake`](https://github.com/techraed/ergo-handshake) | `default` | `README.md` |
| [`Telefragged/off-the-grid`](https://github.com/Telefragged/off-the-grid) | `default` | `README.md` |
| [`tesseract-one/ledger-app-ergo`](https://github.com/tesseract-one/ledger-app-ergo) | `default` | `README.md` |
| [`thedelphiproject/ergo-oracle-stats-backend`](https://github.com/thedelphiproject/ergo-oracle-stats-backend) | `default` | `README.md` |
| [`thedelphiproject/ergo-oracle-tools-js`](https://github.com/thedelphiproject/ergo-oracle-tools-js) | `default` | `README.md` |
| [`ThierryM1212/cyti`](https://github.com/ThierryM1212/cyti) | `default` | `README.md` |
| [`ThierryM1212/ergo-token-minter`](https://github.com/ThierryM1212/ergo-token-minter) | `default` | `README.md` |
| [`ThierryM1212/SAFEW`](https://github.com/ThierryM1212/SAFEW) | `default` | `README.md` |
| [`ThierryM1212/transaction-builder`](https://github.com/ThierryM1212/transaction-builder) | `default` | `README.md` |
| `TremendouslyHighFrequency/eips` (public repository unavailable) | `default` | `eip-0044.md` |
| `TremendouslyHighFrequency/ErgCaml` (public repository unavailable) | `default` | `README.md` |
| [`vorujack/node-stratum-pool`](https://github.com/vorujack/node-stratum-pool) | `default` | `README.md` |
| [`zargarzadehm/ergo-faucet`](https://github.com/zargarzadehm/ergo-faucet) | `default` | `README.md` |
| [`zkastn/reduced-transactions`](https://github.com/zkastn/reduced-transactions) | `default` | `README.md` |
## Org-Level Entries Represented Elsewhere

Some source-list rows pointed at GitHub organizations rather than repositories. Those are covered by existing repo-level watches where known:

| Org-level link | Repo-level coverage |
| --- | --- |
| [`cruxfinance`](https://github.com/cruxfinance) | `cruxfinance/crux-frontend`, `cruxfinance/ergo-address-labels`, `cruxfinance/crux-harmony`, `cruxfinance/ergo-node-zmqpub` |
| [`ergonames`](https://github.com/ergonames) | `ergonames/ergonames`, `ergonames/sdk` |
| [`fleet-sdk`](https://github.com/fleet-sdk) | `fleet-sdk/fleet` |
| [`GuapSwap`](https://github.com/GuapSwap) | `GuapSwap/guapswap-ronin`, `GuapSwap/sigma-builders`, `GuapSwap/vscode-ergoscript-language-support` |
| [`LiliumErgo`](https://github.com/LiliumErgo) | `LiliumErgo/scala-api` |
| [`sigmastamp`](https://github.com/sigmastamp) | public project docs currently link the org; add concrete repos here when the active repos are confirmed |

## Maintenance

Keep this page broad and conservative. If a repo becomes important enough for specific documentation, move it to a dedicated docs page with narrow `source_repos` paths.

## Additional Prototype Reference

[CyberPets Racing](https://github.com/cannonQ/nft-races) currently describes a server-side alpha with on-chain NFT ownership checks. Its Babel-box implementation and planned on-chain game logic are development references, not evidence of a fully on-chain deployed game. Keep implementation branches and deployment status separate when using its examples.
