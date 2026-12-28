---
tags:
  - Wallet
  - Node
  - API
  - Setup
  - Initialize
  - Restore
  - Unlock
  - Lock
  - Keys
  - BIP39
  - BIP32
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-wallet/src/main/scala/org/ergoplatform/wallet/
      - src/main/scala/org/ergoplatform/nodeView/wallet/
      - src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala
      - src/main/scala/org/ergoplatform/http/api/WalletApiOperations.scala
      - src/main/scala/org/ergoplatform/http/api/ErgoUtilsApiRoute.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/pull/2430
  - https://github.com/ergoplatform/ergo/commit/d4ed37891cec
  - https://github.com/ergoplatform/ergo/pull/2290
  - https://github.com/ergoplatform/ergo/pull/2337
  - https://github.com/ergoplatform/ergo/pull/2477
  - https://github.com/ergoplatform/ergo/tree/master/ergo-wallet/src/main/scala/org/ergoplatform/wallet
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/nodeView/wallet
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.9
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/http/api/WalletApiOperations.scala
---

## Initialize Wallet

Open the [local node panel](http://127.0.0.1:9053/panel). The panel and [Swagger UI](swagger.md#authorization-process-via-swagger-ui) are separate interfaces. Configure a unique [node API key](conf.md#rest-api-settings) first. Enter the original API key in the panel's API key field. Keep the wallet password, recovery phrase and mnemonic passphrase out of that field. Never reuse a public example key.

![set API key](https://user-images.githubusercontent.com/23208922/69916579-b7ca1680-1482-11ea-880e-251c8139a613.png)

Click on **Initialize wallet** (or execute the `/wallet/init` or `/wallet/restore` endpoint). A pop-up or response will appear depending on the method used. You have two main options:

1. **Initialize a new wallet**: If this is your first time running the node, choose this option to generate a new mnemonic sentence.
2. **Restore an existing wallet**: If you have an existing wallet (e.g., from a previous installation or another wallet software) and want to access its funds, choose this option and provide your previously saved mnemonic sentence.

Choose the option that suits your situation.

### Initialize Wallet from Scratch

![Initialize wallet](https://user-images.githubusercontent.com/23208922/69916584-d4fee500-1482-11ea-838c-e8aba9f41c76.png)

In the pop-up form (or API request body for `/wallet/init`), enter a secure password for encrypting your wallet file. The 'Mnemonic password' (BIP-39 passphrase) field is optional but adds extra security. After clicking 'Send' (or executing the request), the API response will contain the generated mnemonic sentence.

![mnemonic sentence](https://user-images.githubusercontent.com/23208922/69916693-2360b380-1484-11ea-9366-1bf9eb0f8b30.png)

Make sure to copy this sentence accurately and store it securely offline. You will need this exact sentence (and the optional passphrase, if used) to restore your wallet later or on a different device.

### Restore Wallet from Earlier

Use your own trusted, unpruned node with an uninitialized wallet. Enter the saved mnemonic in its local restore form, choose a new wallet encryption password, and supply the exact original BIP-39 passphrase if one was used. Leave the mnemonic passphrase empty otherwise. See [the restore request](wallet-setup.md#initializing-the-wallet-for-the-first-time) for the required `usePre1627KeyDerivation` setting. Compare the resulting addresses with known receiving addresses before using the wallet.

![restore wallet](https://user-images.githubusercontent.com/23208922/71127599-66a37c00-2211-11ea-9b9e-9a69ac80c306.png)

After successfully restoring the wallet from the mnemonic sentence, you will see a confirmation message.

![successfully restored confirmation](https://user-images.githubusercontent.com/23208922/71127600-673c1280-2211-11ea-95eb-7c775c59180d.png)

### Get Wallet Addresses

To verify the wallet is initialized or restored correctly, you can retrieve its addresses. Using the Swagger UI panel, navigate to the `Wallet` section and execute the `/wallet/addresses` endpoint. The response should list at least one derived address if the wallet setup was successful.

Recent node versions also refresh the wallet's tracked public-key cache during initialization and restore. After either flow, `/wallet/deriveNextKey` can derive additional EIP-3 or legacy keys without losing the already tracked keys.

The [v6.0.9 wallet](https://github.com/ergoplatform/ergo/releases/tag/v6.0.9) clears seed-check inputs and wallet setup secrets after use. Keep recovery phrases, passphrases and API keys out of client logs and support bundles.

The [snapshot wallet proposal](https://github.com/ergoplatform/ergo/pull/2337) closed without merging. In [v6.0.9](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala), restoring an existing wallet requires full block history. During a [rescan](scanner-ops.md#operator-notes), missing blocks are skipped. A failure to scan an available block stops the rescan.

![Get addresses](https://user-images.githubusercontent.com/23208922/69978955-5b82f780-1553-11ea-85b6-413c63a46334.png)

### Check Wallet Balance

Once the node is fully synchronized with the blockchain, you can check your wallet balance using the `/wallet/balances` endpoint in the Swagger UI.

Use `/wallet/balances/withUnconfirmed` when you need a balance that also accounts for unconfirmed transactions in the mempool.

Both endpoints return `balance` in nanoERG and `assets` as a [map of token IDs to raw amounts](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/http/api/ApiExtraCodecs.scala#L94-L100). An empty token balance appears as `"assets": {}`. In an individual box, `assets` is a list of token objects.

![check balance](https://user-images.githubusercontent.com/23208922/71127598-66a37c00-2211-11ea-9d53-f6d7738d1726.png)

### Sending Funds

If your wallet has a non-zero balance, you can initiate transactions (e.g., sending ERG) using endpoints like `/wallet/payment/send` via the Swagger UI or other API clients.

Wallet box queries such as `/wallet/boxes` and `/wallet/boxes/unspent` support `minConfirmations=-1` when you want mempool boxes considered. Leave `maxInclusionHeight` at its default of `-1` in that case. For confirmed-only views, use a non-negative confirmation count.

In v6.0.9, [both routes](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala#L308-L330) filter the results before paging. The [default page size](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/http/api/WalletApiOperations.scala#L21-L45) is 500 boxes. Set `limit` between 1 and 2500 and start with `offset=0`. Advance the offset by the number returned until the page is shorter than the limit. For a balance, use the balance endpoints above. A single page can omit boxes, and the result set can change between requests.

Recent transaction-builder code validates supplied input IDs before constructing unsigned inputs. Input IDs must be valid hex strings of the expected modifier-ID length; malformed or too-short IDs are rejected instead of being silently dropped.

Token burn requests can be combined with asset issuance. Node `v6.0.5` preserves the requested burn, issuance, and payment ordering while building outputs; older affected code could filter burns too early, associate issuance with the wrong output, and fail with `NotEnoughTokensError`.

Node `v6.0.6` requires `/wallet/updateChangeAddress` to use an unlocked wallet and a P2PK address that the active wallet tracks and can sign for. It also ignores a legacy persisted change address that the wallet does not own and falls back to the root address. See [ergoplatform/ergo#2477](https://github.com/ergoplatform/ergo/pull/2477); do not assume this rule is present in `v6.0.5`.

![send ergs](https://user-images.githubusercontent.com/23208922/71129066-a28c1080-2214-11ea-9806-7d768059980a.png)

### Signing Arbitrary Messages

Node API work in [`ergoplatform/ergo#2290`](https://github.com/ergoplatform/ergo/pull/2290) added `/utils/schnorrSign` for producing Schnorr signatures over arbitrary messages using the private key for a P2PK address in the node wallet. This is intended for off-chain applications whose contracts verify Schnorr signatures. Keep this behind the same API-key and wallet-unlock controls as other signing endpoints; it signs application data, not only transactions.
