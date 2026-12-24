---
tags:
  - Chained Transactions
  - Transactions
  - ergpy
  - Python
  - Tutorial
  - Guide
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

# Sending Chained Transactions

A child transaction can spend a specific output of its parent before the parent is confirmed. Here we sign two testnet transactions that send ERG back to the same disposable address. Each transaction pays a fee. See [how the boxes fit together](chained.md) for the dependencies.

## Establish a Connection to the Blockchain

This example uses the [ergpy examples](https://github.com/mgpai22/ergpy/tree/main/examples) and its Java Appkit bindings. It assumes a working ergpy installation and a synchronized [testnet node](testnet-resources.md) listening on loopback. Run the snippets in order in the same Python session.

```python
from getpass import GetPassWarning, getpass
import warnings

from ergpy import appkit, helper_functions

node_url = "http://127.0.0.1:9052"
if appkit.get_node_info(node_url).lower() != "testnet":
    raise RuntimeError("Expected a local testnet node")
ergo = appkit.ErgoAppKit(node_url=node_url)
```

## Wallet Mnemonic

Use a separate testnet-only wallet with no mnemonic passphrase. Never use a production seed or put a phrase in source code. On a trusted local terminal, read the disposable phrase without echo and derive the first address.

```python
with warnings.catch_warnings():
    warnings.simplefilter("error", GetPassWarning)
    mnemonic = getpass("Disposable testnet mnemonic: ").strip()
if not mnemonic:
    raise ValueError("A testnet mnemonic is required")
sender = helper_functions.get_wallet_address(
    ergo=ergo, amount=1, wallet_mnemonic=mnemonic
)[0]
print("Testnet address:", sender)
```

Confirm the address matches your test wallet. Use confirmed, token-free testnet funds sufficient for a 0.1 ERG output, the parent's miner fee and any required change. If you need to fund the address first, wait for confirmation and refresh the node context before continuing.

## Create an Output Box

In [`simple_send`](https://github.com/mgpai22/ergpy/blob/main/ergpy/helper_functions.py), `return_signed=True` returns the signed transaction without submitting it. The first explicit parent output pays the sender. Pass that output to the child as an input so the helper does not select another box from the wallet.

```python
parent = helper_functions.simple_send(
    ergo=ergo,
    amount=[0.1],
    receiver_addresses=[sender],
    wallet_mnemonic=mnemonic,
    return_signed=True,
)
parent_input = appkit.get_outputs_to_spend(parent, 0)
if parent_input.get(0).getValue() != 100_000_000:
    raise ValueError("Unexpected parent output value")

child = helper_functions.simple_send(
    ergo=ergo,
    amount=[0.05],
    receiver_addresses=[sender],
    wallet_mnemonic=mnemonic,
    input_box=parent_input,
    return_signed=True,
)
```

The amounts passed to `simple_send` are in ERG. `getValue()` returns nanoERG. The child spends 0.1 ERG, sends 0.05 ERG back to the same address and returns change after its own fee. Inspect the signed transactions, including scripts, fees and change, before submission. Stop here for a signing-only exercise.

## Submit the Transactions

[`ergo.txId`](https://github.com/mgpai22/ergpy/blob/main/ergpy/appkit.py) **submits** the transaction and returns its ID. Only run these lines if you intend to broadcast both transactions on testnet. Submit the parent first. If it fails, stop.

```python
parent_id = ergo.txId(parent)
print("Submitted parent:", parent_id)
child_id = ergo.txId(child)
print("Submitted child:", child_id)
```

If the node does not yet recognize the parent, check its mempool and confirmed chain before retrying the child. A fixed delay cannot guarantee acceptance. If the parent changes, rebuild the child against the correct new output. Track confirmations for both IDs as described in the [transaction lifecycle](transaction-lifecycle.md).
