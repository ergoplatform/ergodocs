---
tags:
  - Signing Transactions
  - Backend
  - Wallet
  - sigma-rust
  - NodeJS
  - Tutorial
  - Guide
owner: docs
last_reviewed: 2026-12-24
source_repos:
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - bindings/ergo-lib-wasm
  - repo: nirvanush/dappstep-play
    branch: main
    paths:
      - src/services/WalletFromMnemonics.ts
source_of_truth:
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm
  - https://github.com/nirvanush/dappstep-play/tree/main/src/services/WalletFromMnemonics.ts
---

# Signing Transactions Using a Backend Wallet

A backend wallet can sign for a service that controls its own funds. For a user's funds, request a signature from their wallet. Never ask users to send a seed phrase to a server.

## Use Cases

### NFT Vending Machine

Check the payment and its confirmations against the order, then construct the minting transaction on the server. Verify the inputs, token quantities, recipient, change address and fee before signing. Track which payments have already been fulfilled so a retry cannot mint twice.

The [dAppstep example](https://github.com/nirvanush/dappstep-play/blob/main/src/services/WalletFromMnemonics.ts) defines a project-local `SignerWallet` in TypeScript. The following helper assumes that module is available in your build. Call it only with an approved transaction and a service mnemonic retrieved from secure storage at runtime. Never expose it as an endpoint that signs arbitrary client input.

```javascript
import SignerWallet from "../src/services/WalletFromMnemonics";

export async function signApprovedPayment(unsignedTx, serviceMnemonic) {
  const signer = await new SignerWallet().fromMnemonics(serviceMnemonic);
  return signer.sign(unsignedTx);
}
```

The helper expects full boxes in `unsignedTx.inputs` and `unsignedTx.dataInputs`. Supply an empty `dataInputs` array if none are required. It returns the signed transaction as a JSON string. Submission and confirmation tracking are separate steps.

The sample implementation uses `ergo-lib-wasm-browser`, fetches recent mainnet headers from an explorer and derives one key at `m/44'/429'/0'/0/0` with an empty mnemonic passphrase. For a Node.js service, adapt the bindings and block context to your runtime and network. Confirm that the derived key controls the inputs before funding a service wallet.

### Off-Chain Bot

A bot can use the same signing flow when a contract permits a withdrawal with the service key. Check the contract's spending conditions, the current boxes, and any required data inputs or context extensions. Verify that the transaction preserves any required successor box and sends funds only to the intended recipients. If another transaction spends an input first, re-read the chain state and validate the replacement transaction before signing again.

## Additional References

1. **Sigma-rust** - For more details on Ergo's sigma-rust library, please refer to the [sigma-rust repository](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm).
2. **Sigma-rust Discord** - Join the [Sigma-rust Discord channel](https://discord.com/channels/668903786361651200/729692906209673257) to engage in discussions and receive support related to Ergo's sigma-rust library.
3. **dAppstep Repo** - Visit the [dAppstep repository](https://github.com/nirvanush/dappstep-play/blob/main/src/services/WalletFromMnemonics.ts) for further information on using the backend wallet for transaction signing.
