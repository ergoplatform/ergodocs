# Tutorial: Blockchain Explorer with Raspberry Pi

## How to setup the Chain-Grabber module on a Raspberry Pi device

Chain Grabber reads blocks from an Ergo node and indexes them in PostgreSQL. This walkthrough uses the [Explorer backend 10.0.0 source](https://github.com/ergoplatform/explorer-backend/tree/10.0.0) on Raspberry Pi OS. The [Explorer API and web interface](explorer_local.md) are separate components.

### Prerequisites

- Use 64-bit Raspberry Pi OS with enough SSD space for the database, indexes and their growth. Allow extra space if the node runs on the same device.
- Use a synchronized mainnet node with historical blocks available. The example assumes its REST API is on `127.0.0.1:9053`. For a different host, use a trusted private connection.
- Start with a new database. For existing installations, back up the data and check migration requirements before making changes.

### Preparing the RPi

```bash
sudo apt update
sudo apt install git postgresql redis-server
```

Keep PostgreSQL and Redis on private interfaces. This example uses a dedicated local Redis instance.

<a id="download-latest-java-version"></a>

### Select the JDK

Use a maintained JDK 11 build for your CPU architecture. The [project pins sbt 1.5.5](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/project/build.properties), which predates [sbt's support for JDK 17](https://docs.scala-lang.org/overviews/jdk-compatibility/overview.html). Check that `java -version` and `javac -version` both report the selected version.

### Download sbt

Install a launcher using the [sbt Linux instructions](https://www.scala-sbt.org/1.x/docs/Installing-sbt-on-Linux.html). Run sbt as your normal user.

<a id="download-and-unzip-precompiled-jar"></a>

### Download the source

Check out the same tag for the build, schema and configuration. Run the remaining commands from the checkout root.

```bash
git clone --branch 10.0.0 --depth 1 https://github.com/ergoplatform/explorer-backend.git explorer-backend-10.0.0
cd explorer-backend-10.0.0
```

<a id="install-postgresql"></a>

### Check PostgreSQL and Redis

```bash
pg_isready -h 127.0.0.1 -p 5432
redis-cli -h 127.0.0.1 -p 6379 ping
```

Continue when PostgreSQL accepts connections and Redis returns `PONG`.

### Setup and load database schema

Create a dedicated role and an empty database owned by that role. Choose a unique password at the prompt. Stop if a role or database of the same name already exists.

```bash
sudo -u postgres createuser --pwprompt ergo
sudo -u postgres createdb --owner=ergo explorer
```

Load the [schema](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/modules/explorer-core/src/main/resources/db/V9__Schema.sql) as the database owner. The file is called `V9__Schema.sql` in this release.

```bash
psql -X -v ON_ERROR_STOP=1 --single-transaction -h 127.0.0.1 -U ergo -d explorer \
  -f modules/explorer-core/src/main/resources/db/V9__Schema.sql
```

### Update app config

Keep secrets outside the Git checkout. Create a private directory and copy the [module configuration](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/modules/chain-grabber/src/main/resources/application.conf) there. Review any existing configuration before replacing it.

```bash
mkdir -p -m 700 "$HOME/.config/ergo-explorer"
cp -i modules/chain-grabber/src/main/resources/application.conf "$HOME/.config/ergo-explorer/chain-grabber.conf"
chmod 600 "$HOME/.config/ergo-explorer/chain-grabber.conf"
```

Edit the copy. Set `db.pass` to the role's password and adjust the following settings. Keep the remaining protocol and index settings. The sample file uses port `6380` for its cache. This setup uses the Redis instance checked above.

```conf
network.master-nodes = ["http://127.0.0.1:9053"]
db.url = "jdbc:postgresql://127.0.0.1:5432/explorer"
db.user = "ergo"
redis-cache.url = "redis://127.0.0.1:6379"
```

### Launch chain-grabber

Pass the private configuration path as the [first program argument](https://github.com/ergoplatform/explorer-backend/blob/10.0.0/modules/chain-grabber/src/main/scala/org/ergoplatform/explorer/indexer/Application.scala). The example assumes a home directory without spaces.

```bash
sbt "chain-grabber/run $HOME/.config/ergo-explorer/chain-grabber.conf"
```

### Validate

From a second terminal, query the highest indexed block on the main chain.

```bash
psql -X -h 127.0.0.1 -U ergo -d explorer \
  -c 'SELECT max(height) FROM node_headers WHERE main_chain;'
```

The result is null until a main-chain header has been stored. Check that the height increases during synchronization and approaches the node's `fullHeight` from `GET /info`. If indexing stalls, check the logs, node history, database permissions and Redis URL.
