# Fork Your Own Ergo Chain

### Configuration

This single-node example uses the [testnet settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf) as a starting point. Use a fresh data directory, a different address prefix and network magic, and loopback listeners. Set `knownPeers` explicitly to an empty list. Omitting it inherits the public testnet bootstrap peers.

Save the following as `private-chain.conf` alongside the node JAR.

```conf
ergo {
  directory = "./private-chain"
  networkType = "testnet"

  node {
    mining = true
    offlineGeneration = true
    useExternalMiner = false
  }

  chain {
    addressPrefix = 32 #  to avoid address clashing with Ergo mainnet and public testnet
  }
}

scorex {
  network {
    magicBytes = [2, 0, 4, 8] # custom value to avoid connections with other networks
    bindAddress = "127.0.0.1:9022"
    nodeName = "ergo-private-chain"
    knownPeers = []
  }

  restApi {
    bindAddress = "127.0.0.1:9052"
    apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
  }
}
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings) before starting the node.

### Steps to Run the Node

1. Use the [v6.0.8 release JAR](https://github.com/ergoplatform/ergo/releases/tag/v6.0.8) or build from the node source with `sbt assembly`. For a source build, copy the assembly JAR from `target/scala-2.12/` and adjust the filename below. Use a new directory separate from your mainnet and public testnet data.
2. Run the following commands from the directory containing the JAR and configuration. The [settings reader](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L73-L82) checks that an explicit data directory already exists and is writable.

    ```bash
    mkdir -p ./private-chain
    java -Xmx4G -jar ergo-6.0.8.jar --testnet -c private-chain.conf
    ```

3. Open `http://127.0.0.1:9052/panel`. Initialize and unlock a fresh test wallet for the built-in miner. Keep real wallet credentials out of this setup. Check `/info` for `peersCount` and `fullHeight`. On an isolated node, the peer count should remain zero.

### Additional Support

For deeper modifications or any questions, you can join the community on:

- **Telegram:** [Ergo Developers Chat](https://t.me/ErgoDevelopers)
- **Discord:** [Ergo Platform Developers Channel](https://discord.gg/ergo-platform-668903786361651200)

This setup ensures your custom chain runs independently and avoids conflicts with existing networks.
