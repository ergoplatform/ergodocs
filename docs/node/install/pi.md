---
owner: docs
last_reviewed: 2026-12-24
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/application.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
---

# ErgoPi

## Getting Started

This example runs a pruned [Digest node](light-full-node.md) on a Raspberry Pi. For applications that query the full UTXO set, choose a [pruned UTXO node](pruned-full-node.md) instead.

### Prerequisites

The example assumes a Raspberry Pi 4 or later with at least 4 GB of RAM and a 64-bit Raspberry Pi OS installation. Use an SSD for the node data and allow room for temporary sync files. Storage requirements vary by node mode and retention window.

<a id="preperation"></a>

### Preparation

Install the Java runtime and check the active version.

```bash
sudo apt update
sudo apt install default-jre-headless
java -version
```

#### SWAP Size

Check available memory and swap with `free -h` and `swapon --show`. If the system starts swapping heavily, reduce the Java heap or free memory before continuing. Swap management varies between Raspberry Pi OS releases.

#### More tips

Keep the device ventilated, use a reliable power supply and maintain a stable connection during synchronization. For additional headless setup notes, see the [Raspberry Pi node tutorial](https://github.com/ccgarant/ergo-full-node-raspi).

### Quick Start

Follow [manual setup](manual.md) to download and verify the JAR. On a 4 GB Pi, the launch example below limits the Java heap to 2 GB. Save the JAR as `ergo.jar` and the configuration as `ergo.conf` in the same directory.

## Light Mode

For a **fresh** data directory, put the following in `ergo.conf`. Supply a [locally generated API key hash](conf.md#rest-api-settings). This example follows the [reference client's stateless mode](https://github.com/ergoplatform/ergo/blob/v6.0.8/README.md).

```conf
ergo.node {
  stateType = "digest"
  verifyTransactions = true
  blocksToKeep = 2160
  mining = false
  nipopow.nipopowBootstrap = true
  utxo.utxoBootstrap = false
}

scorex.restApi {
  bindAddress = "127.0.0.1:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

The node bootstraps headers using NiPoPoWs, verifies state transitions with proofs and retains about three days of block bodies at the two-minute target interval. It does not store the full UTXO set. Keep existing archival or UTXO node data separate.

### Launch

```bash
java -Xmx2g -jar ergo.jar --mainnet -c ergo.conf
```

Check `http://127.0.0.1:9053/info` on the Pi. To reach the panel from another machine, use an SSH tunnel and keep the REST API bound to loopback.

## Resources

- [How to setup an Ergo Node on a Raspberry Pi](https://youtu.be/yDqhlgz0244)
- [ergo-rpi](https://github.com/Eeysirhc/ergo-rpi)
