---
tags:
  - Indexed Node
  - Node
  - API
  - Blockchain
  - Explorer
owner: docs
last_reviewed: 2026-12-24
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/api/openapi.yaml
      - src/main/resources/application.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
---

# Indexed Node API

An indexed Ergo node serves historical blocks, transactions, boxes, tokens and balances under `/blockchain`. These examples follow the [v6.0.8 routes](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/BlockchainApiRoute.scala) and [JSON encoders](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/ApiExtraCodecs.scala). Check [Swagger UI](swagger.md#accessing-the-api) on your own node for the installed version. The [v5.0.15 reference](openapi.md) documents an older version.

## Enable the Index

Use an unpruned node for the extra index. The [v6.0.8 settings reader](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L189-L190) rejects `extraIndex = true` if [`ergo.node.blocksToKeep` is nonnegative or `ergo.node.utxo.utxoBootstrap` is enabled](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/settings/NodeConfigurationSettings.scala#L61). The defaults `blocksToKeep = -1` and `utxo.utxoBootstrap = false` are compatible.

If the node has already discarded blocks, changing those settings cannot restore its history. Use a separate node with full history for indexed queries.

On an unpruned node, set the following option in `ergo.conf` and restart the [node](install.md).

```conf
ergo {
  node {
    extraIndex = true
  }
}
```

The extra index stores transactions, boxes, addresses, tokens, and contract-template indexes for `/blockchain/...` routes. It increases storage and indexing work, so enable it intentionally for API-serving nodes, watchers, explorers, and dApps that need historical lookup.

Track index progress with:

```http
GET /blockchain/indexedHeight
```

Do not treat node sync height and indexed height as the same signal. During startup or catch-up, the node can know the chain tip while indexed history is still behind.

## Recovery and Temporary Unavailability

In v6.0.8, affected indexed reads return HTTP `503` with a `Retry-After` header while an extra-index checkpoint is off the selected full chain or a rollback remains pending. This protects readers from inconsistent indexed data. Keep polling `/blockchain/indexedHeight`, compare `indexedHeight` with `fullHeight`, and inspect node logs. Honor the retry delay rather than treating the response as an empty history or deleting the index. Ordinary catch-up and checkpoint recovery are different conditions; a height lag alone is not the definition of this error.

## Indexed Route Map

| Need | Route family |
| --- | --- |
| Indexed height | `GET /blockchain/indexedHeight` |
| Blocks | `GET /blockchain/block/byHeaderId/{headerId}`, `POST /blockchain/block/byHeaderIds` |
| Transactions | `GET /blockchain/transaction/byId/{txId}`, `GET /blockchain/transaction/byIndex/{txIndex}`, `POST /blockchain/transaction/byAddress`, `GET /blockchain/transaction/range` |
| Boxes | `GET /blockchain/box/byId/{boxId}`, `GET /blockchain/box/byIndex/{boxIndex}`, `GET /blockchain/box/byTokenId/{tokenId}`, `POST /blockchain/box/byAddress`, `POST /blockchain/box/byErgoTree`, `GET /blockchain/box/range` |
| Unspent boxes | `GET /blockchain/box/unspent/byTokenId/{tokenId}`, `POST /blockchain/box/unspent/byAddress`, `GET /blockchain/box/unspent/byTemplateHash/{hash}`, `POST /blockchain/box/unspent/byErgoTree` |
| Contract templates | `GET /blockchain/box/byTemplateHash/{hash}`, `GET /blockchain/box/unspent/byTemplateHash/{hash}` |
| Tokens and balances | `GET /blockchain/token/byId/{tokenId}`, `POST /blockchain/tokens`, `POST /blockchain/balance` |

## Methods

For the shell examples, set the base URL once. They use `curl` and `jq`. The examples read only public chain data and require no wallet key.

```bash
api=http://127.0.0.1:9053/blockchain
```

List routes that support pagination default to `offset=0` and `limit=5`. A range returns IDs. Address and ErgoTree history pages return an object with `items` and `total`. Unspent queries return an array. For an address or ErgoTree POST, send a **JSON string** as the entire body. The examples use `jq -Rn --arg` to quote it correctly.

### GET /blockchain/indexedHeight

```bash
curl -fsS "$api/indexedHeight"
```

A node that has indexed through the latest full block it knows can return the following. Also check that the node itself is synced.

```json
{
  "indexedHeight": 1945241,
  "fullHeight": 1945241
}
```

### GET /blockchain/transaction/byId/{txId}

Use a transaction ID from the range endpoint to avoid copying a placeholder. The response includes `id`, `blockId`, `inclusionHeight`, `numConfirmations`, `inputs`, `dataInputs` and `outputs`.

```bash
tx_id=$(curl -fsS "$api/transaction/range?offset=0&limit=1" | jq -er '.[0]')
curl -fsS "$api/transaction/byId/$tx_id"
```

### GET /blockchain/transaction/byIndex/{txIndex}

```http
GET /blockchain/transaction/byIndex/1234
```

This returns the same transaction format as `byId`. Use the transaction's `globalIndex`. Its `index` field is its position within one block.

### POST /blockchain/transaction/byAddress

Set `address` to a valid address for the node's network. To try the example with public chain data, use the `address` returned by [a box lookup](#get-blockchainboxbyidboxid).

```bash
curl -fsS "$api/transaction/byAddress?offset=0&limit=10" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg address "$address" '$address')"
```

Read transactions from `items`. The `total` field counts matching transactions across all pages.

### GET /blockchain/transaction/range

```http
GET /blockchain/transaction/range?offset=0&limit=2
```

The response is an array of transaction IDs, newest first. Use `offset` to skip records and `limit` to set the page size. These parameters count transactions, not block heights.

### GET /blockchain/box/byId/{boxId}

```bash
box_id=$(curl -fsS "$api/box/range?offset=0&limit=1" | jq -er '.[0]')
box=$(curl -fsS "$api/box/byId/$box_id")
address=$(printf '%s' "$box" | jq -er '.address')
tree=$(printf '%s' "$box" | jq -er '.ergoTree')
printf '%s\n' "$box" | jq .
```

Indexed boxes include `boxId`, `value` in nanoERGs, `assets`, `ergoTree`, `address`, `inclusionHeight` and `globalIndex`. A spent box can still be found here. Check `spentTransactionId` for a confirmed spend. For the current UTXO set, use [`GET /utxo/byId/{boxId}`](openapi.md#getboxbyid).

### GET /blockchain/box/byIndex/{boxIndex}

```http
GET /blockchain/box/byIndex/1234
```

Use the box's `globalIndex`. The `index` field is its output position in the transaction that created it.

### POST /blockchain/box/byAddress

```bash
curl -fsS "$api/box/byAddress?offset=0&limit=10" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg address "$address" '$address')"
```

The `items` array can contain spent and unspent boxes. Check `total` to decide whether to request another page.

### POST /blockchain/box/unspent/byAddress

```bash
curl -fsS "$api/box/unspent/byAddress?offset=0&limit=10&excludeMempoolSpent=true" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg address "$address" '$address')"
```

This returns an array of unspent boxes. Use `excludeMempoolSpent=true` to omit boxes spent by pending transactions and `includeUnconfirmed=true` to include pending outputs. Both switches default to `false`. Set `sortDirection` to `asc` or `desc` (default).

### GET /blockchain/box/range

```http
GET /blockchain/box/range?offset=0&limit=2
```

Returns an array of box IDs. Fetch an individual box with `GET /blockchain/box/byId/{boxId}`.

### POST /blockchain/box/byErgoTree

Use the serialized `ergoTree` hex string from the [box lookup](#get-blockchainboxbyidboxid). This matches the complete script. The template-hash routes in the [route map](#indexed-route-map) match a template instead.

```bash
curl -fsS "$api/box/byErgoTree?offset=0&limit=10" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg tree "$tree" '$tree')"
```

The response contains `items` and `total`.

### POST /blockchain/box/unspent/byErgoTree

```bash
curl -fsS "$api/box/unspent/byErgoTree?offset=0&limit=10&excludeMempoolSpent=true" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg tree "$tree" '$tree')"
```

This returns an array of unspent boxes and accepts the same mempool switches as the unspent address query.

### GET /blockchain/token/byId/{tokenId}

Replace `{tokenId}` with the token ID from a box's `assets` array.

```http
GET /blockchain/token/byId/{tokenId}
```

The token record includes `id`, `boxId`, `emissionAmount`, `name`, `description` and `decimals`. For several tokens, send a JSON array of token ID strings to `POST /blockchain/tokens`.

### POST /blockchain/balance

```bash
curl -fsS "$api/balance" \
  -H 'Content-Type: application/json' \
  --data "$(jq -Rn --arg address "$address" '$address')"
```

Each balance object has a `nanoErgs` value and a `tokens` array. In v6.0.8, [the node sums mempool outputs](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/BlockchainApiRoute.scala#L475-L494) to the address for `unconfirmed`. It does not deduct pending spends. Adding `confirmed` and `unconfirmed` can therefore double-count funds, for example when change returns to the same address. To check individual boxes, use the unspent query above with `excludeMempoolSpent=true`.

An address without any funds or pending activity returns the following.

```json
{
  "confirmed": {"nanoErgs": 0, "tokens": []},
  "unconfirmed": {"nanoErgs": 0, "tokens": []}
}
```

For an application that uses these endpoints, see [Indexed Node Explorer](https://github.com/Luivatra/indexed-node-explorer).
