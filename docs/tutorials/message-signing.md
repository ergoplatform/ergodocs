---
owner: docs
last_reviewed: 2026-12-24
source_repos:
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - bindings/ergo-lib-wasm
source_of_truth:
  - https://github.com/nautls/nautilus-wallet/blob/master/docs/dapp-connector/wallet-interaction.md
  - https://github.com/nautls/nautilus-wallet/blob/v2.2.0/src/chains/ergo/signing.ts
  - https://github.com/nautls/nautilus-wallet/blob/v2.2.0/src/common/origin.ts
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm
tags:
  - Message Signing
  - Authentication
  - Nautilus
  - sigma-rust
  - Wallets
  - Security
  - Tutorial
  - Guide
---

# Message signing and user authentication with Nautilus wallet and sigma-rust

A wallet signature can prove control of a key. For login, the proof must also be tied to the current request. [Nautilus](https://github.com/nautls/nautilus-wallet/blob/master/docs/dapp-connector/wallet-interaction.md#authenticate) provides two different signing methods. Neither is available for read-only or Ledger wallets.

## Authenticate with Nautilus

Have the server generate a fresh, unpredictable, single-use nonce for the browser session and the selected P2PK address. Use a short expiry and a nonce encoding without semicolons, such as hex. With a connected wallet, request a signature in the browser.

```javascript
export async function requestLogin(ergo, address, nonce) {
  const { signedMessage, proof } = await ergo.auth(address, nonce);
  return { signedMessage, proof };
}
```

Send both values back over HTTPS. [Nautilus 2.2.0](https://github.com/nautls/nautilus-wallet/blob/v2.2.0/src/chains/ergo/signing.ts#L51-L54) signs four fields, `nonce;host;timestamp;randomHex`. The timestamp is in Unix seconds. The last field contains 32 random bytes in hex.

On the server, compare the signed [host](https://github.com/nautls/nautilus-wallet/blob/v2.2.0/src/common/origin.ts#L11-L17) exactly with `new URL(configuredOrigin).host`, using your trusted application origin. For example, `https://app.example:8443` signs `app.example:8443`, while `https://app.example` signs `app.example`. The signed field omits the scheme. Enforce HTTPS and validate the browser's request origin separately.

Reject malformed fields, a mismatched host or nonce, and timestamps outside your allowed time window. Verify the proof over the [exact UTF-8 bytes of `signedMessage`](https://github.com/nautls/nautilus-wallet/blob/v2.2.0/src/chains/ergo/signing.ts#L69-L80) for the expected address. Atomically consume the unused, unexpired challenge for this session before granting access.

## Sign and verify application data

For a request to approve specific data, `sign_data` follows [EIP-44](https://github.com/ergoplatform/eips/blob/master/eip-0044.md). This example uses mainnet P2PK addresses. The server supplies the expected data, including the action, origin, address, nonce and expiry. Present those details to the user before asking for approval.

```javascript
export async function requestApproval(ergo, address, data) {
  return await ergo.sign_data(address, data);
}
```

The result is a hexadecimal proof. On the server, use [Fleet SDK](https://github.com/fleet-sdk/fleet) to reconstruct the EIP-44 message from the original data. Load `address` and `data` from the pending request associated with this session. Only `proof` comes from the client.

```javascript
import { AddressType, ErgoAddress, ErgoMessage, Network } from "@fleet-sdk/core";
import { Prover } from "@fleet-sdk/wallet";

export function verifyApproval(address, data, proof) {
  if (typeof proof !== "string" || !/^(?:[0-9a-f]{2})+$/i.test(proof)) return false;
  try {
    const signer = ErgoAddress.decode(address);
    if (signer.network !== Network.Mainnet || signer.type !== AddressType.P2PK) {
      return false;
    }
    const [publicKey] = signer.getPublicKeys();
    return new Prover().verify(ErgoMessage.fromData(data, Network.Mainnet), proof, publicKey);
  } catch {
    return false;
  }
}
```

This function checks only the signature. Check the pending request's session, purpose and expiry and consume it once, just as for login. Do not pass a `sign_data` proof to a raw-message verifier with the original JSON bytes.

## Raw messages in sigma-rust

The [sigma-rust signing test](https://github.com/ergoplatform/sigma-rust/blob/develop/bindings/ergo-lib-wasm/tests/test_message_signing.js) demonstrates a separate round trip. The wallet and P2PK address below are objects from `ergo-lib-wasm-nodejs`. The input is a `Uint8Array`. Both operations use the same bytes.

```javascript
import * as ergoWasm from "ergo-lib-wasm-nodejs";

export function checkRawMessage(wallet, address, bytes) {
  const signature = wallet.sign_message_using_p2pk(address, bytes);
  return ergoWasm.verify_signature(address, bytes, signature);
}
```

## Next steps/security tips

- Keep the wallet's private keys on the signing device. A login server only needs to verify a proof.
- Expire authenticated sessions independently of the signing challenge. Reject reused challenges, including concurrent attempts to consume the same one.
- For a feature restricted to NFT holders, recheck the authenticated address before each protected operation. For example, query `GET /api/v1/addresses/{address}/balance/confirmed` on a trusted [Explorer API](https://api.ergoplatform.com/api/v1/docs/). Look for the expected `tokenId` with a positive `amount` in `tokens`. Deny access if the lookup fails or the balance cannot be verified. A user can transfer the NFT after signing in.
