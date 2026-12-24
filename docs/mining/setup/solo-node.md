# Solo Node Configuration

On mainnet, enable `ergo.chain.reemission.checkReemissionRules` for mining and `ergo.wallet.checkEIP27` for the wallet to spend rewards under [EIP-27](eip27.md).

## Run

Follow the [manual installation guide](manual.md). Run the verified node JAR (named `ergo.jar` here) with the configuration below.

```bash
java -Xmx4g -jar ergo.jar --mainnet -c ergo.conf
```

## ergo.conf

```conf
ergo {
  node.mining = true
  chain.reemission.checkReemissionRules = true
  wallet.checkEIP27 = true
}

scorex.restApi {
  bindAddress = "127.0.0.1:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings). The example assumes the mining server runs on the same host as the node.

You can use the [Ergo Stratum](stratum.md) mining server or [Mining Core](miningcore.md).

## Resources

- [Ergo Node + Stratum Server mining tutorial](https://www.youtube.com/watch?v=_1M8dGpfKjU)
- [Youtube: Mine Ergo from your own Node](https://www.youtube.com/watch?v=ubov4oweA20)
- [ErgoForum: Q&A on mining (for pool operators and solo miner)](https://www.ergoforum.org/t/q-a-on-mining-for-pool-operators-and-solo-miners/587)
