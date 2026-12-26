---
tags:
  - JavaScript
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: fleet-sdk/fleet
    branch: master
    paths:
      - README.md
      - packages/core/src/builder/transactionBuilder.ts
  - repo: dungvn3000/ergo-fleet-sdk-example
    branch: main
    paths:
      - README.md
  - repo: paulmillr/noble-ciphers
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/core%400.13.0-beta.3
  - https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/core%400.13.0-beta.0
  - https://github.com/fleet-sdk/fleet/blob/master/packages/core/src/builder/transactionBuilder.ts
  - https://github.com/fleet-sdk/fleet
  - https://github.com/fleet-sdk/fleet/pull/202
  - https://github.com/dungvn3000/ergo-fleet-sdk-example
  - https://github.com/paulmillr/noble-ciphers
---

# Fleet

[Fleet](https://fleet-sdk.github.io/docs/) lets you easily create Ergo transactions with a pure JS library.

- Easy to use
- Powerful: easily create complex transactions with a fluent API
- Tree-shakeable

For common usage patterns and examples, see [Fleet SDK Recipes](fleet-sdk-recipes.md) and [Testing Contracts with MockChain](mockchain-contract-testing.md).

Fleet handles wallet keys and transaction construction. General-purpose message encryption is a separate concern. [noble-ciphers](https://github.com/paulmillr/noble-ciphers) documents its own algorithms, key and nonce requirements, and audit scope.

September 2025 dev updates noted a Fleet build-tooling migration from `tsup` to `tsdown`, with IIFE browser bundles exported for direct browser use. For production apps, still prefer the package entrypoints documented by Fleet unless you specifically need a no-build browser integration.

July 2025 dev updates said Fleet `v0.10.0` added `AvlTree` serialization support. Later that month, Fleet added ErgoTree construction from `ergoc` JSON output in [fleet#202](https://github.com/fleet-sdk/fleet/pull/202).

## Trying Fleet 0.13

The 0.13 prereleases below require Node.js 22 or later. Keep the versions pinned in the 0.12 tutorials when reproducing their results.

The first beta (`0.13.0-beta.0`) changes several defaults.

- [Core](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/core%400.13.0-beta.0) applies the minimum box value to ERG-only change. A build can select another input or raise `InsufficientInputs` if the remaining change would be too small. Check the final input set and change outputs. `valuePerByte` controls the calculation for change boxes.
- [Wallet](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/wallet%400.13.0-beta.0) automatically looks up keys only for P2PK inputs. Pass an explicit `KeyMap` entry by input index for other scripts. Use `null` for an input requiring no proof. Signing verifies the contents of spending and data inputs against their box IDs.
- [Serializer](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/serializer%400.13.0-beta.0) reads ErgoTrees without the size flag and rejects gaps and unexpected keys in additional registers. When computing a transaction ID during deserialization, it preserves context variable order and [keeps the last value of a repeated key](https://github.com/fleet-sdk/fleet/pull/259).
- [MockChain](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/mock-chain%400.13.0-beta.0) evaluates `HEIGHT` at `chain.height`. Version 0.12.0 uses `chain.height + 1`. Adjust height-boundary tests when migrating and use `mockBlockchainStateContext()` when you need a custom context.

When moving to `0.13.0-beta.3`, check the following cases.

- If a context variable refers to a particular output, [Core](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/core%400.13.0-beta.3) can resolve its final index during `build()`. On an `ErgoUnsignedInput`, use `input.setContextExtension({ 0: ctx => SInt(ctx.outputIndex(output)) })` with the same output builder that you pass to the transaction.
- By default, `TransactionBuilder.build()` throws `InsufficientBoxValue` for an output below the minimum, including the fee output. [MockChain and `execute()`](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/mock-chain%400.13.0-beta.3) also check outputs against `minValuePerByte`.
- [Serializer](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/serializer%400.13.0-beta.3) throws when `SConstant.from()` reads an integer or length past the end of the input. Use `decode()` to get `undefined` on failure, or `decodeAs(register, SColl(SLong))` to require a particular type.

## Testing a first contract

Start with the [height-locked savings box](height-locked-savings-box.md) to compile a script with named constants and test the blocks just before and at the unlock height. The example uses local mock keys.

## Requiring a Specific Input

`TransactionBuilder.from()` supplies candidate boxes to input selection. Its `ensureInclusion` option defaults to `false`, so a supplied contract box may be left out if other boxes satisfy the transaction's asset target. When spending a particular box is part of the contract action, mark it explicitly.

This fragment assumes an existing `TransactionBuilder` named `builder`, a fetched `contractBox`, and additional funding `walletBoxes`:

```typescript
builder
  .from(contractBox, { ensureInclusion: true })
  .from(walletBoxes);
```

Inspect the built transaction's inputs before requesting a signature. Inclusion alone does not satisfy a contract's spending conditions.

For a fixed quote, [read one data input twice](shared-data-input.md). For a rate that changes, [identify an oracle pool by its NFT](oracle-priced-sale.md).

## Examples

- **[Fleet Examples](https://github.com/fleet-sdk/fleet-by-example)**: Repository showcasing various Fleet SDK usage patterns. [`TS`]
- [ergo-fleet-sdk-example](https://github.com/dungvn3000/ergo-fleet-sdk-example): small TypeScript ErgoScript-by-example repository using Fleet SDK patterns.

See the [Fleet SDK examples](https://github.com/fleet-sdk/fleet#fleet-sdk-usage-examples) for sample projects using the SDK.
