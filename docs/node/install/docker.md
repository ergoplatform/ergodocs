# Docker

These examples use the [v6.0.8 image](https://hub.docker.com/r/ergoplatform/ergo/tags) on mainnet. Use either the standalone command or Compose. Only one node should have a given data directory open at a time.

Create `ergo.conf` in your working directory and replace the placeholder with a [locally generated API key hash](conf.md#rest-api-settings). The REST service needs to listen on the container network interface for port forwarding to work. [Publish port 9053 on the host's loopback interface](https://docs.docker.com/engine/network/port-publishing/) and keep untrusted containers off the node's network.

```conf
scorex.restApi {
  bindAddress = "0.0.0.0:9053"
  apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
}
```

The [image](https://github.com/ergoplatform/ergo/blob/v6.0.8/Dockerfile) runs as UID `9052`. On Linux, prepare a **new** directory for the data with `sudo install -d -m 0750 -o 9052 -g 9052 .ergo`. For existing data, check the mount path, permissions and backups before switching images. The container user needs write access to the data directory and read access to `ergo.conf`.

```bash
docker run --rm \
  -p 9030:9030 \
  -p 127.0.0.1:9053:9053 \
  -v "$PWD/.ergo:/home/ergo/.ergo" \
  -v "$PWD/ergo.conf:/etc/ergo.conf:ro" \
  ergoplatform/ergo:v6.0.8 --mainnet -c /etc/ergo.conf
```

Check `http://127.0.0.1:9053/info` from the host. Port `9030` accepts incoming peer connections. Omit that mapping if you only want outbound connections.

## Docker Compose

Save this as `compose.yaml` beside `ergo.conf` and the prepared `.ergo` directory.

```yaml
services:
  node:
    image: ergoplatform/ergo:v6.0.8
    command: ["--mainnet", "-c", "/etc/ergo.conf"]
    volumes:
      - ./.ergo:/home/ergo/.ergo
      - ./ergo.conf:/etc/ergo.conf:ro
    ports:
      - "127.0.0.1:9053:9053"
      - "9030:9030"
    restart: unless-stopped
    environment:
      _JAVA_OPTIONS: "-Xms1g -Xmx4g"
    logging:
      options:
        max-size: "10m"
        max-file: "3"
```

```bash
docker compose config --quiet
docker compose up -d
docker compose logs --tail 200 -f node
```

`-Xmx4g` limits the Java heap. Allow additional memory for the JVM and database. The [v6.0.8 Dockerfile](https://github.com/ergoplatform/ergo/blob/v6.0.8/Dockerfile) sets `_JAVA_OPTIONS` when building the image, so changing `MAX_HEAP` alone at runtime leaves those JVM flags unchanged. This example sets no container CPU or memory limit.

## Running other versions

Choose a published tag and replace `v6.0.8` in the image name. Review [upgrade and rollback guidance](upgrades.md) before reusing existing data. For testnet, use `--testnet`, a separate data directory, a testnet configuration and [the testnet port mappings](testnet-resources.md#port-reference). Update both the container's REST bind port and the host's loopback mapping.
