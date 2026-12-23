---
tags:
  - fleet-sdk
  - mock-chain
  - ergoscript
  - oracles
  - tutorial
owner: docs
last_reviewed: 2026-12-23
---

# Price a sale from an oracle data input

A shop lists one token for $12.50 and wants to be paid in ERG at the current rate. The rate lives in an oracle pool box that keeps changing. You'll write a contract that reads the rate as a [data input](read-only-inputs.md) and test it on a local mock chain.

The finished contract rejects look-alike oracle boxes and stale prices, and keeps working when the oracle box is replaced.

The buyer's transaction uses the following boxes.

| Box | Role | Spent? |
| --- | --- | --- |
| Sale box | Holds the token and the sale contract | Yes |
| Buyer's boxes | Pay the seller and the miner fee | Yes |
| Oracle pool box | Supplies the rate in `R4` | No, read only |
| Payout, `OUTPUTS(0)` | Pays the seller and names the sale box in `R4` | Created |

## Prerequisites

- Node.js 24 and npm. Only the package installation needs the network. Keep MockChain pinned to 0.12.0 for the height tests below. The [0.13 beta](fleet.md) changes the height a contract observes.
- A first look at [box registers](box-structure.md) and at [testing with MockChain](mockchain-contract-testing.md).

You don't need a wallet, a node or real ERG. Every key, token ID and rate below is made up, and nothing is broadcast.

## What an oracle pool box looks like

[EIP-0023](https://github.com/ergoplatform/eips/pull/41), the Oracle Pool 2.0 proposal, describes the following pool box layout.

| Field | Content | Used here for |
| --- | --- | --- |
| `tokens(0)` | The pool NFT, issued in quantity 1 | Recognizing the real pool |
| `R4` | Rate, `Long` | The price |
| `R5` | Epoch counter, `Int` | Not needed in this tutorial |
| Creation height | Start of the current epoch | Checking the age of the price |

The pool is refreshed by spending the box and creating a new one with the same NFT. The box ID changes each time, so a contract that stores the ID breaks at the next refresh. The NFT stays the same, and that is what your contract will check.

The [ERG/USD connector](https://github.com/ergoplatform/oracle-core/pull/345) reports [nanoERGs per USD](oracles.md). A rate of `2_000_000_000` therefore means that one dollar costs 2 ERG.

## Step 1: Create the project

```bash
mkdir oracle-sale && cd oracle-sale
npm init -y
npm pkg set type=module scripts.test="vitest run" overrides.diff=8.0.3
npm install --ignore-scripts --save-exact @fleet-sdk/core@0.12.0 @fleet-sdk/compiler@0.12.0 @fleet-sdk/mock-chain@0.12.0 vitest@5.1.2
mkdir src test
```

The `overrides.diff` setting replaces a dependency of MockChain 0.12.0 that has a [published advisory](https://github.com/advisories/GHSA-73rr-hh4g-fpgx).

## Step 2: Write the contract and the purchase

Save this file as `src/sale.ts`. It holds the ErgoScript contract, a function that compiles it, and a function that builds the buyer's transaction.

```ts
import { compile } from "@fleet-sdk/compiler";
import {
  type Amount,
  type Box,
  type ErgoAddress,
  OutputBuilder,
  SByte,
  SColl,
  SGroupElement,
  SInt,
  SLong,
  SSigmaProp,
  TransactionBuilder
} from "@fleet-sdk/core";

export const SALE_SCRIPT = `{
  // Compile-time constants: sellerPk, poolNft, priceCents, maxAge
  val hasOracle = CONTEXT.dataInputs.size > 0 &&
    CONTEXT.dataInputs(0).tokens.size > 0 &&
    CONTEXT.dataInputs(0).tokens(0)._1 == poolNft

  val validSale = if (hasOracle) {
    val oracle = CONTEXT.dataInputs(0)
    val nanoErgPerUsd = oracle.R4[Long].get
    val isFresh = oracle.creationInfo._1 >= HEIGHT - maxAge

    // Round up so the seller never receives less than the listed price.
    val required = (nanoErgPerUsd * priceCents + 99L) / 100L

    val payout = OUTPUTS(0)
    val paysSeller = payout.propositionBytes == sellerPk.propBytes &&
      payout.value >= required
    val boundToThisBox = payout.R4[Coll[Byte]].isDefined &&
      payout.R4[Coll[Byte]].get == SELF.id

    nanoErgPerUsd > 0L && isFresh && paysSeller && boundToThisBox
  } else false

  sigmaProp(validSale) || sellerPk
}`;

const hexToBytes = (hex: string) =>
  Uint8Array.from(hex.match(/../g) ?? [], (byte) => Number.parseInt(byte, 16));

export type SaleTerms = {
  sellerPk: Uint8Array;
  poolNft: string;
  priceCents: bigint;
  maxAge: number;
};

export function compileSale(terms: SaleTerms) {
  return compile(SALE_SCRIPT, {
    map: {
      sellerPk: SSigmaProp(SGroupElement(terms.sellerPk)),
      poolNft: SColl(SByte, hexToBytes(terms.poolNft)),
      priceCents: SLong(terms.priceCents),
      maxAge: SInt(terms.maxAge)
    }
  });
}

/** Same integer arithmetic as the contract: nanoERG due, rounded up. */
export function requiredNanoErg(nanoErgPerUsd: bigint, priceCents: bigint) {
  return (nanoErgPerUsd * priceCents + 99n) / 100n;
}

export type BuyOptions = {
  height: number;
  saleBox: Box<Amount>;
  buyerUtxos: Box<Amount>[];
  buyer: ErgoAddress;
  seller: ErgoAddress;
  payment: bigint;
  oracleBox?: Box<Amount>;
};

export function buildPurchase(o: BuyOptions) {
  const payout = new OutputBuilder(o.payment, o.seller).setAdditionalRegisters({
    R4: SColl(SByte, hexToBytes(o.saleBox.boxId)).toHex()
  });

  const builder = new TransactionBuilder(o.height)
    .from([o.saleBox, ...o.buyerUtxos], { ensureInclusion: true })
    .to(payout)
    .payMinFee()
    .sendChangeTo(o.buyer);

  if (o.oracleBox) builder.withDataFrom(o.oracleBox);
  return builder.build();
}
```

The seller can cancel by signing a transaction without a data input. A buyer must pass four checks.

1. **It is the right oracle.** The first token of the first data input must be the pool NFT. Anyone can create a box with any number in `R4`, so without this check the buyer chooses the price.
2. **The rate is positive and recent.** A zero or negative rate would make the payment floor meaningless. The pool box must have a creation height (`creationInfo._1`) within the last `maxAge` blocks, including the boundary.
3. **The seller is paid in full.** The first output must be locked by the seller's key and hold at least the required amount.
4. **The payout belongs to this sale.** The payout stores the sale box ID in its `R4`. Without it, a buyer could empty two sale boxes with one payment, because each contract would look at the same `OUTPUTS(0)`.

Two details make these checks work.

- **The size checks come first.** Reading `CONTEXT.dataInputs(0)` fails when there are no data inputs. That failure would also block the seller from cancelling.
- **The division rounds up.** `+ 99L` before `/ 100L` makes a fraction of a nanoERG count as a whole one, so the seller never gets less than the listed price.

The example fixes a positive price of 1,250 cents. When changing the terms, keep the price positive and make sure the largest expected rate times the price plus 99 fits in a signed 64-bit `Long`. JavaScript `bigint` can represent larger values than the on-chain calculation.

In `buildPurchase`, the oracle box goes to `withDataFrom`, not to `from`. Boxes in `from` are spent. A box in `withDataFrom` is only read, so the buyer doesn't need the right to spend it.

## Step 3: Write the tests

Save this file as `test/sale.test.ts`. The first test is a normal purchase and the second follows a price change. The others are attempts to cheat, a boundary check and the seller's cancellation.

```ts
import { OutputBuilder, SInt, SLong, TransactionBuilder } from "@fleet-sdk/core";
import { MockChain } from "@fleet-sdk/mock-chain";
import { beforeEach, describe, expect, it } from "vitest";
import { buildPurchase, compileSale, requiredNanoErg } from "../src/sale";

const START = 1_000_000;
const MAX_AGE = 60;
const PRICE_CENTS = 1_250n; // $12.50
const RATE = 2_000_000_001n; // invented rate: nanoERG per 1 USD
const POOL_NFT = "11".repeat(32); // invented token IDs
const FAKE_NFT = "22".repeat(32);
const GOODS = "33".repeat(32);
const SALE_VALUE = 1_000_000n;
const DUE = requiredNanoErg(RATE, PRICE_CENTS);

// The sale branch was false, so only the seller's signature could unlock the box.
const NEEDS_SELLER = /Tree root should be real/;

describe("oracle-priced sale", () => {
  const chain = new MockChain({ height: START });
  const seller = chain.newParty("Seller");
  const buyer = chain.newParty("Buyer");
  const operator = chain.newParty("Oracle operator");
  // Reading a data input never runs its script, so a plain key stands in for the pool contract.
  const pool = chain.newParty("Oracle pool");

  const sale = chain.addParty(
    compileSale({
      sellerPk: seller.key.publicKey,
      poolNft: POOL_NFT,
      priceCents: PRICE_CENTS,
      maxAge: MAX_AGE
    }).toHex(),
    "Sale"
  );

  const listItem = () =>
    sale.addBalance({ nanoergs: SALE_VALUE, tokens: [{ tokenId: GOODS, amount: 1n }] });

  let epoch = 1; // R5 counter, not read by the sale contract

  // Seed the first box with the fixture token, or spend the current box to replace it.
  function postPrice(rate = RATE, nft = POOL_NFT) {
    operator.addBalance({
      nanoergs: 10_000_000n,
      tokens: pool.utxos.toArray().length > 0 ? [] : [{ tokenId: nft, amount: 1n }]
    });
    const tx = new TransactionBuilder(chain.height)
      .from([...pool.utxos.toArray(), ...operator.utxos.toArray()], { ensureInclusion: true })
      .to(
        new OutputBuilder(1_000_000n, pool.address)
          .addTokens({ tokenId: nft, amount: 1n })
          .setAdditionalRegisters({ R4: SLong(rate).toHex(), R5: SInt(epoch++).toHex() })
      )
      .payMinFee()
      .sendChangeTo(operator.address)
      .build();
    chain.execute(tx, { signers: [operator, pool] });
    return pool.utxos.toArray()[0];
  }

  function purchase(overrides: Partial<Parameters<typeof buildPurchase>[0]> = {}) {
    return buildPurchase({
      height: chain.height,
      saleBox: sale.utxos.toArray()[0],
      buyerUtxos: buyer.utxos.toArray(),
      buyer: buyer.address,
      seller: seller.address,
      payment: DUE,
      ...overrides
    });
  }

  const run = (tx: ReturnType<typeof purchase>, signers = [buyer]) =>
    chain.execute(tx, { signers });
  const expectRejected = (tx: ReturnType<typeof purchase>) =>
    expect(() => run(tx)).toThrow(NEEDS_SELLER);

  beforeEach(() => {
    chain.reset();
    buyer.addBalance({ nanoergs: 100_000_000_000n });
    listItem();
  });

  it("sells at the oracle price and leaves the oracle box unspent", () => {
    const oracleBox = postPrice();
    expect(DUE).toBe(25_000_000_013n);
    expect(run(purchase({ oracleBox }))).toBe(true);
    expect(seller.balance.nanoergs).toBe(DUE);
    expect(buyer.balance.tokens).toEqual([{ tokenId: GOODS, amount: 1n }]);
    expect(pool.utxos.toArray()[0].boxId).toBe(oracleBox.boxId);
  });

  it("follows a refreshed price after the oracle box ID changes", () => {
    const oldBox = postPrice();
    chain.jumpTo(START + 30);
    const newRate = 2_500_000_000n;
    const newBox = postPrice(newRate);
    expect(newBox.boxId).not.toBe(oldBox.boxId);
    expect(pool.utxos.toArray()).toHaveLength(1);

    const newDue = requiredNanoErg(newRate, PRICE_CENTS);
    expect(newDue).toBe(31_250_000_000n);
    expectRejected(purchase({ oracleBox: newBox, payment: DUE }));
    expect(run(purchase({ oracleBox: newBox, payment: newDue }))).toBe(true);
  });

  it("rejects a payment one nanoERG short", () => {
    expectRejected(purchase({ oracleBox: postPrice(), payment: DUE - 1n }));
  });

  it("rejects a purchase with no data input", () => {
    expectRejected(purchase());
  });

  it.each([0n, -1n])("rejects a nonpositive rate of %s", (rate) => {
    expectRejected(purchase({ oracleBox: postPrice(rate) }));
  });

  it("rejects a look-alike oracle box without the pool NFT", () => {
    expectRejected(purchase({ oracleBox: postPrice(RATE, FAKE_NFT) }));
  });

  it("accepts a price exactly at the age limit", () => {
    const oracleBox = postPrice();
    chain.jumpTo(START + MAX_AGE - 1); // the contract sees HEIGHT = START + MAX_AGE
    expect(run(purchase({ oracleBox }))).toBe(true);
  });

  it("rejects a price one block past the age limit", () => {
    const oracleBox = postPrice();
    chain.jumpTo(START + MAX_AGE);
    expectRejected(purchase({ oracleBox }));
  });

  it("rejects a payout sent to someone else", () => {
    expectRejected(purchase({ oracleBox: postPrice(), seller: buyer.address }));
  });

  it("rejects one payout used to empty two sale boxes", () => {
    listItem();
    const [first, second] = sale.utxos.toArray();
    expectRejected(
      purchase({
        oracleBox: postPrice(),
        saleBox: first,
        buyerUtxos: [second, ...buyer.utxos.toArray()]
      })
    );
  });

  it("lets the seller cancel without any oracle", () => {
    const tx = new TransactionBuilder(chain.height)
      .from([...sale.utxos.toArray(), ...buyer.utxos.toArray()], { ensureInclusion: true })
      .to(new OutputBuilder(SALE_VALUE, seller.address).addTokens({ tokenId: GOODS, amount: 1n }))
      .payMinFee()
      .sendChangeTo(buyer.address)
      .build();
    expectRejected(tx);
    expect(run(tx, [seller, buyer])).toBe(true);
  });
});
```

The helper `postPrice` plays the oracle operator. The first call creates the pool box. The next call spends that box and creates a new one with the same NFT, as a refresh does. A real pool has [its own contracts](https://github.com/ergoplatform/eips/pull/41) for this. Here a plain key stands in for them.

`expectRejected` checks the reason for the failure, not only that something failed. When the sale branch is false, only the seller's signature can unlock the box, so signing as the buyer stops with `Tree root should be real`. A test that accepts any error would also pass on a typing mistake.

## Step 4: Run it

```bash
npm test
```

A successful run reports all twelve cases.

```text
 Test Files  1 passed (1)
      Tests  12 passed (12)
```

Check the first purchase by hand. The rate is 2,000,000,001 nanoERG per dollar and the price is 1,250 cents.

```text
2,000,000,001 × 1,250 = 2,500,000,001,250
(2,500,000,001,250 + 99) / 100 = 25,000,000,013 (rounded down after adding 99)
```

The seller receives 25.000000013 ERG, and the pool box is still there with the same ID.

## Step 5: Break it on purpose

To check that the tests cover each protection, make one change at a time in `SALE_SCRIPT`, run `npm test`, then undo it.

| Change | Test that fails |
| --- | --- |
| Remove `nanoErgPerUsd > 0L &&` | rejects a nonpositive rate |
| Remove `isFresh &&` | rejects a price one block past the age limit |
| Remove `&& boundToThisBox` | rejects one payout used to empty two sale boxes |
| Replace `CONTEXT.dataInputs(0).tokens(0)._1 == poolNft` with `true` | rejects a look-alike oracle box without the pool NFT |
| Remove `+ 99L` | rejects a payment one nanoERG short |
| Replace `payout.propositionBytes == sellerPk.propBytes` with `true` | rejects a payout sent to someone else |
| Remove both `size > 0` checks | rejects a purchase with no data input, and lets the seller cancel without any oracle |

## Choose the maximum age

EIP-0023 proposes an epoch of 30 blocks, about an hour, for the ERG/USD pool. A limit below one epoch would reject a healthy pool shortly before each refresh. This tutorial uses 60 blocks, which leaves room for one late refresh.

A higher limit also lets a buyer use an older rate. If ERG loses value against the dollar after the last refresh, a buyer can still pay the old, smaller number of ERG, and the seller receives less than the listed price. If ERG gains value, the buyer overpays until the next refresh. Lower the limit when price accuracy matters more than availability.

If the pool stops, no one can buy, but the seller can still cancel. The last test covers that case.

## What the mock chain does not check

- **A spent oracle box.** MockChain 0.12.0 accepts a data input that has already been spent. To see it, replace the last line of the refresh test with the line below. The test still passes because the old price is within the age limit.

  `expect(run(purchase({ oracleBox: oldBox }))).toBe(true);`

  A data input is meant to [reference an existing box](read-only-inputs.md). In an application, fetch the pool box right before you build the transaction. If the pool is refreshed first, fetch it again, recalculate the payment and rebuild.
- **The live pool.** These tests did not use testnet, mainnet or a real oracle box. Before you use real funds, look up the NFT of the pool you trust, confirm its unit and layout, and have the contract reviewed.

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A valid purchase fails with `Tree root should be real` | One of the four checks is false | Compare the payment with `requiredNanoErg`, and make the payout the first output |
| A price at the age limit is rejected | MockChain validates in the block after `chain.height` | Count the age from `chain.height + 1`, as the age tests do |
| The seller can't cancel | The contract reads a data input before checking that one exists | Keep `CONTEXT.dataInputs.size > 0` first |
| The purchase fails after a refresh | The payment was calculated from the old rate | Read `R4` from the new box and recalculate |
| The transaction needs the oracle operator's signature | The oracle box was passed to `from` | Pass it to `withDataFrom` |

## Next steps

- Compare a fixed quote with a replaceable pool box in [Read the Same Box in Two Transactions](shared-data-input.md).
- Read the registers of a box you fetched with the [Fleet SDK Recipes](fleet-sdk-recipes.md).
- Compare the double-payment defense here with the token sale in [Testing Contracts with MockChain](mockchain-contract-testing.md).
- Study how a pool is refreshed in [EIP-0023](https://github.com/ergoplatform/eips/pull/41).

## API references

| Used in this tutorial | Documented in |
| --- | --- |
| `TransactionBuilder`, `from`, `withDataFrom`, `to`, `payMinFee`, `sendChangeTo`, `build`, `OutputBuilder`, `addTokens` | [Fleet: Transaction building](https://fleet-sdk.github.io/docs/transaction-building) |
| `compile` with `map`, `toHex`, `ensureInclusion`, `setAdditionalRegisters`, `SSigmaProp`, `SGroupElement`, `SColl`, `SByte`, `SInt`, `SLong` | [ErgoDocs: Testing Contracts with MockChain](mockchain-contract-testing.md) |
| `MockChain`, `newParty`, `addParty`, `addBalance`, `utxos`, `balance`, `jumpTo`, `reset`, `execute` | [ErgoDocs: Testing Contracts with MockChain](mockchain-contract-testing.md) |
| `SELF`, `OUTPUTS`, `CONTEXT.dataInputs` | [ErgoDocs: Blockchain Context](blockchain-context.md) |
| `HEIGHT`, `id`, `tokens`, `propositionBytes`, `isDefined`, `sigmaProp` | [ErgoDocs: ErgoScript language specification](lang-spec.md) |
| `propBytes`, `creationInfo`, `R4` | [ErgoDocs: ErgoTree types](types.md) |
| Pool NFT, `R4` rate, `R5` counter, epoch length | [EIP-0023, Oracle Pool 2.0 (proposed)](https://github.com/ergoplatform/eips/pull/41) |
