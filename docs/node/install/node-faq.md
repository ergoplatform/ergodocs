---
owner: docs
last_reviewed: 2026-12-28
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

Storage depends on your [node mode](modes.md), the history retained and any extra indexes. Use a fast SSD and leave room for growth. The [Raspberry Pi guide](pi.md) covers a small-device setup.

If you use `-Xmx4G`, the Java heap can grow to 4 GiB. Leave additional RAM for the JVM and operating system.

### Can I use a snapshot in Digest mode?

No. The [v6.0.9 settings checks](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L176-L178) reject `ergo.node.utxo.utxoBootstrap = true` with Digest state. Use a [pruned UTXO node](pruned-full-node.md) for snapshot bootstrap. For [Digest mode](light-full-node.md), leave UTXO bootstrap disabled and configure [header synchronization](conf-node.md#nipopow-bootstrap) separately.

## Running the Node

### API Commands

### /node/shutdown

Use the local node panel or send `POST /node/shutdown` to the local REST API with the [configured API key](conf.md#rest-api-settings) in the `api_key` header. For a service managed by systemd, stop the unit with `sudo systemctl stop node.service`. Allow the node to finish writing its state before restarting.

Please refer to the section on [swagger](swagger.md) for more information.

### Security

Keep the REST API private even when the node accepts incoming P2P connections. Follow the [node hardening guide](hardening.md) and verify the bind address and firewall rules.

- The `ergo.conf` file must never be made public.
- Sensitive API methods require a security token that should not be transmitted over untrusted channels.
- Restrict access to the Ergo REST API to known hosts only. Specifically, the API should not be accessible from the Internet.

### Compiling from Source

Follow the [source build guide](build-from-source.md) to select a release tag and run `sbt assembly`.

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
WorkingDirectory=/var/lib/ergo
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
