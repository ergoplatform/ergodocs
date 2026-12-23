# Node Quick Start

<span id="install-script"></span>

Use the reference client release to start a mainnet node. The former one-line installer is unavailable.

1. Install [Java 11](https://adoptium.net/temurin/releases/?version=11) and confirm the runtime with `java -version`.
2. Download the JAR and its matching `.sha256` file from the [latest stable release](https://github.com/ergoplatform/ergo/releases/latest). [Verify the file](manual.md#preparing-your-environment) and save it as `ergo.jar`.
3. Create [`ergo.conf`](manual.md#setting-up-your-node) in the same folder. Set a unique API key hash and bind the REST API to localhost.

To start a mainnet node with a 4 GB Java heap, run this command in that folder.

```bash
java -Xmx4G -jar ergo.jar --mainnet -c ergo.conf
```

Check synchronization at `http://127.0.0.1:9053/info`. See the platform guides for [Mac](mac.md), [Linux](linux.md), [Raspberry Pi](pi.md) or [Windows](windows.md).
