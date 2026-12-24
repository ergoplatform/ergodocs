# CPU Mining

/// admonition | Warning!
    type: warning
Please do not GPU mine the testnet! It prevents CPU miners from winning any blocks and then leaves a high difficulty when you stop.
///

## Getting Set-up

Follow the [node installation guide](install.md) first. Use a separate directory for testnet.

To CPU mine on the testnet, your `testnet.conf` should look like this.

```conf
  ergo {
    networkType = "testnet"

    node {
      mining = true
      useExternalMiner = false
    }
  }

  scorex {

  network {
      bindAddress = "0.0.0.0:9023"
      nodeName = "ergo-testnet"
      #knownPeers = []
    }

  restApi {
      bindAddress = "127.0.0.1:9052"
      apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
    }
  }
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings) before starting the node.

Then run

```
java -Xmx4G -jar ergo.jar --testnet -c testnet.conf
```

Initialize and unlock the testnet wallet. Once the node is synchronized, the logs should resemble the following.

```
INFO  [ef-critical-dispatcher-15] o.e.m.CandidateGenerator$ - Assembling a block candidate for block #120866 from 1 transactions available
INFO  [ef-critical-dispatcher-15] o.e.m.CandidateGenerator$ - No fee proposition found in txs List(1c79bade7ba9a6eb22333f8457fb3816cef119d0ad0fd7e72737ff25676918c6)
INFO  [ef-critical-dispatcher-15] o.e.m.CandidateGenerator$ - Got candidate block at height 120866 with 1 transactions, msg 3551b7fd6f3eeee2476529213162c8824b6b54e4909696b7359afa71300d119d
INFO  [ef-critical-dispatcher-15] o.e.m.CandidateGenerator - Generated new candidate in 5 ms
INFO  [tor.default-dispatcher-13] o.e.m.ErgoMiningThread - Trying nonce 1000
INFO  [tor.default-dispatcher-13] o.e.m.ErgoMiningThread - Trying nonce 2000
INFO  [tor.default-dispatcher-13] o.e.m.ErgoMiningThread - Trying nonce 3000
INFO  [tor.default-dispatcher-13] o.e.m.ErgoMiningThread - Trying nonce 4000
INFO  [tor.default-dispatcher-13] o.e.m.ErgoMiningThread - Trying nonce 5000
```

The [mining API](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/MiningApiRoute.scala) returns the miner's public key in `rewardPubkey`. Use `GET /mining/rewardAddress` for the address of the script that locks the reward.

```
curl -X GET "http://127.0.0.1:9052/mining/rewardPublicKey" -H  "accept: application/json"
```

/// admonition | Keep in mind
A [testnet mining reward](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf#L44) becomes spendable when the chain reaches the reward box's creation height plus 720 blocks.
///

## Resources

Use the [testnet explorer](https://testnet.ergoplatform.com/) to inspect blocks and transactions while mining.
