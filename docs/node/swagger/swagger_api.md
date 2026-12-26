---
title: Ergo Node API Interactive Schema
description: Browse request parameters, bodies, responses, and models from the versioned Ergo node OpenAPI snapshot.
owner: docs
---

<span id="swagger-api"></span>

# Node API Interactive Schema

This viewer uses the same checked-in specification as the [Node API Reference](openapi.md). Check its version against your node before implementing a client.

Use this page to browse request and response schemas. To **execute** requests, open `/swagger` on your own node, such as `http://127.0.0.1:9053/swagger`; see [API Access and Authentication](swagger.md#accessing-the-api). The download defaults to the local mainnet API at `http://127.0.0.1:9053`. Keep your API key and wallet data out of this viewer and other sites.

[Download the OpenAPI YAML](openapi.yaml) for client generation or local inspection. In this v5.0.15 snapshot, the [UTXO lookup](openapi.md#getboxbyid) keeps the name `getBoxById`. The [indexed lookup](openapi.md#getindexedboxbyid) uses `getIndexedBoxById` so client generators can distinguish the two methods. Both request paths are unchanged.

For [indexed ErgoTree queries](https://github.com/ergoplatform/ergo/blob/v5.0.15/src/main/scala/org/ergoplatform/http/api/BlockchainApiRoute.scala#L297-L326), the unspent endpoint returns an array. The history endpoint wraps its results in `items` and includes a `total`. For `POST /wallet/boxes/collect`, send [`targetAssets`](https://github.com/ergoplatform/ergo/blob/v5.0.15/src/main/scala/org/ergoplatform/nodeView/wallet/requests/BoxesRequest.scala) as a token ID to amount map. The [response](https://github.com/ergoplatform/ergo/blob/v5.0.15/src/main/scala/org/ergoplatform/nodeView/wallet/models/CollectedBoxes.scala) separates selected boxes from change.

The schema also corrects the response nesting for `GET /utxo/getSnapshotsInfo`, the `availableManifests` map, and the `type` and `secret` properties of commitments. It uses the node’s JSON object format for wallet change addresses and private key requests. The [reference notes](openapi.md) link to the node code for these corrections.

!!swagger openapi.yaml!!
