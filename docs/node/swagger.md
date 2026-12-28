---
tags:
  - Swagger
  - Node
  - API
  - REST API
  - UI
  - RPC Endpoints
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/api/openapi.yaml
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.1
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.4
  - https://github.com/ergoplatform/ergo/pull/2459
  - https://github.com/ergoplatform/ergo/pull/2235
  - https://github.com/ergoplatform/ergo/pull/2222
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.9
---

# Swagger UI for Ergo Node

The Ergo node provides a REST API accessible via HTTP for interaction and control. The full API specification, following the OpenAPI standard, is available [here](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/api/openapi.yaml). When the node is running, a user-friendly Swagger UI interface for exploring and interacting with the API is typically available at `127.0.0.1:9053/swagger` (assuming default port settings).

Browse the [Node API Reference](openapi.md) or [Interactive Schema](swagger_api.md) for routes and request formats. Match the specification version to the node you use.

> Note: `127.0.0.1` refers to your local machine (localhost).

The Swagger UI allows you to perform advanced operations that might not be available through graphical wallet interfaces, such as:

1. Creating non-standard transactions with [registers](registers.md) and context variables.
2. Issuing tokens through transactions.
3. Creating transactions that use specific boxes as inputs.

## Accessing the API

Once the node is running, the API endpoints are typically accessible at `127.0.0.1:9053` (the default API port, distinct from the P2P port 9030).

For read-only examples, [ErgoScan’s public Swagger UI](https://node.ergoscan.me/swagger) exposes node endpoints over HTTPS. Wallet routes are disabled and [rate limits](https://api.ergoscan.me/docs#limits) apply. Keep API keys and wallet operations on your own trusted node.

For protected routes, send the original node API key in the `api_key` HTTP header. The node stores its BLAKE2b-256 hash in [`scorex.restApi.apiKeyHash`](conf.md#rest-api-settings). The API key, wallet encryption password and mnemonic are different secrets. Never enter a recovery phrase in the authorization dialog.

## Authorization Process via Swagger UI

1. Open your trusted local node's Swagger UI at `http://127.0.0.1:9053/swagger`.
2. Choose **Authorize** and enter your original API key in the **Value** field.
3. Select **Authorize**, then **Close**.
4. Try `GET /wallet/status`. A successful response confirms that the node accepted the key. Check `isInitialized` and `isUnlocked` separately.

The dialog can accept a value before the server checks it. If a protected request fails authorization, check the node address, the supplied key and the hash in the active configuration. Restart the node after changing that configuration. Authorization failures do not require a blockchain resync.

## Main Methods

Here are some of the main methods you can use:

- `/wallet/init` and `/wallet/restore`: Initialize a new wallet (generates a secret mnemonic phrase) or restore an existing wallet from its mnemonic phrase.
- `POST /wallet/unlock`: Unlock the wallet with its encryption password when `GET /wallet/status` reports `isUnlocked: false`.
- `GET /wallet/lock`: Lock the wallet after use. Confirm the change with `GET /wallet/status`.
- `/wallet/payment/send`: Send a simple payment transaction.
- `/wallet/status`: Get the current status of the wallet (locked/unlocked).
- `/wallet/deriveNextKey`: Derive the next key/address according to the EIP-3 derivation path.
- `/wallet/balances`: Get the wallet's overall ERG and token balances across all tracked addresses.
- `/wallet/transactions`: Get a list of transactions relevant to the wallet's addresses.

## Operator Route Groups

Current OpenAPI groups are useful for different operator jobs:

| Job | Routes |
| --- | --- |
| Health and sync checks | `/info`, `/peers/syncInfo`, `/peers/status`, `/blockchain/indexedHeight` |
| Block and header inspection | `/blocks`, `/blocks/at/{blockHeight}`, `/blocks/{headerId}`, `/blocks/lastHeaders/{count}` |
| Transaction submission and dry-runs | `/transactions`, `/transactions/bytes`, `/transactions/check`, `/transactions/checkBytes` |
| Mempool visibility | `/transactions/unconfirmed`, `/transactions/unconfirmed/transactionIds`, `/transactions/poolHistogram`, `/transactions/waitTime` |
| UTXO lookup | `/utxo/byId/{boxId}`, `/utxo/withPool/byId/{boxId}`, `/utxo/getBoxesBinaryProof` |
| Wallet operations | `/wallet/status`, `/wallet/unlock`, `/wallet/boxes`, `/wallet/transaction/sign`, `/wallet/payment/send` |
| External scans | `/scan/register`, `/scan/listAll`, `/scan/unspentBoxes/{scanId}`, `/scan/spentBoxes/{scanId}` |
| Indexed history | `/blockchain/transaction/...`, `/blockchain/box/...`, `/blockchain/token/...`, `/blockchain/balance` |

Indexed history routes require an [unpruned node with `ergo.node.extraIndex = true`](indexed-node.md#enable-the-index). Wallet and node-control routes require the plain API key in the `api_key` header; the config stores only the Blake2b hash.

Node v6.0.4 rejects invalid API inputs earlier: out-of-range `/blocks/chainSlice` requests, invalid scan IDs, wrong-length modifier, box, or token IDs, and malformed secret-proof-hint hex return errors instead of reaching deeper node logic. Public mining and script routes remain public even if older generated OpenAPI material showed incorrect security annotations. The release also fixes the `CommitmentWithSecret` schema indentation in `openapi.yaml`.

The `PopowHeader` schema now matches the node encoder and decoder: `header`, `interlinks`, and `interlinksProof` are required. `interlinksProof` is a `BatchMerkleProof` containing indexed leaf digests and proof nodes with their side. Clients generated from an older OpenAPI file may omit this required proof field and should refresh against the v6.0.4 schema.

Check the [v6.0.9 schema](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/api/openapi.yaml) when generating clients. In particular,

- `GET /utils/seed/{length}` accepts 0 through 1,024 bytes. The response is hex-encoded.
- `ErgoAddress` allows up to 6,400 characters. The ErgoTree-to-address routes allow 8,192 hex characters. The compile and execute requests allow 32,768 characters in `source` and `script` respectively.
- For script execution the node replaces the requested `costLimit` with its configured maximum transaction cost.
- `PowSolutionsRequest` requires the nonce `n`. For Autolykos V2, `pk`, `w` and `d` may be omitted when the node uses the miner key from the selected candidate.

### Blockchain Box Queries

Current node API versions expose unspent-box lookup routes under `/blockchain/box/unspent/...` for token ID, address, template hash, and ErgoTree queries. These routes support pagination and sorting through `offset`, `limit`, and `sortDirection`.

When `includeUnconfirmed=true`, results can include boxes created by transactions in the mempool. When `excludeMempoolSpent=true`, boxes already spent by mempool transactions are filtered out of the result. Use both flags when you need a wallet- or dApp-facing view that reflects pending mempool spends as well as confirmed UTXO state.

The unconfirmed transaction routes now also expose richer box data for mempool transactions. In particular, unconfirmed input lookup can use both state and pool data to return full input boxes with proof data where available.

Since node v6.0.6, `GET /transactions/unconfirmed`, `GET /transactions/unconfirmed/byTransactionId/{txId}`, and `POST /transactions/unconfirmed/byErgoTree` include an optional `cost` field: the validation cost recorded when the transaction entered the mempool. It is `null` on digest-state nodes and for transactions restored by rollback before revalidation. Clients that support older nodes should also tolerate the field being absent.

Node `v6.0.1` included the indexed block endpoints and richer unconfirmed-input API work. Development discussion around that release also called out a follow-up need for mempool-aware options on newer indexed transaction lookups such as `/blockchain/transaction/byId`.

### Indexed Block Queries

When `extraIndex = true`, recent node API versions also expose indexed block lookups:

- `GET /blockchain/block/byHeaderId/{headerId}`
- `POST /blockchain/block/byHeaderIds`

These return indexed block data with the header, resolved indexed transactions, height, and block-transaction section size. If the node cannot resolve all indexed transaction bodies for a requested block, that block is omitted from the multi-block response rather than returned partially.

### Example: Deriving Addresses

Authorize on your local node and unlock the wallet. Select `POST /wallet/deriveKey` and choose **Try it out**. To derive the first [EIP-3 address](keys.md), supply the complete JSON object.

```json
{"derivationPath": "m/44'/429'/0'/0/0"}
```

Choose **Execute** and check the returned `address`. The node tracks derived addresses. Use `GET /wallet/addresses` to see the current list.

## Indexed API Recovery

The v6.0.9 OpenAPI specification defines `ExtraIndexRecovering`: affected `/blockchain/...` reads return HTTP `503` and `Retry-After` while the extra-index checkpoint is off the selected full chain or a rollback remains pending. Retry after the advertised delay and check `/blockchain/indexedHeight` and node logs. This response describes temporary index readiness, not a missing box, an empty balance, or an API-key failure. See [Indexed Node API](indexed-node.md).
