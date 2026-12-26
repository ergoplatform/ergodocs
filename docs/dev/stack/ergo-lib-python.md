---
owner: docs
last_reviewed: 2026-09-07
source_repos:
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - bindings/ergo-lib-python
source_of_truth:
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python
  - https://github.com/ergoplatform/sigma-rust/commit/1e9b80b976aa063f94bc8aed1d989567b4299998
---

# ergo-lib-python Documentation

## Overview

`ergo-lib-python` provides [Python](python.md) bindings for the core [`sigma-rust`](sigma-rust.md) library (implemented in [Rust](rust.md)), enabling interaction with the [Ergo blockchain](why.md) directly from Python applications. The underlying Rust implementation can be found in the `sigma-rust` repository: `https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python`.

This library equips developers with tools to:

* Build and structure [Ergo transactions](transactions.md).
* Generate cryptographic keys and [wallet addresses](address.md).
* Sign transactions securely.
* Utilize various Ergo-specific data types and chain structures.

These changes on the [development branch](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python) may be newer than the published Python package.

* Python 3.14 support is enabled through newer `pyo3`.
* Header `nBits` uses an unsigned 32-bit representation.
* Dlog public images are precomputed in wallet key paths, reducing repeated elliptic-curve work when signing or deriving public images.
* Type stubs expose the precise `ErgoBoxCandidate(value=..., script=..., creation_height=...)` constructor, so named-argument calls like the examples below are checked correctly.

## Installation

The examples below use Python 3.12 and [ergo-lib-python 0.28.0](https://pypi.org/project/ergo-lib-python/0.28.0/). Check the available wheels for your Python version and platform.

```bash
python -m pip install ergo-lib-python==0.28.0
```

## Core Concepts & Usage Examples

Run the three snippets in order in one Python process. They use a disposable address and synthetic [input boxes](box-structure.md). Nothing connects to a node, signs a transaction or moves funds. Never send funds to these example addresses.

**1. Generate Mnemonic and Address**

Create a temporary mnemonic and derive the first two EIP-3 addresses. Print only the public address. Keep real recovery phrases out of code, logs and terminal output.

```python
from ergo_lib_python.wallet import MnemonicGenerator, ExtSecretKey, DerivationPath
from ergo_lib_python.chain import NetworkPrefix

# Generate a 128-bit entropy mnemonic using the English wordlist
mnemonic = MnemonicGenerator("english", 128).generate()

master = ExtSecretKey.from_mnemonic(mnemonic, password="")
address = master.derive(DerivationPath()).public_key().address()
recipient = master.derive(DerivationPath(address_indices=[1])).public_key().address()

print(f"Example address: {address.to_str(NetworkPrefix.Mainnet)}")
```

**2. Build a Simple ERG Transfer Transaction**

Use a fictional 4 ERG input and build an unsigned 1 ERG transfer. The selector needs the transfer amount plus the fee. The builder sends any change to `address`. In a real application, use current unspent boxes and the current chain height.

```python
from ergo_lib_python.chain import ErgoBox, ErgoBoxCandidate
from ergo_lib_python.transaction import TxBuilder, TxId
from ergo_lib_python.wallet import select_boxes_simple

height = 1_000_000
fee = 1_000_000  # nanoERG


def example_input(index):
    candidate = ErgoBoxCandidate(
        value=4_000_000_000, script=address, creation_height=height - 1
    )
    return ErgoBox.from_box_candidate(candidate, TxId(bytes(32)), index)


input_boxes = [example_input(0)]
payment = ErgoBoxCandidate(
    value=1_000_000_000, script=recipient, creation_height=height
)
selection = select_boxes_simple(
    inputs=input_boxes, target_balance=payment.value + fee, target_tokens=[]
)
unsigned_tx = TxBuilder(
    box_selection=selection,
    output_candidates=[payment],
    current_height=height,
    fee_amount=fee,
    change_address=address,
).build()

print(f"Unsigned transaction ID: {bytes(unsigned_tx.id).hex()}")
```

**3. Mint a Token (e.g., an NFT)**

Use a different synthetic input for this transaction. Derive the new token ID from the **first selected input**. The selector can reorder boxes. Mint one indivisible unit and put it in an output worth 0.1 ERG.

```python
from ergo_lib_python.chain import Token, TokenId

input_boxes = [example_input(1)]
box_value = 100_000_000
selection = select_boxes_simple(
    inputs=input_boxes, target_balance=box_value + fee, target_tokens=[]
)
token_id = TokenId.from_box_id(selection.boxes[0].box_id)
token_to_mint = Token(token_id=token_id, amount=1)

mint_candidate = ErgoBoxCandidate(
    value=box_value,
    script=recipient,
    creation_height=height,
    mint_token=token_to_mint,
    mint_token_name="MyAwesomeNFT",
    mint_token_desc="Example collectible",
    mint_token_decimals=0,
)
unsigned_tx = TxBuilder(
    box_selection=selection,
    output_candidates=[mint_candidate],
    current_height=height,
    fee_amount=fee,
    change_address=address,
).build()

print(f"Unsigned mint transaction ID: {bytes(unsigned_tx.id).hex()}")
print(f"Token ID: {bytes(token_to_mint.token_id).hex()}")
```

## API Reference

See the [Python binding documentation](https://ergo-lib-python.readthedocs.io/en/latest/) and the [transaction examples](https://ergo-lib-python.readthedocs.io/en/latest/examples.html#build-transaction). For the exact signatures in an installed release, check its `.pyi` files in `ergo_lib_python/chain`, `ergo_lib_python/transaction` and `ergo_lib_python/wallet`.
