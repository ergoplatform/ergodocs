---
owner: docs
last_reviewed: 2026-12-24
source_repos:
  - repo: mgpai22/ergpy
    branch: main
    paths:
      - examples
source_of_truth:
  - https://github.com/mgpai22/ergpy/tree/main/examples
  - https://github.com/mgpai22/ergpy/blob/main/ergpy/helper_functions.py
  - https://github.com/mgpai22/ergpy/blob/main/ergpy/appkit.py
---

# Executing a Chained Transaction

A chain of transactions is a sequence of box dependencies. The child spends a box created by the parent. You can prepare both before broadcasting either, provided you know the exact parent output the child will consume.

For a larger example, GetBlok’s [Subpooling transaction groups](https://github.com/GetBlok-io/Subpooling#transaction-group) show how one transaction can feed several independent chains.

For a sequence of Python calls, follow [Sending Chained Transactions](chained-tx.md). The example uses a disposable testnet address and two self-transfers.

## Establish a Blockchain Connection

Use a synchronized node on the intended network. A node validating a child needs access to its parent output, either from the confirmed UTXO set or through an accepted unconfirmed parent in its mempool.

## Set Up Wallet Mnemonic

The example derives the first address of a testnet-only wallet at runtime. The parent pays that address so the same key can authorize the child. With a different recipient or a script, the child must satisfy the actual spending condition on the box. Keep seed phrases out of code and logs.

## Generate an Output Box

| Step | Input | Output used next |
| --- | --- | --- |
| Parent | Confirmed wallet boxes | An explicit 0.1 ERG payment to the test wallet at output index 0 |
| Child | The parent's output at index 0 | A 0.05 ERG payment, with the remaining value covering the child fee and change |

In [ergpy](https://github.com/mgpai22/ergpy/blob/main/ergpy/appkit.py), `get_outputs_to_spend(parent, 0)` returns a list containing one spendable output for the child's `input_box` argument. The index is specific to this example. Check the value, tokens and locking script of the selected output. An output at index 0 is not necessarily a change box.

Each transaction must balance separately. Reserve enough value in any continuation box for the next spend, including its fee and the minimum values of its outputs. Two children trying to spend the same box conflict.

## Submit the Transactions

With [`simple_send`](https://github.com/mgpai22/ergpy/blob/main/ergpy/helper_functions.py), `return_signed=True` lets you build and inspect the chain locally. Call `ergo.txId` to broadcast **each** signed transaction in dependency order. Sending just the final transaction leaves the node without its unsubmitted ancestors.

Check each response and stop on a rejection. If an input changes or a parent is replaced, verify the referenced box IDs and rebuild affected descendants. Mempool acceptance is provisional. See [Transaction lifecycle](transaction-lifecycle.md) for confirmation checks.
