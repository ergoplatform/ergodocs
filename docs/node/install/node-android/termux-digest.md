---
tags:
  - Android
  - Node
  - Mobile
  - Termux
  - Installation
  - Guide
  - Digest Mode
---

# Android Node: Direct Termux Setup (Digest Mode)

Check the [device requirements](node-android.md#device-requirements) and install Termux. This example uses the [reference node's Digest mode](https://github.com/ergoplatform/ergo/blob/v6.0.8/README.md). It keeps the authenticated state digest and avoids downloading a UTXO snapshot.

## Prepare Termux

```bash
pkg update
pkg install openjdk-17 wget coreutils nano
mkdir -p "$HOME/ergo-digest"
cd "$HOME/ergo-digest"
```

## Download and verify the JAR

Use a new directory for a first installation. These commands download the [v6.0.8 JAR and matching checksum](https://github.com/ergoplatform/ergo/releases/tag/v6.0.8). To use another stable release, check the [release assets](https://github.com/ergoplatform/ergo/releases) before updating the version. Keep the original filename until verification succeeds.

```bash
version=6.0.8
jar="ergo-$version.jar"
base="https://github.com/ergoplatform/ergo/releases/download/v$version"
wget -O "$jar" "$base/$jar" &&
  wget -O "$jar.sha256" "$base/$jar.sha256" &&
  sha256sum -c "$jar.sha256" &&
  mv -i "$jar" ergo.jar
```

Stop if either download fails or the checksum does not report `OK`. If an older `ergo.jar` already exists, review the [upgrade instructions](upgrades.md) before replacing it.

## Configure Digest mode

Create `ergo.conf` with `nano ergo.conf`. Replace the placeholder with a [locally generated API key hash](conf.md#rest-api-settings).

```conf
ergo.node {
  stateType = "digest"
  blocksToKeep = 1440
  mining = false
  nipopow.nipopowBootstrap = true
  utxo.utxoBootstrap = false
}

scorex.restApi {
  bindAddress = "127.0.0.1:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

The node bootstraps headers using NiPoPoWs and retains roughly two days of full blocks at the target interval. See [Light Full-Node Mode](light-full-node.md) for the trade-offs.

## Start the node

```bash
java -Xmx1536M -jar ergo.jar --mainnet -c ergo.conf
```

Adjust the heap to fit the device. Check sync progress at `http://127.0.0.1:9053/panel`. For subsequent launches, return to `~/ergo-digest` before running the Java command.
