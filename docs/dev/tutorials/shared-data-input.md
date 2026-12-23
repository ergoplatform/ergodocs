---
tags:
  - fleet-sdk
  - mock-chain
  - javascript
  - ergoscript
  - Data Inputs
  - tutorial
owner: docs
last_reviewed: 2026-12-23
---

# Read the same box in two transactions

A print shop quotes 20,000,000 nanoErgs per job. A customer has two jobs to pay for. Each job has its own funding [box](box.md), but both use the price in [register](registers.md) `R4` of one quote box.

Use Fleet to build both transactions and run them on a local mock chain. After each payment, check which box IDs still exist. You’ll also try exchanging the quote for another box from the same publisher with the same price.

| Transaction | Spend with `.from()` | Read with `.withDataFrom()` | Job boxes left |
| --- | --- | --- | --- |
| First payment | First job | Original quote | Second job |
| Second payment | Second job | Original quote | None |

The [data input](read-only-inputs.md) supplies the rate. Its own balance contributes nothing to either payment. The job box covers the price and miner fee, and the customer receives the change.

## Set up

Use Node.js 22 and npm in an empty directory. Only package installation requires network access. All boxes, keys and balances are test fixtures. You don’t need a wallet or node, and nothing is broadcast.

```bash
mkdir shared-quote && cd shared-quote
npm init -y
npm pkg set overrides.diff=8.0.3
npm install --ignore-scripts --save-exact @fleet-sdk/core@0.12.0 @fleet-sdk/compiler@0.12.0 @fleet-sdk/mock-chain@0.12.0
```

The npm override selects a [patched version of `diff`](https://github.com/advisories/GHSA-73rr-hh4g-fpgx), a dependency of MockChain 0.12.0.

## Build and check both payments

Save this complete program as `read.mjs`. The publisher creates two boxes so you can test the difference between a matching value and a matching ID. The script pins the original ID at compile time. The customer signs each payment. The publisher never signs.

```js
import assert from "node:assert/strict";
import {
  OutputBuilder, SByte, SColl, SGroupElement, SLong, SSigmaProp, TransactionBuilder
} from "@fleet-sdk/core";
import { compile } from "@fleet-sdk/compiler";
import { MockChain } from "@fleet-sdk/mock-chain";

const chain = new MockChain({ height: 1_200_000 });
const publisher = chain.newParty("Publisher");
const printer = chain.newParty("Printer");
const customer = chain.newParty("Customer");
const rate = 20_000_000n; // nanoErgs per print job

for (let i = 0; i < 2; i++) {
  publisher.addBalance({ nanoergs: 5_000_000n }, { R4: SLong(rate).toHex() });
}
const [quote, copy] = publisher.utxos.toArray();
assert.notEqual(quote.boxId, copy.boxId);

const script = `{
  val refs = CONTEXT.dataInputs
  customerPK && sigmaProp(
    INPUTS.size == 1 && refs.size == 1 &&
    refs(0).id == quoteId &&
    OUTPUTS(0).propositionBytes == printerTree &&
    OUTPUTS(0).value == refs(0).R4[Long].get
  )
}`;
const tree = compile(script, { map: {
  customerPK: SSigmaProp(SGroupElement(customer.key.publicKey)),
  quoteId: SColl(SByte, quote.boxId),
  printerTree: SColl(SByte, printer.ergoTree)
} });
const jobs = chain.addParty(tree.toHex(), "Print jobs");
jobs.addBalance({ nanoergs: 50_000_000n });
jobs.addBalance({ nanoergs: 60_000_000n });
const [first, second] = jobs.utxos.toArray();

function buildJob(job, references, amount) {
  return new TransactionBuilder(chain.height)
    .from(job)
    .withDataFrom(references)
    .to(new OutputBuilder(amount, printer.address))
    .sendChangeTo(customer.address)
    .payMinFee()
    .build();
}

const reject = { signers: [customer], throw: false };
assert.equal(chain.execute(buildJob(first, [], rate), reject), false);
assert.equal(chain.execute(buildJob(first, [copy], rate), reject), false);
assert.equal(chain.execute(buildJob(first, [quote], rate - 1n), reject), false);
assert.equal(jobs.utxos.length, 2);
console.log("Rejected missing quote, lookalike quote and underpayment");

for (const job of [first, second]) {
  const tx = buildJob(job, [quote], rate);
  assert.equal(tx.inputs[0].boxId, job.boxId);
  assert.equal(tx.dataInputs[0].boxId, quote.boxId);
  assert.equal(chain.execute(tx, { signers: [customer] }), true);
  assert.equal(jobs.utxos.exists(job.boxId), false);
  const unspent = publisher.utxos.exists(quote.boxId);
  assert.equal(unspent, true);
  console.log("Jobs left:", jobs.utxos.length, "Quote unspent:", unspent);
}
assert.equal(printer.balance.nanoergs, 2n * rate);
```

## Verify the result

Run the program.

```bash
node read.mjs
```

Expected output

```text
Rejected missing quote, lookalike quote and underpayment
Jobs left: 1 Quote unspent: true
Jobs left: 0 Quote unspent: true
```

The first three attempts all use the first job. With `throw: false`, MockChain returns `false` on failure. Both job boxes remain available. The loop then spends each job once, checking the quote by its original ID after each payment. The final assertion checks the printer received exactly twice the quoted rate.

The `INPUTS.size == 1` check counts spending inputs only. The quote appears separately in `CONTEXT.dataInputs`. Limiting this example to one job per payment also keeps two jobs from counting the same output as payment for both.

## Try changing the ID check

In the local example, remove just the line `refs(0).id == quoteId &&` and run the program again. The assertion for `[copy]` now fails with `true !== false`. Without that comparison the second box satisfies the remaining checks. Restore the line and rerun to see both payments succeed again.

Pinning a box ID works for a fixed quote while it remains unspent. If the publisher spends it to issue a replacement, the replacement has a new ID. These job scripts would still require the old box and could become unspendable. MockChain 0.12.0 does not enforce the unspent status of data inputs. The [oracle sale example](oracle-priced-sale.md) shows how to reproduce this limitation with a refreshed price. A service with changing prices needs a way to recognize updated quotes and handle unavailable ones.

## Troubleshooting

- **The first valid payment fails.** Check that `R4` was written with `SLong` and read as `R4[Long]`. Also check that the printer’s payment is the first output, since the script checks `OUTPUTS(0)`.
- **The quote appears under `tx.inputs`.** Pass only the job to `.from()`. Pass the quote to `.withDataFrom()` so the publisher’s box stays available.

For more examples of checking outputs and signatures, see [Testing Contracts with MockChain](mockchain-contract-testing.md).
