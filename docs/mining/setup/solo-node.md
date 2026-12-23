# Solo Node Configuration

To be able to spend any ERG mined this way, you will need to include the [EIP27 rules](eip27.md) in your `ergo.conf` file which you run with the `.jar` as such

## Run

```bash
java -Xmx4g -jar ergo-5.0.4.jar --mainnet -c ergo.conf
```

## ergo.conf

```bash
 ergo {
   node {
     mining = true
   }
    chain {
      reemission {
        checkReemissionRules = true
      }
    }
    wallet {
      checkEIP27 = true
    }
 }
 
 scorex {
  restApi {
     bindAddress = "127.0.0.1:9053"
     apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
   }
 }
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings). The example assumes the mining server runs on the same host as the node.

You can use the [Ergo Stratum](stratum.md) mining server or [Mining Core](miningcore.md).

## Resources

- [Ergo Node + Stratum Server mining tutorial](https://www.youtube.com/watch?v=_1M8dGpfKjU)
- [Youtube: Mine Ergo from your own Node](https://www.youtube.com/watch?v=ubov4oweA20)
- [ErgoForum: Q&A on mining (for pool operators and solo miner)](https://www.ergoforum.org/t/q-a-on-mining-for-pool-operators-and-solo-miners/587)
