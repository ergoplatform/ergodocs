---
title: Choosing an Ergo Wallet
description: An overview of recommended Ergo wallets for different platforms and use cases, including mobile, desktop, browser extensions, and cold storage.
tags:
  - Wallet
  - Mobile Wallet
  - Desktop Wallet
  - Browser Extension
  - Cold Storage
  - Security
  - Getting Started
owner: docs
---

# Choosing an Ergo Wallet

Start with how you want to sign transactions. A wallet can manage keys on a phone or computer, pass a signing request to another device, or watch addresses without holding the keys.

!!! warning "Protect your recovery phrase"
    Use the project's official download links and check the publisher. Keep your recovery phrase private. Anyone with the phrase may be able to spend your funds. Never send it to support staff, a website or a chatbot.

## How to Choose a Wallet?

* **Mobile payments.** Check whether the app supports your device and the payment method you plan to use.
* **Browser apps.** A wallet extension can connect directly to a supported dApp. With ErgoPay, you can review a signing request in a separate wallet.
* **Node access.** A desktop wallet can connect to a local or remote node. The wallet's signing keys and the node's copy of the blockchain serve different purposes.
* **Offline signing.** Follow the [cold wallet guide](cold-wallet.md) to separate the online transaction builder from the offline signer. Disconnecting a device after using its keys online does not undo prior exposure.

## Recommended Wallets by Type

Check the [comparison table](#quick-comparison-table) for platform support. Experimental builds are listed separately from everyday signing options.

### Mobile Wallets (iOS & Android)

* **[Ergo Mobile Wallet (Terminus on iOS)](https://ergoplatform.org/en/ergo-wallet-app/)**
  * Supports ERG, tokens, NFTs, offline signing and ErgoPay QR codes. See the [mobile wallet project](https://github.com/ergoplatform/ergo-wallet-app) for supported modes.

* **[Minotaur Wallet](minotaur.md)**
  * Supports [multi-signature](multi.md) wallets, ErgoPay and offline signing. The project also publishes desktop builds.

#### Experimental Android wallets

* **[Degen Wallet](https://swap.degens.world/download)**
  * **Description:** Experimental Ergo mobile wallet fork in public testing during 2026, with direct LP swap, dApp integration, webview support, USE mint/swap support, and an active dApps view.
  * **Best For:** Testing Degens.World wallet features. Review the codebase and release notes before using meaningful funds.

* **[Argus](https://github.com/arkadianet/Argus/releases)**
  * **Description:** Experimental Android wallet with ErgoPay, an EIP-12 dApp browser, UTXO tools, swaps, DeFi integrations, Rosen transfers, stealth addresses, and ZeroJoin mixing.
  * **Best For:** Testing fast-moving wallet and dApp integrations. [Beta 6](https://github.com/arkadianet/Argus/releases/tag/v1.0.0-beta.6) uses the same release-signing key as earlier betas and improves recovery-phrase validation and legacy seed restoration. Release signing does not establish an independent security audit; keep the experimental wallet separate from production funds.

### Browser Extension Wallets

* **[Nautilus Wallet](nautilus.md)** connects to supported dApps. The [extension](https://github.com/nautls/nautilus-wallet/blob/v2.2.0/README.md) supports standard, read-only and Ledger wallets.
* **[SAFEW](safew.md)** is a legacy browser extension. The [published release](https://github.com/ThierryM1212/SAFEW/releases/tag/0.7.2) dates to May 2023. Check maintenance and compatibility before relying on it.

### Desktop Wallets

* **[Satergo Wallet](satergo.md)** lets you run an integrated [Ergo node](install.md) or connect to a remote node. It can also handle ErgoPay requests.
* **[Minotaur Wallet](minotaur.md)** offers desktop builds for Windows, macOS and Linux.
* **Node Wallet (Core)** is built into the reference node. Use the local wallet API for integrations. Keep private wallet endpoints off the public internet.

### Other Wallet Types

An [Ergo paper wallet](paper-wallet.md) is a physical record of key material. Anyone who copies the secret can use it. Consider how you will protect the backup, restore access and sign a transaction before choosing this approach.

### Adjacent Developer References

* **[Tether WDK](https://github.com/tetherto/wdk)**
  * **Description:** External modular wallet development kit for multi-chain wallet work. It does not ship Ergo support by default, but its plugin architecture is relevant to future Ergo and bridged-asset wallet integrations.
  * **Best For:** Developers comparing wallet-plugin architecture or researching future Ergo wallet integrations.

## Quick Comparison Table

| Wallet | Platform | Signing or connection options |
| --- | --- | --- |
| [Ergo Mobile / Terminus](https://github.com/ergoplatform/ergo-wallet-app) | Android, iOS | ErgoPay, offline signing |
| [Minotaur](https://github.com/minotaur-ergo/minotaur-wallet/blob/v4.3.0/README.md) | Android, iOS, desktop | Multisig, [ErgoPay and cold signing](https://github.com/minotaur-ergo/minotaur-wallet/releases/tag/v4.3.0) |
| [Nautilus](nautilus.md) | Browser extension | dApp connector, Ledger signing |
| [Satergo](satergo.md) | Desktop | Integrated or remote node, [ErgoPay](https://github.com/Satergo/Satergo/tree/v1.9.4/src/main/java/com/satergo/ergopay) |
| [Node wallet](install.md) | Reference node | Authenticated wallet API |
| [SAFEW](https://github.com/ThierryM1212/SAFEW/blob/0.7.2/README.md) | Legacy browser extension | Local signing, ErgoPay, Ledger |

!!! warning "Funds in an old Yoroi wallet?"
    Yoroi no longer supports Ergo. Start with the [access issues guide](access-issues.md). Keep your original wallet data and backups intact. Do not enter a recovery phrase into an online recovery form.

## Additional Resources

* **PDF Guide:** [Ergo Wallet Wonderland: Exploring the Best Wallet for Your Needs](./Ergo_Wallet_Wonderland_Exploring_Wallets__Needs.pdf) (May require update)
* **Developer:** [SwiftAPI for iOS Wallet Dev](https://github.com/ergoplatform/sigma-rust/blob/31aa0922d03f632d22fdc348b2604d23ed296586/bindings/ergo-wallet-ios/Sources/ErgoWallet/ErgoWallet.swift)
* **Community Project:** [Ergo Light Client (iOS Beta)](https://github.com/bjenkinsgit/ErgoIOSLiteClient.git) (Requires a full node)
