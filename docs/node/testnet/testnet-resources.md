# Testnet Resources

This page provides resources for interacting with the Ergo Testnet.

## Finding & Connecting to Testnet Peers

Synchronizing a testnet node requires connecting to active testnet peers. Finding reliable peers can sometimes be challenging.

### Peer Discovery

The node discovers peers through its P2P network. Use `knownPeers` only as bootstrap entries and review [Peer Management](peer-management.md) before relying on a third-party peer list.

### Node Configuration

Use a separate working directory for testnet data. Save these overrides as `ergo.conf` there. Replace the placeholder with a [locally generated API key hash](conf.md#rest-api-settings). The [testnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf) supplies the network parameters and initial peers.

```conf
scorex.restApi {
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
  bindAddress = "127.0.0.1:9052"
}
```

Place your [verified node JAR](manual.md) in the same directory and start it with the testnet flag.

```bash
java -jar ergo.jar --testnet -c ergo.conf
```

### Important Configuration Options

* **`knownPeers`**: Override only when you have verified alternative testnet peers.
* **`maxConnections`**: The default is 30. More connections can use more resources.
* **`bindAddress`**: For REST API, use port 9052 for testnet (compared to 9053 for mainnet)
* **`--testnet`**: Selects the testnet profile.

## Port Reference

| Service | Mainnet | Testnet |
|---------|---------|---------|
| REST API | 9053 | 9052 |
| P2P Network | 9030 | 9023 |
| Address Prefix | (0) 0x00 | (16) 0x10 |

## Testnet Resources

* [Testnet Explorer](https://testnet.ergoplatform.com/)
* [Testnet Faucet](https://testnet.ergofaucet.org/) - Get test ERG for development
* [Nautilus testnet build instructions](https://github.com/nautls/nautilus-wallet#build-for-production)

## Development Tools

Select testnet in your dApp or SDK. The setting names depend on the library.

- Use `http://127.0.0.1:9052/` for a local testnet node.
- For Explorer API calls, the base URL is `https://api-testnet.ergoplatform.com`. Check [`GET /api/v1/info`](https://api-testnet.ergoplatform.com/api/v1/info) for the indexed height.
- Use [Testnet Explorer](https://testnet.ergoplatform.com/) for links that users open in a browser.

For a full walkthrough, see the [testnet node guide](testnet-full.md).
