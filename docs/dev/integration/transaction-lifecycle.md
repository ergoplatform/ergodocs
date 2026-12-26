# Transaction Lifecycle

A typical Ergo payment moves through four well‑defined stages. Follow them in order to keep code, wallets, and monitoring tools predictable.

1. **Address creation** – pick or derive addresses for deposits and change
2. **Unsigned composition** – gather inputs, craft outputs, and set the fee
3. **Signature** – sign with the node wallet or an offline keystore
4. **Broadcast & confirmation tracking** – publish the JSON and watch the mempool

Each section links to demo code, REST calls, and common hazards.

---

## 1  Address Creation

[EIP-3](https://github.com/ergoplatform/eips/blob/master/eip-0003.md) uses the path `m/44'/429'/account'/0/index`. The first address is `m/44'/429'/0'/0/0`. Use branch `0` for both deposits and change. A wallet that follows EIP-3 can miss funds sent to BIP-44's internal branch `1`.

For change, select an address controlled by the wallet and verify the `changeAddress` returned by `GET /wallet/status`. Record the derivation path for each deposit address.

### 1.1 Programmatic derivation (preferred)

| Language       | Library                   | Quick link                                                                                                                         |
| -------------- | ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Java / Kotlin  | **ergo‑appkit**           | [`AddressGenerationDemo.java`](https://gist.github.com/kushti/70dcfa841dfb504721f09c911b0fc53d)                                    |
| Java utilities | **ergo‑simple‑addresses** | [https://github.com/kushti/ergo-simple-addresses](https://github.com/kushti/ergo-simple-addresses)                                 |
| Java backend   | **ergo‑wallet**           | [Maven Central (Scala 2.12)](https://central.sonatype.com/artifact/org.ergoplatform/ergo-wallet_2.12) |
| Rust / WASM    | **sigma‑rust**            | [Extended public keys](https://github.com/ergoplatform/sigma-rust/blob/e8689340518030c023ab8ba0bfd831ab6682512e/ergo-lib/src/wallet/ext_pub_key.rs) |
| JS / TS        | **ergo‑lib‑wasm**         | [Address generation demo](https://github.com/ergoplatform/sigma-rust/blob/e8689340518030c023ab8ba0bfd831ab6682512e/bindings/ergo-lib-wasm/examples/address-generation-demo/index.ts) |
| Go             | **ergo‑lib‑go**           | [https://github.com/sigmaspace-io/ergo-lib-go](https://github.com/sigmaspace-io/ergo-lib-go)                                       |
| Go (archived) | **ergo‑golang** | [Historical source](https://github.com/pepenger/ergo-golang) |

Validate the destination network and [address type](address.md). A service may restrict withdrawals to P2PK as a product policy. Ergo also supports script addresses.

### 1.2 Node wallet derivation

[`GET /wallet/deriveNextKey`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) derives a new key each time it succeeds. Use your own unlocked node. In an interactive Bash terminal, enter the [API key](swagger.md#accessing-the-api) at the hidden prompt. This example uses [curl 7.55 or newer](https://curl.se/docs/manpage.html#-H) to read the header from standard input.

```bash
(
  set +x
  IFS= read -rsp "Node API key: " key || exit 1
  printf '\n' >&2
  [ -n "$key" ] || exit 1
  printf 'api_key: %s\n' "$key" | curl --disable --fail --silent --show-error \
    --header @- "http://127.0.0.1:9053/wallet/deriveNextKey"
)
```

Store the returned `address` and `derivationPath`. If a request times out, check `GET /wallet/addresses` before requesting another key.

---

## 2  Unsigned Composition

A raw transaction selects inputs, defines outputs, and declares a fee. No cryptographic proof appears yet.

### 2.1 Input selection (UTXO lookup)

* Explorer: [`GET /api/v1/boxes/unspent/byAddress/{address}`](https://api.ergoplatform.com/api/v1/docs/openapi)
* Local node with authentication: `GET /wallet/boxes/unspent`

### 2.2 Binary bytes for each box

```bash
curl --fail "http://127.0.0.1:9053/utxo/byIdBinary/${BOX_ID:?Set BOX_ID}"
```

Use the resulting `bytes` in `inputsRaw`.

### 2.3 Mempool exclusion

Use [the node's mempool API](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/TransactionsApiRoute.scala) to check candidate inputs. `GET /transactions/unconfirmed/inputs/byBoxId/{boxId}` looks for an unconfirmed spend of one box. `POST /transactions/unconfirmed/byErgoTree` takes a hex-encoded ErgoTree as a JSON string and finds matching transactions. `GET /transactions/unconfirmed` returns a page of results, with `offset` and `limit`.

Reserve selected inputs in your application as well. A mempool lookup cannot prevent two concurrent withdrawals from choosing the same input.

### 2.4 Batch withdrawals

One transaction may pay many users:

1. Collect pending payouts.
2. Create one output per user.
3. Send the remainder to the change address.

### 2.5 Fee rule

A node checks the [total fee](min-fee.md) for the transaction. It does not charge a separate minimum fee for each input. The [v6.0.8 node configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) defaults to `ergo.wallet.defaultTransactionFee = 1000000` nanoERGs (0.001 ERG) and `ergo.node.minimalFeeAmount = 1000000` for local mempool admission. Check your node's settings and network conditions. A larger fee cannot make an oversized transaction valid.

---

## 3  Signature

### 3.1 One‑call node workflow

These [wallet routes](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) require authentication and an unlocked wallet. Both sign **and broadcast**. Skip the separate broadcast step if either succeeds.

| Route | JSON request body |
| --- | --- |
| `POST /wallet/payment/send` | An [array of payments](withdraw.md#step-4-making-a-transaction-to-spend-your-reward). The node adds the fee. |
| `POST /wallet/transaction/send` | An object with `requests`, an explicit `fee` and optional `inputsRaw`. See the [manual input example](dust-collection.md). |

For `/wallet/transaction/send`, `/wallet/transaction/generate` and `/wallet/transaction/generateUnsigned`, omitting `fee` means the [request builder](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/requests/RequestsHolder.scala) adds no fee output. A transaction below the node's minimum fee can be rejected.

Review the inputs, recipient addresses, amounts, tokens, change and fee before authorizing a payment. Use `POST /wallet/transaction/generateUnsigned` to prepare a transaction for inspection without broadcasting it.

### 3.2 Offline workflow

1. Build the transaction on the online machine and gather the boxes and chain context your signing tool requires. A list of box IDs alone cannot tell an offline signer what those boxes contain.
2. Transfer the signing request in the format your wallet supports. For example, [AppKit](https://github.com/ergoplatform/ergo-appkit/blob/1163a97d21bf74bde5c341dc6382f7bc000d7368/lib-api/src/main/java/org/ergoplatform/appkit/ErgoProver.java#L79-L81) provides `reduce` and `signReduced`. The [node signing route](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala#L231-L254) accepts serialized spending and data boxes when supplied with the transaction. These formats are different.
3. On the offline device, independently check the inputs, destinations, token IDs and quantities, change and total fee against the intended payment. Stop if the device cannot show the details needed to verify it.
4. Sign with the wallet that satisfies the spending conditions. Keep recovery material and private keys on the offline side. Return only the signed transaction or the wallet's response.
5. Complete the transaction in the online wallet if needed. Submit it once through a trusted node and monitor its ID. See [cold wallet workflows](cold-wallet.md).

---

## 4  Broadcast & Confirmation Tracking

### 4.1 Broadcast

For a transaction signed separately, save the signed JSON as `signed-tx.json`. Submit it once to your local node. Check the returned transaction ID against the one you signed.

```bash
curl --fail --show-error http://127.0.0.1:9053/transactions \
  -H "Content-Type: application/json" \
  --data-binary @signed-tx.json
```

### 4.2 Monitor

* `HEAD /transactions/unconfirmed/{txId}` checks whether **this node** has the transaction in its mempool. `GET /transactions/unconfirmed/byTransactionId/{txId}` returns its details. A missing entry can mean inclusion, eviction or that the node never received it.
* Verify inclusion using [`GET /api/v1/transactions/{txId}`](https://api.ergoplatform.com/api/v1/docs/openapi) on the explorer and check `numConfirmations`, or use [`GET /blockchain/transaction/byId/{txId}`](indexed-node.md) on a synchronized indexed node. Verify the expected outputs and amounts as well.
* Set a confirmation policy appropriate to your service. Keep tracking inclusion across reorganizations. Check the original transaction and its inputs before retrying a timed-out withdrawal.

---

## 5  Troubleshooting

| Error                                                | Cause                           | Fix                                                               |
| ---------------------------------------------------- | ------------------------------- | ----------------------------------------------------------------- |
| `Server was not able to produce a timely response …` | Slow query or input selection | Check whether the request succeeded before retrying. Review [dust collection](dust-collection.md). |
| `MaxInputsExceededError` | Too many inputs for the wallet selector | Select fewer inputs or consolidate in smaller batches. |
| `Estimated execution cost … exceeds the limit`       | Too many tiny inputs            | Split the payout or sweep dust                                    |
| `invalid length XXX of Hex data`                     | Malformed `inputsRaw`           | Provide even‑length raw hex                                       |
| `NotEnoughErgsError`                                 | `value + fee` exceeds inputs    | Add inputs or reduce outputs                                      |
| Broadcast accepted but no confirmation | Propagation delay, conflicting spend or low fee | Check `/info`, the mempool and the chain before considering a replacement. |

---

## 6  FAQ

| Question                              | Answer                                                                           |
| ------------------------------------- | -------------------------------------------------------------------------------- |
| `value` vs `assets` | `value` counts nanoERGs. `assets` holds `{tokenId, amount}` pairs. |
| `creationHeight` vs `inclusionHeight` | The transaction specifies the creation height. Inclusion height identifies the block that included it. |
| Balance including pending transactions? | `GET /wallet/balances/withUnconfirmed` |
| How is `boxId` derived? | [BLAKE2b-256 of the serialized box bytes](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoBox.scala). |
| Do boxes expire? | After 1,051,200 blocks a box becomes eligible for [storage rent](rent.md). It does not disappear automatically. |
| Wallet port? | The wallet shares the node REST API, normally `9053` on mainnet and `9052` on testnet. Keep it private. |

---

Return to the [Node & Wallet Configuration](guide.md) page and confirm the infrastructure settings.
