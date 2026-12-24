---
tags:
  - Android
  - Node
  - Mobile
  - Termux
  - Installation
  - Guide
  - UTXO Mode
  - proot
  - Debian
  - glibc
---

<a id="android-node-arch-linux-via-proot-rocksdbutxo-mode"></a>

# Android Node: Linux via proot (UTXO Mode)

This example uses [proot-distro](https://github.com/termux/proot-distro) to run the standard [v6.0.8 JAR](https://github.com/ergoplatform/ergo/releases/tag/v6.0.8) in Debian on a 64-bit ARM Android device. It provides a Linux user space with glibc when native libraries have trouble loading directly in Termux. The UTXO state keeps the set of unspent boxes, which takes more space than [Digest mode](termux-digest.md).

The [6.0.8 build](https://github.com/ergoplatform/ergo/blob/v6.0.8/build.sbt) uses LevelDB. There is no separate `-rocksdb.jar` asset for this release. Keep [different database versions](upgrades.md) in separate data directories.

## Prepare the Linux environment

Check the [device requirements](node-android.md#device-requirements). In Termux, install the current `proot-distro` and a Debian image.

```bash
pkg update
pkg install proot-distro
proot-distro install debian:bookworm --name ergo-debian
proot-distro login ergo-debian
```

Inside Debian, install Java and the download tools.

```bash
apt-get update
apt-get install openjdk-17-jre-headless ca-certificates wget coreutils nano
mkdir -p "$HOME/ergo-utxo"
cd "$HOME/ergo-utxo"
```

Run the [JAR download and checksum commands](termux-digest.md#download-and-verify-the-jar) **inside Debian** in this directory. Continue here once you have verified `ergo.jar`.

## Configure a pruned UTXO node

Create `ergo.conf` using `nano ergo.conf`. Use a [locally generated API key hash](conf.md#rest-api-settings) in place of the placeholder.

```conf
ergo.node {
  stateType = "utxo"
  blocksToKeep = 5040
  mining = false
  nipopow.nipopowBootstrap = true
  utxo.utxoBootstrap = true
}

scorex.restApi {
  bindAddress = "127.0.0.1:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

This [bootstrap combination](https://github.com/ergoplatform/ergo/blob/v6.0.8/README.md) uses NiPoPoW headers and a UTXO snapshot. The example retains 5,040 full blocks, about one week at the two-minute target. Pruning does not limit the size of the UTXO set.

## Start the node

```bash
java -Xmx2G -jar ergo.jar --mainnet -c ergo.conf
```

Adjust the heap for your device and check `http://127.0.0.1:9053/panel`. To stop the node, press `Ctrl+C` and wait for shutdown before typing `exit`. For the next launch, use `proot-distro login ergo-debian`, then `cd ~/ergo-utxo` and run the Java command again.
