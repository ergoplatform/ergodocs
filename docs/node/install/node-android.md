---
tags:
  - Android
  - Node
  - Mobile
  - Termux
  - Installation
  - Guide
  - UTXO Mode
  - Digest Mode
  - proot
---
# Running an Ergo Node on Android

Running an Ergo node directly on an Android device is possible and allows users without desktop access to participate more fully in the network, potentially using their own node for mobile wallets or dApps.

This guide provides an overview of the methods available using the [Termux](https://termux.dev/) terminal emulator.

## Overview of Methods

Both examples use the standard JAR from the [v6.0.8 release](https://github.com/ergoplatform/ergo/releases/tag/v6.0.8). The node's state type determines what it stores. A Linux environment can help with native-library compatibility on Android.

<a id="direct-termux-setup-digest-mode"></a>

1. **[Direct Termux setup (Digest)](termux-digest.md)** keeps the state digest and verifies transitions with proofs. Try this first when storage is limited.
2. **[Linux via proot (UTXO)](proot-rocksdb.md)** runs the node inside a Debian user space and keeps the UTXO set. This example prunes older blocks to reduce storage use.

/// details | One-Click App Attempt
    {type: tip, open: false}
[ErgoNodeAndroid](https://github.com/rustinmyeye/ErgoNodeAndroid) is a community project attempting a one-click Ergo node app for Android, based on Termux scripts. It typically sets up a stateless/digest node. You may explore this as an alternative to manual setup.
///

## Recent updates

- [ErgoNodeAndroid](https://github.com/rustinmyeye/ErgoNodeAndroid) defaulted to a NiPoPoW node and could be used by pointing a mobile wallet at the local node.
- Current Android compatibility and setup steps should be checked against the upstream README before relying on the app.
- An Android version of the Sigmanauts mining dashboard was shared at [sigmanauts-mining-dashboard-android](https://github.com/rustinmyeye/sigmanauts-mining-dashboard-android).

## Device Requirements

* Use an Android device supported by the [Termux project](https://github.com/termux/termux-app#installation). The proot example assumes a 64-bit ARM device.
* Leave room for Java, native libraries and Android in addition to the heap specified by `-Xmx`. Confirm available memory before starting the node.
* Check free space with `df -h .` in the node directory. Allow for temporary files used during synchronization.

## General Tips and Tricks (Apply to Both Methods)

* **Background operation.** A `tmux` session can survive a terminal disconnection. If Android stops the Termux process, it also stops the node.
* **Local access.** Open `http://127.0.0.1:9053/panel` on the same device. Set your own API key. Keep the REST port private. Mainnet peers use TCP `9030`.
* **Troubleshooting.** Check `java -version`, the JAR checksum, your working directory and the path to `ergo.conf`. For a native-library loading failure, try the [Linux user space](proot-rocksdb.md).
* **Stopping.** Press `Ctrl+C` and wait for the node to shut down before closing the session.

## Disk Space Clarification

At Ergo's two-minute target interval, 720 blocks represent about one day. `blocksToKeep` limits retained block bodies. Headers, indexes, the wallet and any UTXO database also use storage. A pruned node cannot rescan a wallet through discarded history. Choose a [node mode](light-full-node.md) and retention window that fit your needs.
