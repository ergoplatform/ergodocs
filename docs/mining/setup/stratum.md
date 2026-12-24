# ErgoStratum

Stratum mining server for Ergo.

1. Set up an [Ergo node for solo mining](solo-node.md), making sure to include the EIP27 rules.
2. Set up [ErgoStratumServer](https://github.com/mhssamadani/ErgoStratumServer) (the pool server)
3. (Optional) Point [ergo-nomp](https://github.com/btclinux/ergo-nomp), a node open mining portal configured for ergo to both.

For miner connections and work management, [ErgoStratumProxy](https://github.com/mhssamadani/ErgoStratumProxy) is also available and is used when you want to mine with open source miner (client side app).

## start.js

The following JSON shows the `daemons` and `ports` sections of a pool configuration. Merge these sections into the options in [`start.js`](https://github.com/mhssamadani/ErgoStratumServer/blob/master/start.js). This example assumes the pool server and mainnet node run on the same host.

```json
{
  "daemons": [
    {
      "host": "127.0.0.1",
      "port": 9053,
      "user": "",
      "password": ""
    }
  ],
  "ports": {
    "3032": {
      "diff": 4000000,
      "multiplyDifficulty": true,
      "varDiff": {
        "minDiff": 8,
        "maxDiff": 16431986528747520,
        "targetTime": 15,
        "retargetTime": 10,
        "variancePercent": 30
      }
    },
    "3256": {
      "diff": 256
    }
  }
}
```

Port `3032` uses variable difficulty. Port `3256` has a fixed difficulty. Tune the difficulty and `varDiff` settings for your hardware. The node's REST port `9053` should remain private.

## Troubleshooting

- Check `GET /info` in your [local Swagger UI](swagger.md#accessing-the-api). Wait for the node to synchronize.
- Is your [ergo.conf](solo-node.md) configured correctly?
- Check the configured ports and the pool server logs for connection errors.
- Join the [🃏│solo-mining](https://discord.gg/ergo-platform-668903786361651200) channel on our Discord for community support.
- Confirm the reward key with `GET /mining/rewardPublicKey`. For an external miner, the [node](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/mining/ErgoMiner.scala) uses the configured mining public key or asks the wallet for a public key.
- Try adjusting difficulty in start.js if you're getting *No new blocks* debug errors.
- If you get `fatal:unable to connect to github.com`, you need to run `git config --global url.https://github.com/.insteadOf git://github.com/`

## Resources

### Youtube

- [Ergo Node + Stratum Server mining tutorial](https://www.youtube.com/watch?v=_1M8dGpfKjU)
- [Youtube: Mine Ergo from your own Node](https://www.youtube.com/watch?v=ubov4oweA20)

### Misc

- [stratum4ergo](https://github.com/Satergo/stratum4ergo) is a Java library for creating Stratum mining pool servers for Ergo.
- [ErgoForum: Q&A on mining (for pool operators and solo miner)](https://www.ergoforum.org/t/q-a-on-mining-for-pool-operators-and-solo-miners/587)
