---
tags:
  - Node
  - Configuration
  - Overview
  - application.conf
  - testnet.conf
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

# Overview of Node Configuration Files

The reference node loads [`application.conf`](applicationconf.md) and network-specific defaults. Keep your own overrides in `ergo.conf` and supply the network explicitly, for example `java -jar ergo.jar --mainnet -c ergo.conf`.

- [application.conf](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/application.conf): The principal configuration file containing the primary settings for the Ergo protocol.
  - [node](conf-node.md): Configures node-specific parameters.
  - [cache](conf-cache.md): Handles cache-related settings.
  - [chain](conf-chain.md): Manages blockchain-related settings.
  - [wallet](conf-wallet.md): Sets up wallet parameters.
  - [voting](conf-voting.md): Oversees voting-related configurations.

- [bounded-mailbox](conf-bounded.md): Controls mailbox settings.
- [akka](conf-akka.md): Manages Akka settings for the actor system.
- [scorex](conf-scorex.md): Handles settings related to the Scorex framework.
- [critical-dispatcher](conf-crit.md): Manages settings for critical dispatchers.
- [api-dispatcher](conf-api.md): Sets up settings for API dispatchers.

This section also details the [testnet.conf](testnetconf.md) file, which is specifically designed for operating an Ergo node on the testnet environment.

Feel free to navigate through each file's documentation for a deeper understanding of the node configuration process. Remember, properly managing these settings is crucial for the smooth operation of your Ergo node.

### Ergo Configuration Sections

The root configuration section `ergo` encompasses essential application parameters and various other configuration subsections. There is also another root section, `scorex`, which contains parameters inherited from the [Scorex project](https://github.com/ScorexFoundation/Scorex).

The default `ergo.directory` is `.ergo` under the working directory (`user.dir`) of the node process. The [base configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) also reads the optional `DATADIR` environment variable. For an explicit override in `ergo.conf`, create the target directory and grant the node user write access first.

### Network Settings

The `scorex.network` section allows you to configure settings related to the P2P network.

Using the `declaredAddress` parameter, you can establish the external IP address and port number that your node advertises to peers. This is necessary for operating behind NAT, common in cloud hosting scenarios where the machine doesn't directly interface with the external IP address. If left unspecified, your node will connect to the P2P network but won't accept incoming connections, meaning other nodes cannot connect to it. Other nodes use these settings to connect to your node. The format for this parameter is `"<ip-address>:<port>"`.

You can use the `bindAddress` parameter to set the IP address of the local network interface where the Ergo Node will listen for incoming P2P connections. By default, the node binds to `"0.0.0.0"`, indicating it will listen on all available network adapters.

**About Internet Address Settings**

Internet Address settings follow the `"<ip-address>:<port>"` format. Note that the `:<port>` component is crucial.

For the `bindAddress` setting, the port component establishes the network port number on which your node listens for incoming connections from other Ergo nodes. Please ensure this port is externally accessible (e.g., through firewall rules and port forwarding); otherwise, your node will only establish outgoing connections. If the specified port is already occupied by another application, your node will fail to start.

You can use the `nodeName` parameter to assign a visible name to your node for other participants in the P2P network. This name is transmitted during the initial handshake. In the default configuration, this parameter is commented out, resulting in a randomly generated node name.

The `knownPeers` parameter stores a list of bootstrap node addresses that your node will attempt to connect to upon initialization.

The `allowLocal` parameter controls whether the node accepts connections from site-local, link-local, and loopback addresses. Keep it `false` for normal public nodes; enable it only when you need local-only or private-network connectivity.

**About Time Settings**

Include units on duration settings to avoid ambiguity. Supported units include:

- s, second, seconds
- m, minute, minutes
- h, hour, hours
- d, day, days

For usage examples, refer to the default configuration file linked above.

Use the `maxConnections` parameter to define the maximum number of concurrent P2P connections the node can handle.

The `connectionTimeout` parameter allows you to adjust the network communication timeout for P2P connections.

The `handshakeTimeout` parameter sets the maximum time to wait for a response during the P2P handshake process. If no response is received within this period, the peer will be blacklisted.

You can configure UPnP (Universal Plug and Play) settings using parameters starting with `upnp`. These settings are typically useful only if you're running your Ergo node on a home network where the node can automatically request your router to establish port forwarding. By default, UPnP is disabled. Use the `upnpEnabled` parameter to enable it.

**Wallet Settings**

Configure the built-in wallet under [`ergo.wallet`](conf-wallet.md). The default encrypted keystore directory is `.ergo/wallet/keystore` relative to the node's working directory. Check `ergo.directory` and `ergo.wallet.secretStorage.secretDir` if you use a different location.

Keep a secure offline backup of the mnemonic and any mnemonic passphrase. Use [wallet restoration](wallet-setup.md) on a trusted local node. Never store a recovery phrase or private key in `ergo.conf`.

**Blockchain Settings**

The network supplies the consensus parameters in `ergo.chain`. The mainnet target `blockInterval` is `2m`. The difficulty parameters `epochLength` and `useLastEpochs` are separate from the monetary schedule under `ergo.chain.monetary` and the voting parameters under `ergo.chain.voting`. Leave these settings unchanged when joining an existing network.

**Node Settings**

In the `ergo.node` section, you can configure parameters related to the node's operational mode.

Use the `mining` parameter (previously `enable`) to enable or disable block generation (mining) on the node. By default, it's disabled (`mining = false`).

In [v6.0.8](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/ErgoApp.scala), `offlineGeneration = true` lets an enabled miner start immediately. This setting is `false` in the base configuration and `true` in the [mainnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf). It does not enable mining by itself.

The default `blockCandidateGenerationInterval` is `60s`, so mining nodes regenerate block candidates about once per minute unless configured otherwise.

The v6.0.8 base configuration advertises `appVersion = 6.0.8`. Mainnet and testnet chain settings use `protocolVersion = 4`, which corresponds to the 6.0 interpreter feature set.

### Storage Rent Admission and Collection

Mainnet defaults to `ergo.node.rejectStorageRentTxs = true`, which keeps empty-proof storage-rent claims out of the mempool without making them invalid in blocks. Testnet defaults to `false`. Mining nodes running v6.0.8 can enable `storageRentCollection` with `mining` and `extraIndex`; see [Node Configuration](conf-node.md) before enabling it.

### REST API Settings

> **Before starting the node**, override both `scorex.restApi.bindAddress` and `scorex.restApi.apiKeyHash`. The v6.0.8 [base configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf#L440-L456) and [mainnet settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf#L149-L157) bind to all IPv4 interfaces and include a publicly known example key hash.

For a local node, set `scorex.restApi.bindAddress` to `"127.0.0.1:9053"` on mainnet or `"127.0.0.1:9052"` on testnet. Use an authenticated SSH tunnel for remote access. For a container, follow the [Docker networking instructions](docker.md).

Use a unique, randomly generated API key for each node and keep it in a password manager. The `scorex.restApi.apiKeyHash` setting holds the 64-character hexadecimal BLAKE2b-256 digest of that key. A client sends the original key in the `api_key` header for protected requests.

Generate the hash locally. Save this snippet in a file and run it in a terminal with Python 3.6 or newer. If Python is unavailable on the node, use a trusted computer and copy only the resulting hash to the node configuration.

```python
from getpass import GetPassWarning, getpass
from hashlib import blake2b
from warnings import simplefilter

simplefilter("error", GetPassWarning)
key = getpass("Node API key: ")
if not key:
    raise ValueError("The API key cannot be empty")
print(blake2b(key.encode("utf-8"), digest_size=32).hexdigest())
```

Set `scorex.restApi.apiKeyHash` in `ergo.conf` to the quoted hash and restart the node if it is running. Keep the key out of online calculators, command history and logs.

> **Warning!** The API key is transmitted as plain text in the HTTP header and can be intercepted if the connection is not secured (e.g., using HTTPS or SSH tunneling). An attacker intercepting the key could potentially access wallet functions and transfer your funds! Always protect API access.

The v6.0.8 [HTTP service](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/ErgoHttpService.scala) sets `Access-Control-Allow-Origin: *` directly. Do not rely on `scorex.restApi.corsAllowedOrigin` to restrict browser access. If you need an origin allowlist, enforce it at a reverse proxy that replaces the upstream [CORS headers](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) and restrict direct access to the node. Keep wallet routes private.

### API Performance, Timeouts, and Limits

Several configuration parameters can influence the performance and behavior of the node's REST API, especially under heavy load:

- **Request Timeout:** The `scorex.restApi.timeout` setting (see [Scorex Config](conf-scorex.md)) defines the maximum time the node will spend processing a single API request before timing out (default is often 5 seconds). If you experience timeouts during complex queries or high load, you might consider increasing this value, but be aware of the potential resource implications.
- **Concurrency Handling:** The processing of API requests is managed by Akka dispatchers. The `api-dispatcher` settings (see [API Dispatcher Config](conf-api.md)) control the number of threads (`parallelism-min`, `parallelism-factor`, `parallelism-max`) and the processing throughput (`throughput`) for handling concurrent API requests. Tuning these values might improve responsiveness under load but requires understanding Akka dispatcher configuration.
- **Rate Limiting:** The Ergo node software does **not** include built-in application-level rate limiting for its API endpoints. If you need to protect your node from excessive API requests, you should implement rate limiting externally, for example, using a reverse proxy server like Nginx or HAProxy placed in front of the node.
- **JVM Memory:** Overall node performance, including API responsiveness, can be affected by the allocated Java Virtual Machine (JVM) memory. Ensure the node has sufficient heap space allocated via the `-Xmx` flag (e.g., `-Xmx4G`) when starting the node, as described in the [Manual Installation Guide](manual.md). Insufficient memory can lead to increased garbage collection pauses and slower response times, potentially contributing to timeouts under load.
