# Explorer

## Intro

An Explorer combines a validating node, an indexer, a query API and a browser frontend. The [Explorer backend](https://github.com/ergoplatform/explorer-backend/tree/10.0.0) has separate services for confirmed and unconfirmed transactions.

| Module | Role |
| --- | --- |
| `chain-grabber` | Reads blocks from the node and indexes chain data in PostgreSQL. |
| `explorer-api` | Serves indexed data over HTTP. |
| `utx-tracker` | Tracks unconfirmed transactions in the node's mempool. |
| `utx-broadcaster` | Relays submitted transactions to configured peers. |

## Sources

- [Explorer backend release](https://github.com/ergoplatform/explorer-backend/releases/tag/10.0.0)
- [Explorer frontend](https://github.com/ergoplatform/explorer-frontend)

## Resources

- [Explorer stack](explorer-stack.md)
- [Chain Grabber on Raspberry Pi](rpi-blockchain-explorer.md)
- [Ergo Nix Toolkit](https://github.com/ergoplatform/ergo-nix)
- [Ergo Bootstrap](https://github.com/ergoplatform/ergo-bootstrap)
- [ergo-setup](https://github.com/abchrisxyz/ergo-setup)

## Running your own instance of Explorer

For local development, start with the [manual setup](#manual-instance) below. The following steps extend a running Chain Grabber with an API and web frontend. They assume the 10.0.0 backend checkout, mainnet and a dedicated local Redis instance.

<a id="creating-env-files"></a>

### Configure the services

From the backend checkout root, copy the module settings into the private directory created during Chain Grabber setup. Review any existing files before overwriting them.

```bash
for service in explorer-api utx-tracker utx-broadcaster; do
  cp -i "modules/$service/src/main/resources/application.conf" "$HOME/.config/ergo-explorer/$service.conf"
  chmod 600 "$HOME/.config/ergo-explorer/$service.conf"
done
```

Edit the copies. Preserve each module's remaining settings. The applications accept the path to the file as their first argument.

- In `explorer-api.conf` and `utx-tracker.conf`, set `db.url`, `db.user` and `db.pass` to match Chain Grabber. Use a dedicated database role and keep the password out of the frontend and Git.
- In `explorer-api.conf`, set `http.host = "127.0.0.1"` and `http.port = 8080`. Set `redis-cache.url` to the same cache URL as Chain Grabber. The upstream [API configuration](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/modules/explorer-api/src/main/resources/application.conf) uses port 6380 for this setting.
- For mempool tracking or broadcasting, point `network.master-nodes` in the tracker and broadcaster configurations at your own node. Set `redis.url` consistently in the API and broadcaster. This setting is separate from `redis-cache.url`.

### explorer-backend

Build the services you need. For example, to package the API as an executable JAR, run

```bash
sbt explorer-api/assembly
```

Use the generated JAR path printed by sbt. To include unconfirmed transactions or broadcasting, build `utx-tracker/assembly` and `utx-broadcaster/assembly` separately. The [build definition](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/build.sbt) sets a different main class for each service.

### Booting

Set `api_jar` to the API assembly path from the previous step. In a separate terminal from Chain Grabber, run

```bash
java -jar "${api_jar:?Set api_jar to the Explorer API assembly path}" "$HOME/.config/ergo-explorer/explorer-api.conf"
```

From another terminal, check the API before starting the frontend.

```bash
curl --fail --show-error http://127.0.0.1:8080/api/v1/info
```

For each optional service, run its own assembly with the corresponding private configuration file. Keep the node's wallet API, Redis and PostgreSQL off the public network.

### explorer-frontend

The [frontend project](https://github.com/ergoplatform/explorer-frontend#custom-config) has its own build. Use the project's lockfile and `build` script to produce the static site. Serve the contents of `build/` with a web server that handles client-side routes. The example assumes a local frontend at `http://127.0.0.1:3000`.

### Files

Serve the following JavaScript at `/config/app.config.js` on the frontend origin. The [frontend](https://github.com/ergoplatform/explorer-frontend/blob/master/src/config/environment.ts) appends `/api/v1` to `apiBaseUrl`. The legacy `apiUrl` includes its versioned path.

```javascript
window.__APP_CONFIG__ = {
  apiBaseUrl: "http://127.0.0.1:8080",
  apiUrl: "http://127.0.0.1:8080/api/v0",
  alternativeLogo: false,
  environments: [
    { name: "Mainnet", url: "http://127.0.0.1:3000" }
  ]
};
```

Check in the browser's network panel that the configuration loads and API requests go to your server. For remote users, use an HTTPS origin reachable from their browsers. A loopback URL points to the visitor's own machine. Use a same-origin reverse proxy or explicitly allow the frontend origin for cross-origin requests.

## Manual Instance

<a id="prerequsites"></a>

### Prerequisites

Follow the [Chain Grabber setup](rpi-blockchain-explorer.md) for the JDK, sbt, PostgreSQL role, schema and Redis cache. The same backend layout applies to other Linux hosts with those prerequisites. Verify that main-chain height is increasing before diagnosing a stale API response.

### Docker Compose

The release also includes a [Compose example](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/setup/docker-compose.yaml) in `setup/`. Review the older base images, database credentials, schema and port bindings before using it. The file mounts module configuration files from the checkout. Use private mounts for your edited settings. Inside containers, connect to PostgreSQL and Redis by their Compose service names, `postgres` and `redis`. A loopback address reaches only the current container.

Bind the API to the container interface and publish it to host loopback only, for example `127.0.0.1:8080:8080`. Check the edited Compose configuration from the repository root before building anything.

```bash
docker compose -f setup/docker-compose.yaml config --quiet
```
