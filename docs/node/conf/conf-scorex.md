# Scorex Configuration

## Network Settings

The `scorex.network` section allows you to configure settings related to the P2P network.

By using the `declaredAddress` parameter, you can establish the external IP address and port number of the node. This is necessary for operating behind NAT in most cloud hosting scenarios where the machine doesn't directly interface with the external address. If left unspecified, your node will connect to the P2P network but won't accept incoming connections, meaning other nodes can't connect. Other nodes connect to your node using these settings. The format for this parameter is "[ip-address]:[port]".

You can use the `bindAddress` parameter to set the IP address of the local network interface where the Ergo Node will accept incoming connections. By default, the node binds to "0.0.0.0", indicating it will listen on all available network adapters.

**About Internet Address Settings**

Internet Address settings follow the `"<ip-address>:<port>"` format. Note that the `<port>` component after the colon is crucial.

For the `bindAddress` setting, the port component is used to establish the network port number to which other Ergo nodes will connect. Please ensure that this port is externally accessible; otherwise, your node will only establish outgoing connections to the P2P network. If the specified port is already occupied by another application, your node won't start.

You can use the `nodeName` parameter to assign a visible name to your node for other participants of the P2P network. This name is transmitted during the initial handshake. In the default configuration, this parameter is commented out, resulting in a randomly generated name.

The `knownPeers` parameter stores a list of bootstrap nodes that your node will connect to upon initialization.

**About Time Settings**

Use explicit units for duration settings. The supported units include the following.

* s, second, seconds
* m, minute, minutes
* h, hour, hours
* d, day, days

For examples of usage, refer to the default configuration file above.

Use the `maxConnections` parameter to define the maximum number of concurrent connections that the node can handle.

The `connectionTimeout` parameter allows you to adjust the network communication timeout.

The `handshakeTimeout` parameter can be used to set the time period to wait for a response during a handshake. If no response is received, the peer will be blacklisted.

You can configure the UPnP settings using parameters that begin with `upnp`. These settings are typically useful only if you're running your Ergo node on a home network where the node can request your router to establish a tunnel. By default, this functionality is disabled. Use the `upnpEnabled` parameter to enable it.

These examples use [v6.0.8 application.conf](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf). Place each fragment under `scorex` in your local configuration.

## Execution Context

The `executionContext` configuration section is used for tests. It specifies settings for the execution context that Scorex uses.

```conf
executionContext {
    type = Dispatcher
    executor = "thread-pool-executor"
    thread-pool-executor {
      fixed-pool-size = 16
    }
    throughput = 1
}
```

The `type` is set to "Dispatcher", and the `executor` to "thread-pool-executor". The `fixed-pool-size` under `thread-pool-executor` is set to 16, indicating that a maximum of 16 threads will be used for execution. The `throughput` setting is set to 1.

## Data and Log Directory

```conf
dataDir = ${user.home}"/scorex"
logDir = ${scorex.dataDir}"/log"
```

The `dataDir` setting determines the directory where the Scorex data will be stored, in this case, it is set to a "scorex" directory in the user's home directory. The `logDir` setting sets the location of the log files, which is a "log" directory within the Scorex data directory.

## REST API

```conf
restApi {
    bindAddress = "127.0.0.1:9053"
    apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
    timeout = 5s
}
```

This example keeps the mainnet REST API on localhost. Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings). For testnet use `127.0.0.1:9052`. The `timeout` setting limits request processing time. The optional `publicUrl` advertises an externally accessible REST endpoint.

In v6.0.8 the [HTTP service](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/ErgoHttpService.scala) sets a wildcard CORS origin directly. Keep the API private even if you have set `corsAllowedOrigin`.

## Network Configuration

The [mainnet](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) and [testnet](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf) profiles set different peer lists, network identifiers and P2P ports. Inherit those values by starting with `--mainnet` or `--testnet`. Mainnet uses TCP `9030` and testnet uses TCP `9023`. These ports serve peer traffic separately from the REST API.

```conf
network {
    upnpEnabled = no
    allowLocal = false
    handshakeTimeout = 30s
    getPeersInterval = 2m
    maxConnections = 30
    connectionTimeout = 1s
    peerEvictionInterval = 1h
}
```

`allowLocal` controls P2P access for local addresses. It has no effect on the REST API bind address.

## NTP Configuration

Keep the host clock synchronized using the operating system's time service. The v6.0.8 reference configuration has no `scorex.ntp` section.
