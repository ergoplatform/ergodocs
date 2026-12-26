---
owner: docs
last_reviewed: 2026-10-21
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/mainnet.conf
  - repo: glasgowm148/ergoscripts
    branch: main
    paths:
      - misc/nginx.config
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/mainnet.conf
  - https://github.com/glasgowm148/ergoscripts/tree/main/misc/nginx.config
---

# Ergo Node FAQ & Guidelines

## General

### What benefits are there for running a node?

There is no direct financial incentive to run a node. However, doing so contributes to increasing the security of the network.

### Can nodes be viewed anywhere?

Yes, public nodes can be viewed at [ergonodes](https://ergonodes.net/). However, unless your node is hosted on a publicly accessible web-server, your node should be protected by your router.

- To run a public node, refer to this [nginx.conf](https://github.com/glasgowm148/ergoscripts/blob/main/misc/nginx.config) example.
- Be cautious when using a [remote node](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/mainnet.conf) as it can be insecure.

## Minimum Requirements

### Java

Install a current Java 11 build from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=11) for your operating system and processor. Confirm the active version in a terminal.

```bash
java -version
```

### Hardware

The only hardware requirements are ~20GB of storage for the blockchain and ~8GB of RAM for handling the sync. The node utilizes Java, so it should work across all operating systems. You can even run it on a [Raspberry Pi](pi.md).

> Note: Due to the intensive disk I/O, we recommend having 4-6GB of RAM with a fast SSD, running with the `-Xmx4G` flag on JVM9/11.

For current 6.0.x reference-node releases, mainnet protocol settings use protocol version 4. Use the latest release jar when syncing or upgrading, especially if your node relies on wallet cache or pruned-node features.

## Running the Node

### API Commands

### /node/shutdown

Use the local node panel or send `POST /node/shutdown` to the local REST API with the [configured API key](conf.md#rest-api-settings) in the `api_key` header. For a service managed by systemd, stop the unit with `sudo systemctl stop node.service`. Allow the node to finish writing its state before restarting.

Please refer to the section on [swagger](swagger.md) for more information.

### Security

Your node should be protected by your router unless it's running on a publicly accessible web-server. If you wish to host a public node, consider the following:

- The `ergo.conf` file must never be made public.
- Sensitive API methods require a security token that should not be transmitted over untrusted channels.
- Restrict access to the Ergo REST API to known hosts only. Specifically, the API should not be accessible from the Internet.

### Compiling from Source

Instead of downloading the precompiled Ergo jar, you can clone the repository and compile the jar from source using the [`sbt assembly`](https://www.scala-sbt.org/) command.

### Running as a Service

Create a service file:

```
sudoedit /etc/systemd/system/node.service
```

And enter the following content:

```
[Unit]
Description=ErgoNode Service
[Service]
User=user
WorkingDirectory=/mnt/HC_Volume_19304500/ergo
ExecStart=/usr/bin/java -Xmx4G -jar ergo.jar --mainnet -c ergo.conf
SuccessExitStatus=143
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Set `User` to the unprivileged account that owns the node files and `WorkingDirectory` to the folder containing `ergo.jar` and `ergo.conf`. Check the path to Java with `command -v java`.

Finally, enable and start the service:

```
sudo systemctl daemon-reload
sudo systemctl enable node.service
sudo systemctl start node
sudo systemctl status node
```
