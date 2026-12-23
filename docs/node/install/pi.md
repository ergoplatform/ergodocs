---
owner: docs
last_reviewed: 2026-10-21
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

The Raspberry Pi is small, inexpensive, and meets the requirements to run an Ergo full node.

Alternatively to the simple instructions below, see [Tutorial: Running an Ergo Full Node on a Headless Raspberry Pi](https://github.com/ccgarant/ergo-full-node-raspi) for a more comprehensive start to finish setup guide.

### Prerequisites

- Pi4 with 4gb RAM or above is optimal.
- Due to the intensive disk I/O, a SSD with 64GB+ is preferred.

### Preperation

```
sudo apt update && sudo apt upgrade -y
sudo apt install default-jdk -y
```

Install the Java JDK

```
sudo apt install default-jdk
```

#### SWAP Size

The Raspberry Pi is a very powerful device but it has some limitations which prevent it from syncing a full Ergo node quickly and efficiently. Below are a few things you can do to ensure a smooth setup process.

Increase the swap space your Pi has access to

```bash
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
```

Increase to `4096` (MB)

```bash
CONF_SWAPSIZE=4096
```

Then re-enable the swap and reboot.

```bash
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
sudo reboot now
```

#### More tips

- WiFi has less issues than Ethernet
- Make sure your Pi is in a well-vented area.
- Disable your screen-saver for the sync.
- [Using ZRAM](https://ikarus.sg/using-zram-to-get-more-out-of-your-raspberry-pi/)

### Quick Start

Follow [manual setup](manual.md) to download and verify the JAR. On a 4 GB Pi, the launch example below limits the Java heap to 2 GB. Save the JAR as `ergo.jar` and the configuration as `ergo.conf` in the same directory.

## Light Mode

Use a [locally generated API key hash](conf.md#rest-api-settings) in place of `REPLACE_WITH_YOUR_API_KEY_HASH`. This example configures local API access on mainnet.

```conf
ergo {
    node {
        mining = false
    }

}      
        
scorex {
    restApi {
        bindAddress = "127.0.0.1:9053"
        apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
    }
}
```

There are several configuration options that can be tweaked in your `ergo.conf` file. The upstream [`application.conf`](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/application.conf) documents the available defaults.

Current upstream configs use `allowLocal` for local, site-local, and loopback P2P access. Older notes may still refer to `localOnly`; treat that as the old name when comparing guides against current `application.conf`.

- `skipV1TransactionsValidation`: Skip validation of transactions before block 417,792
- `blocksToKeep` denotes the number of blocks to keep with transactions and `ADproofs`.
- `stateType` with the options `utxo` and `digest`.
  - `utxo` keep full utxo set, that allows to validate arbitrary block and generate ADProofs. (default)
  - `digest` - keep state root hash only and validate transactions via ADProofs.
- `maxConnections`: The maximum amount of peers the node should try and connect to over the P2P layer.

#### Launch

```
java -Xmx2g -jar ergo.jar --mainnet -c ergo.conf
```

## Resources

- [How to setup an Ergo Node on a Raspberry Pi](https://youtu.be/yDqhlgz0244)
- [ergo-rpi](https://github.com/Eeysirhc/ergo-rpi)
