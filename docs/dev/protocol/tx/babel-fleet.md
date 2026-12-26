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
---

# Babel Fees Plugin Documentation

Use Fleet's `BabelSwapPlugin` to exchange a specific number of token units for ERG while building a transaction. The [implementation guide](babel-impl.md) uses the function below in a testnet preview.

## What are Babel Fees?

A [Babel box](babel-fees.md) offers ERG for one particular token. A swap consumes that offer and creates its successor with more tokens and less ERG. The transaction still includes an ERG miner fee. Any surplus belongs in the transaction's other outputs, including change.

## Key Features

The plugin adds the offer as an input and creates the replacement output. It copies the contract, preserves the provider and price, records the spent box ID in R6 and sets context variable `0` on the Babel input to the replacement's output index.

Your application chooses the offer, token quantity, fee, payment and change address. **Use a change address from the spending wallet.** The provider receives tokens in the replacement box.

## Installation

Run this in a TypeScript project targeting ES2022 or later. These versions work together.

```bash
npm install --ignore-scripts --save-exact @fleet-sdk/core@0.12.0 @fleet-sdk/babel-fees-plugin@0.1.26
```

## Usage Example: Add Babel Fees to a Transaction

Save this module as `src/swap.ts`. It builds an **unsigned testnet self-transfer**. The example exchanges 50 raw units and sends another 50 to the wallet. Supply spendable wallet boxes containing at least 100 units in total. Keep the offer separate from the wallet inputs.

```typescript
import {
  ErgoAddress, ErgoBox, Network, OutputBuilder, SAFE_MIN_BOX_VALUE,
  TransactionBuilder, type Box
} from "@fleet-sdk/core";
import {
  BabelSwapPlugin, buildBabelContract, getTokenPrice, isValidBabelBox
} from "@fleet-sdk/babel-fees-plugin";

export function previewSwap(
  height: number, inputs: Box<string>[], changeAddress: string,
  offer: Box<string>, tokenId: string, minimumRate: bigint
) {
  const wallet = ErgoAddress.decode(changeAddress);
  if (wallet.network !== Network.Testnet) throw new Error("Use testnet");
  if (!inputs.length || inputs.some(box => box.boxId === offer.boxId)) {
    throw new Error("Supply wallet inputs separately from the offer");
  }
  if (!/^[0-9a-f]{64}$/.test(tokenId) ||
      offer.ergoTree !== buildBabelContract(tokenId) ||
      !isValidBabelBox(offer) || !ErgoBox.validate(offer)) {
    throw new Error("Invalid offer for this token");
  }
  if (offer.assets.length > 1 || offer.assets.some(t => t.tokenId !== tokenId)) {
    throw new Error("Unexpected assets in this offer");
  }

  const amount = 50n;
  const rate = getTokenPrice(offer);
  if (minimumRate <= 0n || rate < minimumRate) throw new Error("Check the rate");
  if (BigInt(offer.value) - amount * rate < SAFE_MIN_BOX_VALUE) {
    throw new Error("Insufficient liquidity");
  }

  return new TransactionBuilder(height)
    .from(inputs)
    .to(new OutputBuilder(1_000_000n, wallet).addTokens({ tokenId, amount: 50n }))
    .extend(BabelSwapPlugin(offer, { tokenId, amount }))
    .sendChangeTo(changeAddress)
    .payMinFee()
    .build()
    .toEIP12Object();
}
```

The rate is **nanoERG per raw token unit**. At 100,000 nanoERG per unit, exchanging 50 releases 5,000,000 nanoERG. With the versions above, `payMinFee()` adds a 1,100,000 nanoERG fee output. The self-transfer carries 1,000,000 nanoERG. The remaining 2,900,000 nanoERG joins the ERG from the selected wallet inputs as change, along with any leftover tokens.

## API Reference

`BabelSwapPlugin(babelBox: Box<Amount>, token: TokenAmount<Amount>)` returns a `FleetPlugin` for `TransactionBuilder.extend`. The token's `amount` specifies how many units to exchange. The plugin deducts `amount × getTokenPrice(babelBox)` from the offer. It rejects a mismatched token ID or a replacement below Fleet's `SAFE_MIN_BOX_VALUE`. The builder can still reject a transaction, for example if the wallet lacks enough tokens.

## Utility Functions

| Function | What it checks or returns |
| --- | --- |
| `buildBabelContract(tokenId)` | Builds the ErgoTree for a 32-byte hexadecimal token ID. |
| `isValidBabelContract(ergoTree)` | Checks the template length, prefix and suffix. |
| `isBabelContractForTokenId(ergoTree, tokenId)` | Also compares the embedded ID to the expected token ID. |
| `extractTokenIdFromBabelContract(ergoTree)` | Returns the embedded ID or throws for an unrecognized template. |
| `isValidBabelBox(box)` | Checks the template and the R4 and R5 register types. Malformed input can throw. |
| `getTokenPrice(box)` | Reads the R5 price as a `bigint`. Check its sign and compare it to the user's minimum. |

## Box Discovery and Identification

1. Compute `buildBabelContract(tokenId)`. For an Explorer v1 backend on the same network, query `GET /api/v1/boxes/unspent/byErgoTree/{ergoTree}` with the result.
2. Check the HTTP status and page through `items` with `offset` and `limit`. The first entry need not be usable or offer the best price.
3. Convert selected boxes to [EIP-12](eip-standards.md) form. Keep `value` and token amounts as exact decimal strings. For Explorer register objects use each present register's `serializedValue`. Avoid rounding large integers when parsing JSON.
4. Check the script, token, register types, price and remaining liquidity. Catch decoding errors per candidate. For the simple offers accepted above, a higher positive R5 gives more nanoERG per token unit.
5. Confirm the chosen box is still unspent on the intended network, including pending spends. `ErgoBox.validate` checks the box ID against the contents. A matching ID alone says nothing about availability.

## Step-by-Step

Follow the [implementation guide](babel-impl.md) to connect a testnet wallet and display the draft. Check the recreated offer, fee and every wallet output. If another transaction spends the offer, refresh the available boxes and approve the new quote before rebuilding.

## Development Insights

### Key Updates from `CHANGELOG.md`

The [plugin changelog](https://github.com/fleet-sdk/fleet/blob/master/plugins/babel-fees/CHANGELOG.md) records the R4 and R5 type checks in 0.1.16 and an output-index fix in 0.2.0-beta.2. With 0.1.26, keep the output order stable and check that context variable `0` points to the recreated box in the final draft.

### Package Metadata

The example uses [babel-fees-plugin 0.1.26](https://github.com/fleet-sdk/fleet/blob/a742312ea5cf0339c407bccfbda3243fdd52a8e5/plugins/babel-fees/package.json) and core 0.12.0. Recheck your integration when changing either version, especially when combining plugins that insert outputs.

## Reference Implementations

- [Nautilus offer filtering](https://github.com/nautls/nautilus-wallet/blob/8740a53f92d6439af02f70b9d279f846afd64e78/src/chains/ergo/babelFees.ts)
- [AppKit implementation](https://github.com/ergoplatform/ergo-appkit/pull/204)
- [Fleet SDK Babel fees plugin](https://github.com/fleet-sdk/fleet/tree/master/plugins/babel-fees)

## Additional Resources

- [EIP-31 contract and required registers](https://github.com/ergoplatform/eips/blob/master/eip-0031.md)
- [Explorer API](https://api.ergoplatform.com/api/v1/docs/)
