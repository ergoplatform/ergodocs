---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/eips
    branch: master
    paths:
      - eip-0031.md
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/master/eip-0031.md
  - https://github.com/fleet-sdk/fleet/tree/master/plugins/babel-fees
  - https://github.com/fleet-sdk/fleet/blob/a742312ea5cf0339c407bccfbda3243fdd52a8e5/plugins/babel-fees/package.json
  - https://github.com/nautls/nautilus-wallet/blob/8740a53f92d6439af02f70b9d279f846afd64e78/src/extension/content-scripts/injected.ts
---

# Babel Fees Implementation Guide

## Overview

Build a testnet page that previews an [EIP-31](https://github.com/ergoplatform/eips/blob/master/eip-0031.md) swap. It connects to Nautilus, reads spendable boxes and shows an unsigned self-transfer. It never asks the wallet to sign or submit a transaction.

!!! warning "Check the change address"
    If you copied an earlier version of this guide, remove any fixed bank address from `sendChangeTo`. That address can receive **all change**, including tokens unrelated to the swap. Rebuild the draft using the spending wallet's change address and check each output.

## Prerequisites

- A supported Node.js 24 release, npm and a local static file server.
- A separate Nautilus testnet wallet with at least 100 raw units of the chosen token and a suitable testnet Babel offer.
- The full offer box from a trusted source. The example accepts EIP-12 JSON with decimal strings for amounts and serialized register values. Never enter a seed phrase or private key.

## Implementation Steps

### 1. Token Preparation

Choose a testnet token and record its 64-character lowercase hexadecimal ID. The example swaps 50 raw units and transfers 50 back to the wallet. If the token has two decimal places, each group of 50 units represents 0.50 displayed tokens.

### 2. Create or select a Babel fee box { #2-create-babel-fee-box }

A provider funds a box guarded by `buildBabelContract(tokenId)`. R4 holds the provider's `SigmaProp` and R5 holds the price as a `Long` in nanoERG per raw unit. You can use an existing offer. Follow [box discovery](babel-fleet.md#box-discovery-and-identification) and verify the box is unspent on testnet. Do not use a mainnet offer for this preview.

Choose your minimum acceptable rate independently. For instance, use `100000` if 50 units must release at least 5,000,000 nanoERG.

### 3. Server Setup

Work in a new local directory. Serve only the built files after the build step.

```bash
mkdir babel-preview
cd babel-preview
npm init -y
npm pkg set type=module
npm install --ignore-scripts --save-exact @fleet-sdk/core@0.12.0 @fleet-sdk/babel-fees-plugin@0.1.26
npm install --ignore-scripts --save-dev --save-exact typescript@5.9.3 webpack@5.114.4 webpack-cli@8.0.0
mkdir src dist
```

### 4. Configuration Files

Create `tsconfig.json`. TypeScript emits ES modules in `out`. Webpack bundles those modules for the browser.

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noEmitOnError": true,
    "outDir": "out"
  },
  "include": ["src/**/*.ts"]
}
```

### 5. Implementation Code

Save the [Fleet example](babel-fleet.md#usage-example-add-babel-fees-to-a-transaction) as `src/swap.ts`. Then create `src/index.ts`. The small connector interface lists only the wallet methods the page needs.

```typescript
import type { Box } from "@fleet-sdk/core";
import { previewSwap } from "./swap.js";

type Connector = {
  connect(): Promise<boolean>;
  getContext(): Promise<{
    get_current_height(): Promise<number>;
    get_change_address(): Promise<string>;
    get_utxos(): Promise<Box<string>[] | null>;
  }>;
};

const page = window as Window & { ergoConnector?: { nautilus?: Connector } };
const button = document.querySelector<HTMLButtonElement>("#preview")!;
const result = document.querySelector<HTMLPreElement>("#result")!;

button.addEventListener("click", async () => {
  button.disabled = true;
  result.textContent = "";
  try {
    const tokenId = document.querySelector<HTMLInputElement>("#token")!.value.trim();
    const rate = document.querySelector<HTMLInputElement>("#rate")!.value.trim();
    const raw = document.querySelector<HTMLTextAreaElement>("#offer")!.value;
    const offer: Box<string> = JSON.parse(raw);
    if (!/^[0-9a-f]{64}$/.test(tokenId) || !/^[1-9][0-9]*$/.test(rate)) {
      throw new Error("Enter a token ID and a positive integer rate");
    }
    if (typeof offer.value !== "string" || !Array.isArray(offer.assets) ||
        offer.assets.some(asset => typeof asset.amount !== "string")) {
      throw new Error("Use an EIP-12 box with amounts encoded as strings");
    }

    const connector = page.ergoConnector?.nautilus;
    if (!connector || !(await connector.connect())) throw new Error("Wallet unavailable");
    const wallet = await connector.getContext();
    const changeAddress = await wallet.get_change_address();
    const height = await wallet.get_current_height();
    const inputs = await wallet.get_utxos();
    if (!inputs?.length) throw new Error("No spendable wallet boxes");

    const draft = previewSwap(height, inputs, changeAddress, offer, tokenId, BigInt(rate));
    result.textContent = JSON.stringify({ changeAddress, draft }, null, 2);
  } catch (error) {
    result.textContent = error instanceof Error ? error.message : "Preview failed";
  } finally {
    button.disabled = false;
  }
});
```

### 6. Create HTML Interface

Save `dist/index.html`. The script runs after the controls have been parsed.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Babel swap preview</title>
  <script defer src="./bundle.js"></script>
</head>
<body>
  <h1>Testnet · unsigned Babel swap</h1>
  <p>Exchange 50 raw units and return 50 to your wallet.</p>
  <p><label>Token ID <input id="token" size="64"></label></p>
  <p><label>Minimum nanoERG per raw unit <input id="rate" inputmode="numeric"></label></p>
  <p><label>Testnet offer (EIP-12 box JSON)<br>
    <textarea id="offer" rows="10" cols="72"></textarea>
  </label></p>
  <button type="button" id="preview">Connect and preview</button>
  <pre id="result"></pre>
</body>
</html>
```

### 7. Build and Deploy

From `babel-preview`, run both commands in order. Stop if the compiler reports an error.

```bash
npm exec -- tsc
npm exec -- webpack --mode production --entry ./out/index.js --output-filename bundle.js
```

Serve `dist` on a loopback address with your static file server. Open the page in a browser with Nautilus set to testnet. Connect only to a page you trust. Wallet access can reveal addresses and holdings.

## Testing

1. Paste the verified offer, token ID and minimum rate. Select **Connect and preview**.
2. Locate the Babel input and its replacement output. For a rate of 100,000 nanoERG, the replacement should hold 50 more token units and 5,000,000 fewer nanoERG. R4 and R5 should match the input. R6 should encode its box ID.
3. Check the 1,100,000 nanoERG fee, the self-transfer and all change outputs. Compare the printed change address with your wallet. The output scripts for the self-transfer and change should belong to that wallet.
4. Set the minimum rate above the offer price. The page should discard the previous draft and show an error.

## Important Security Notes

The preview checks the address network and the box contents. A box ID alone cannot establish its network, inclusion or unspent status. Recheck availability with a trusted node. A different offer changes the transaction and requires a fresh review. Keep the preview private because it contains wallet inputs.

## Reference Implementations

- [Nautilus connector](https://github.com/nautls/nautilus-wallet/blob/8740a53f92d6439af02f70b9d279f846afd64e78/src/extension/content-scripts/injected.ts)
- [AppKit implementation](https://github.com/ergoplatform/ergo-appkit/pull/204)
- [Fleet SDK Babel fees plugin](https://github.com/fleet-sdk/fleet/tree/master/plugins/babel-fees)

## Additional Resources

- [EIP-31](https://github.com/ergoplatform/eips/blob/master/eip-0031.md)
- [EIP-12 wallet interface](eip-standards.md)
- [Explorer API](https://api.ergoplatform.com/api/v1/docs/)

## Wallet Implementation Considerations

### Box Discovery and Identification

An app can query for multiple offers using the [token-specific ErgoTree](babel-fleet.md#box-discovery-and-identification). Use a backend on the wallet's network. Check the script, registers, exchange rate and remaining ERG for each offer.

### Implementation Requirements

Show the token quantity, rate, released ERG, fee and change separately. If another transaction consumes the offer, fetch the current state and recalculate. The example uses one offer and does not follow chains of pending swaps.

### Development Tools

Use [Fleet's plugin helpers](babel-fleet.md#utility-functions) to construct and recognize offers. Keep wallet permissions limited to what the page needs and use testnet for integration tests.
