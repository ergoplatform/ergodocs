---
tags:
  - fleet-sdk
  - mock-chain
  - typescript
  - ergoscript
  - smart-contracts
  - p2s
  - height-lock
  - tutorial
owner: docs
last_reviewed: 2026-12-12
---

# Your First Contract: a Height-Locked Savings Box

In this tutorial you write a small ErgoScript contract that locks ERG until a chosen block height, turn it into an address, and prove on a local mock chain that:

1. Alice can deposit ERG into it.
2. The owner cannot withdraw through the script before the unlock height.
3. At or above the unlock height, the script still requires the owner’s signature.

Everything runs on your machine with [Fleet SDK](fleet.md) and `@fleet-sdk/mock-chain`. You need no wallet, no node and no ERG. It takes about 20 minutes.

!!! tip "Already comfortable with contracts?"
    This page is a first project. For multi-party escrow, covenants and attack tests, continue with [Testing Contracts with MockChain](mockchain-contract-testing.md).

## What You Will Build

A savings box is a [box](box.md) whose guard script says: *"spend me only if the owner signs and the chain has reached block `unlockHeight`"*. In ErgoScript that is one line:

```scala
{
  ownerPK && sigmaProp(HEIGHT >= unlockHeight)
}
```

- `ownerPK` is a `SigmaProp`: it is true only when the transaction carries a signature from the owner's key.
- `HEIGHT` is the height of the block that will include the spending transaction.
- `sigmaProp(...)` turns a plain `Boolean` into a `SigmaProp`, so the two conditions can be combined with `&&`.

`ownerPK` and `unlockHeight` are not defined in the script. You pass them in when you compile it, so each owner and unlock height gives a different contract and a different address.

## Prerequisites

- Node.js 24 and npm
- A terminal and a text editor

## 1. Create the Project

```bash
mkdir ergo-savings-lock && cd ergo-savings-lock
npm init -y
npm pkg set type="module" scripts.test="vitest run" overrides.diff=8.0.3
npm install --ignore-scripts --save-exact -D typescript@5.9.3 vitest@5.1.2 @fleet-sdk/core@0.12.0 @fleet-sdk/compiler@0.12.0 @fleet-sdk/serializer@0.11.0 @fleet-sdk/mock-chain@0.12.0
```

The override selects a [patched version of `diff`](https://github.com/advisories/GHSA-73rr-hh4g-fpgx) for MockChain 0.12.0. Keep the generated lockfile for repeat installs.

Add a `tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ESNext",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "skipLibCheck": true
  }
}
```

## 2. Write the Contract and the Tests

Create a `tests` directory and save `tests/savingsLock.spec.ts` with the full file below. The sections after it walk through each part.

```ts
import { describe, it, expect, beforeEach, afterEach } from "vitest";
import { ErgoAddress, Network, OutputBuilder, TransactionBuilder } from "@fleet-sdk/core";
import { SGroupElement, SInt, SSigmaProp } from "@fleet-sdk/serializer";
import { compile } from "@fleet-sdk/compiler";
import { MockChain } from "@fleet-sdk/mock-chain";

const SAVINGS_LOCK_SCRIPT = `{
  ownerPK && sigmaProp(HEIGHT >= unlockHeight)
}`;

const START_HEIGHT = 1_200_000;
const BLOCKS_PER_DAY = 720;
const DEPOSIT = 5_000_000_000n; // 5 ERG

describe("Savings lock", () => {
  const mockChain = new MockChain({ height: START_HEIGHT });
  const alice = mockChain.newParty("Alice");
  const bob = mockChain.newParty("Bob");
  const unlockHeight = START_HEIGHT + 30 * BLOCKS_PER_DAY;

  const ergoTree = compile(SAVINGS_LOCK_SCRIPT, {
    map: {
      ownerPK: SSigmaProp(SGroupElement(alice.key.publicKey)),
      unlockHeight: SInt(unlockHeight)
    }
  });
  const savingsLock = mockChain.addParty(ergoTree.toHex(), "Savings Lock");

  beforeEach(() => {
    alice.addBalance({ nanoergs: 10_000_000_000n });
  });

  afterEach(() => {
    mockChain.reset();
    mockChain.jumpTo(START_HEIGHT);
  });

  function deposit() {
    const tx = new TransactionBuilder(mockChain.height)
      .from(alice.utxos)
      .to(new OutputBuilder(DEPOSIT, savingsLock.address))
      .sendChangeTo(alice.address)
      .payMinFee()
      .build();
    expect(mockChain.execute(tx, { signers: [alice] })).to.be.true;
  }

  function withdrawTo(recipient: string) {
    return new TransactionBuilder(mockChain.height)
      .from(savingsLock.utxos)
      .to(new OutputBuilder(DEPOSIT - 1_100_000n, recipient))
      .payMinFee()
      .build();
  }

  it("prints the P2S address", () => {
    const testnet = ErgoAddress.fromErgoTree(ergoTree.toHex(), Network.Testnet).encode();
    console.log("P2S (testnet):", testnet);
    expect(ErgoAddress.decode(testnet).ergoTree).to.equal(ergoTree.toHex());
  });

  it("locks the deposit", () => {
    deposit();
    expect(savingsLock.balance).to.deep.equal({ nanoergs: DEPOSIT, tokens: [] });
  });

  it("rejects a withdrawal before the unlock height", () => {
    deposit();
    mockChain.jumpTo(unlockHeight - 2); // next block is unlockHeight - 1
    const tx = withdrawTo(alice.address.encode());
    expect(mockChain.execute(tx, { signers: [alice], throw: false })).to.be.false;
    expect(savingsLock.balance.nanoergs).to.equal(DEPOSIT);
  });

  it("lets Alice withdraw once the next block reaches the unlock height", () => {
    deposit();
    mockChain.jumpTo(unlockHeight - 1); // next block is unlockHeight
    const before = alice.balance.nanoergs;
    const tx = withdrawTo(alice.address.encode());
    expect(mockChain.execute(tx, { signers: [alice] })).to.be.true;
    expect(savingsLock.balance.nanoergs).to.equal(0n);
    expect(alice.balance.nanoergs).to.equal(before + DEPOSIT - 1_100_000n);
  });

  it("rejects Bob even after the unlock height", () => {
    deposit();
    mockChain.jumpTo(unlockHeight + BLOCKS_PER_DAY);
    const tx = withdrawTo(bob.address.encode());
    expect(mockChain.execute(tx, { signers: [bob], throw: false })).to.be.false;
    expect(savingsLock.balance.nanoergs).to.equal(DEPOSIT);
  });
});
```

### Compiling with named constants

```ts
const ergoTree = compile(SAVINGS_LOCK_SCRIPT, {
  map: {
    ownerPK: SSigmaProp(SGroupElement(alice.key.publicKey)),
    unlockHeight: SInt(unlockHeight)
  }
});
```

`compile()` turns the script into an `ErgoTree`, the bytes the chain actually stores in a box. The `map` option fills in the named constants with typed values: Alice's public key as a `SigmaProp`, and the unlock height as an `Int`. This is safer than building the script with string interpolation.

`ErgoAddress.fromErgoTree(..., Network.Testnet)` encodes the same tree as a pay-to-script (P2S) address. The address printed by this example belongs to a temporary mock key. Do not send funds to it.

### Depositing

`deposit()` builds a normal payment from Alice to the contract address with `TransactionBuilder`: one output of 5 ERG to `savingsLock.address`, change back to Alice, and the minimum miner fee. `mockChain.execute()` signs it with Alice's key, runs every input's script, and applies the transaction to the mock chain if it is valid.

### Withdrawing

`withdrawTo()` spends the contract box. The output value is the deposit minus `1_100_000n` nanoERG, which is exactly what `payMinFee()` adds as the fee output, so the transaction burns no ERG.

The test case "rejects Bob even after the unlock height" shows that the height alone is not enough: Bob builds a valid-looking transaction to himself, but he cannot produce Alice's signature, so `ownerPK` is false.

### Off by one block: `HEIGHT` is the next block

During block validation, `HEIGHT` is the height of the block containing the transaction. For a candidate extending the current tip, that is the tip height **plus one**. The tests reflect this:

| Chain tip (`mockChain.height`) | `HEIGHT` seen by the script | Alice's withdrawal |
| --- | --- | --- |
| `unlockHeight - 2` | `unlockHeight - 1` | rejected |
| `unlockHeight - 1` | `unlockHeight` | accepted |

The mock chain follows the same rule: the pre-header it builds for each `execute()` call sits one block above `mockChain.height`. Keep this in mind whenever you test a deadline.

## 3. Run It

```bash
npm test
```

You should see the testnet P2S address printed and five passing tests:

```text
stdout | tests/savingsLock.spec.ts > Savings lock > prints the P2S address
P2S (testnet): 3...

 ✓ tests/savingsLock.spec.ts (5 tests)

 Test Files  1 passed (1)
      Tests  5 passed (5)
```

The address differs on every run, because `mockChain.newParty()` generates a fresh key for Alice each time, and the key is part of the contract.

## 4. Try It Yourself

Change one thing at a time and predict the result before you run `npm test`:

- Replace `HEIGHT >= unlockHeight` with `HEIGHT > unlockHeight`. Which test fails, and at which chain tip would Alice's withdrawal start to pass?
- Remove `ownerPK &&` from the script. Which test now fails, and why is this contract unsafe after the unlock height?
- Lock for 7 days instead of 30. Ergo targets a 2-minute block interval, so one day is about 720 blocks; the real time to reach a height varies.

## Before Using Real Funds

This tutorial uses generated test keys on a mock chain. Before locking real ERG:

- Compile the contract with your own public key and double-check the unlock height against the current chain height.
- Try the full deposit and withdrawal on [Testnet](testnet.md) first, using the `Network.Testnet` address.
- Remember that the owner's signature cannot unlock the box early. If you lose the owner's key, the funds are lost too.
- The lock does not protect against [storage rent](rent.md): once a box has been unspent for about four years, miners can collect rent from it without the owner's signature, or spend it entirely if its value does not cover the rent. Keep lock periods well below four years.

## Related Documentation

- [ErgoScript](ergoscript.md)
- [Fleet SDK](fleet.md)
- [Fleet SDK Recipes](fleet-sdk-recipes.md)
- [Testing Contracts with MockChain](mockchain-contract-testing.md)
- [Create a P2S Address](create-a-p2s.md)
