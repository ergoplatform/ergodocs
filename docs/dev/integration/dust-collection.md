# Dust Collection

*Back to the main [Integration Guide](guide.md)*

Small deposits can leave a wallet with many low-value unspent boxes. Selecting and signing too many inputs at once can exceed the wallet's input limit or the network's transaction cost limit.

## Automatic Collection in the Node

The [wallet selector](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/ReplaceCompactCollectBoxSelector.scala) can add small boxes while building a payment. It runs during input selection. Restarting or scanning the wallet alone will never send a consolidation transaction.

The following [v6.0.8 defaults](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) are a starting point. Place overrides in `ergo.conf` under `ergo.wallet`. See [wallet input limits](conf-wallet.md#maximum-and-optimal-inputs).

```hocon
ergo.wallet {
  profile = "user"
  maxInputs = 100
  optimalInputs = 3
  dustLimit = null
  tokensWhitelist = null
}
```

| Key | Effect |
| --- | --- |
| `profile` | The `"exchange"` profile sizes wallet caches and Bloom filters for heavier workloads. |
| `maxInputs` | Limits the number of inputs the wallet selects. Increasing it cannot bypass validation limits. |
| `optimalInputs` | The selector can add eligible small boxes up to this target. Set it no higher than `maxInputs`. |
| `dustLimit` | When set, the [wallet scan](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/WalletScanLogic.scala) skips boxes at or below this value in nanoERGs, including boxes containing tokens. |
| `tokensWhitelist` | Leave this at `null` to disable automatic token burning. **An empty list is destructive.** See [Native assets](#native-assets-tokens). |

### Fast clean‑up for an existing dusty wallet

1. Choose an address you control and select a small batch of confirmed unspent boxes.
2. Build an unsigned self-payment. Check the fee, change, every token ID and amount, and the number of selected inputs. Reduce the batch if it exceeds cost or size limits.
3. Sign and submit only after review. [Confirm inclusion](transaction-lifecycle.md#42-monitor) and refresh the unspent list before the next batch.

## Manual Collection (fallback)

Use [your local node](swagger.md#accessing-the-api). In an interactive Bash terminal with [curl 7.55 or newer](https://curl.se/docs/manpage.html#-H), enter your API key at the hidden prompt. List confirmed wallet boxes and paginate with `offset` and `limit` as needed.

```bash
(
  set +x
  IFS= read -rsp "Node API key: " key || exit 1
  printf '\n' >&2
  [ -n "$key" ] || exit 1
  printf 'api_key: %s\n' "$key" | curl --disable --fail --silent --show-error \
    --header @- "http://127.0.0.1:9053/wallet/boxes/unspent?minConfirmations=10&limit=100"
)
```

For each selected box, retrieve `GET /utxo/byIdBinary/{boxId}`. Copy the complete hex `bytes` string into `inputsRaw`. Use `POST /wallet/transaction/generateUnsigned` for a preview. The following template assumes **two ERG-only inputs** worth 26,000,000 nanoERGs in total, a fee of 1,000,000 nanoERGs and no change. Replace both hex placeholders and the destination, then recalculate the amount from your own inputs.

```json
{
  "inputsRaw": [
    "<first serialized box hex>",
    "<second serialized box hex>"
  ],
  "fee": 1000000,
  "requests": [
    {
      "address": "<your verified wallet address>",
      "value": 25000000
    }
  ]
}
```

Check the actual outputs of the generated transaction. Use the [signing and broadcast workflow](transaction-lifecycle.md#32-offline-workflow) for the unsigned transaction. The alternative `POST /wallet/transaction/send` builds, signs and broadcasts in one call. Do not submit both.

##  Troubleshooting

| Symptom or Log Entry                                 | Probable Cause                      | Fix                                                                                 |
| ---------------------------------------------------- | ----------------------------------- | ----------------------------------------------------------------------------------- |
| `MaxInputsExceededError(…100)`                       | `maxInputs` still at default        | Select fewer inputs and check the configured limit.                                            |
| “Server was not able to produce a timely response …” | Too many inputs or node overload    | Check whether a payment was sent before retrying. Try smaller batches.         |
| Sweep transaction shows few inputs                   | Few eligible inputs or a different config    | Check startup log for config path; confirm `wallet { … }` sits inside `ergo { … }`. |
| `invalid length XXX of Hex data`                     | An `inputsRaw` entry has odd length | Remove wrappers and whitespace; every hex string must have even length.             |
| `NotEnoughErgsError`                                 | Output + fee exceeds input total    | Lower the output amount, add inputs, or choose higher‑value boxes.                  |
| Wallet fills again right after clean‑up              | Repeated tiny deposits              | Review deposit sources and check the cost of consolidating another batch. |

## Native Assets (tokens)

Inventory all input tokens, including NFTs. Keep `tokensWhitelist = null` unless you deliberately intend to destroy assets. With an empty list (`[]`), the [wallet](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletSupport.scala) targets every input token for burning. With a nonempty list, it targets every unlisted token. A token's display name cannot establish its identity. Compare the token IDs and quantities in the inputs, outputs and change before signing.
