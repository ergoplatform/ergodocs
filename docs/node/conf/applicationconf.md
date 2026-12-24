# application.conf

The node ships with [`application.conf`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf). Use it to look up base settings. For a running node, keep only your overrides in a separate file such as `ergo.conf`. The [settings reader](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala) combines that file with the selected network profile and base configuration.

## Mainnet example

For a fresh mainnet UTXO node, save the following as `ergo.conf` in the directory containing your [verified node JAR](manual.md). Replace the placeholder with a [locally generated API key hash](conf.md#rest-api-settings).

```conf
ergo.node {
  stateType = "utxo"
  verifyTransactions = true
  blocksToKeep = -1
  mining = false
  extraIndex = false
}

scorex.restApi {
  bindAddress = "127.0.0.1:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

```bash
java -jar ergo.jar --mainnet -c ergo.conf
```

Check the network and block heights at `http://127.0.0.1:9053/info`. This example keeps all block bodies. For limited disk space, see the [pruned UTXO](pruned-full-node.md) and [Digest](light-full-node.md) examples.

## Network defaults

| Profile | P2P port | REST port |
| --- | --- | --- |
| [`--mainnet`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) | 9030 | 9053 |
| [`--testnet`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf) | 9023 | 9052 |

A user override takes precedence over the network profile. If you reuse the example unchanged with `--testnet`, it still overrides the REST port to `9053`. Use [separate testnet data and settings](testnet-resources.md) and never share a live data directory between nodes.

See the [configuration overview](conf.md) for wallet, networking, caching and mining settings.
