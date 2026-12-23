# Synchronising a full node

Download the [Ergo reference client](https://github.com/ergoplatform/ergo/releases), [verify the JAR](manual.md#preparing-your-environment) and save it as `ergo.jar`. Create `testnet.conf` as shown below before running this command.

```bash
java -Xmx4G -jar ergo.jar --testnet -c testnet.conf
```

A minimal `testnet.conf` would be:

```conf
ergo {
  networkType = "testnet"
}
scorex {
 restApi {
    bindAddress = "127.0.0.1:9052"
    apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
  }
}
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings) before starting the node.

The node will be available at `localhost:9052/panel`

Once the node is synchronised, a user interface for [Swagger](swagger.md) is available at `localhost:9052/swagger`.

/// details | Mining
    {type: info, open: true}
If you want to help mine the testnet, you can do so by following the steps outlined on [CPU Mining](cpu-mining.md).
///
