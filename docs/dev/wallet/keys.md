---
owner: docs
last_reviewed: 2026-11-26
source_of_truth:
  - https://github.com/bitcoin/bips/tree/master/bip-0044.mediawiki
  - https://github.com/satoshilabs/slips/tree/master/slip-0044.md
---

# Hierarchical keys

[BIP-0044](https://github.com/bitcoin/bips/blob/master/bip-0044.mediawiki) defines a logical hierarchy for deterministic wallets. This is a common standard that is used directly (or used as inspiration) by countless projects in the cryptocurrency sphere.

Such a standard allows end users to move between different wallet software trivially and established the framework for a more cohesive ecosystem to grow.

The standard has five levels as part of its path:

```text
m / 44' / coin_type' / account' / change / address_index
```

[EIP-0003: Deterministic Wallet Standard](https://github.com/ergoplatform/eips/blob/ad0730daaebd9783f8db3c3095187a62851ee132/eip-0003.md) attempts to define a specific `coin_type` for the Ergo ecosystem, as well as a policy for how wallets use the `change` level.

## Coin Type

Registered **coin_type**s can be found in [SLIP-0044](https://github.com/satoshilabs/slips/blob/master/slip-0044.md)

SLIP-0044 is a live registry. Check the current entry when integrating another chain; additions or ticker corrections for other assets do not change Ergo's registered coin type `429`.

We will be using the word **ergo** summed based on the numerical values of the ASCII characters for the **coin_type**. As shown below, this means that our **coin_type** is `429`.

```text
101 + 114 + 103 + 111 = 429
```

Thus our path will look as such:

```text
m / 44' / 429' / account' / change / address_index
```

And the first default key pair for an Ergo wallet will be:

```text
m / 44' / 429' / 0' / 0 / 0
```

## Change

In BIP-44 the constant 0 is used for the external addresses and constant 1 for internal addresses (aka change addresses).

For EIP-3, we instead do not use constant 1 at all. Thus we do not support internal/change addresses, but only external addresses.

As such all wallets supporting EIP-3 should have any change within a transaction go back to the address using constant 0.

This decision was made to simplify the experience for end-users and solidify a cohesive standard for wallets to target in the Ergo ecosystem. A full-blown privacy-preserving mixer is already available within the ecosystem, ErgoMix, and thus the pseudo-anonymity provided by internal addresses is not particularly vital.

That said, in the future new wallets are more than welcome to create a new EIP for wallets that may wish to support internal addresses as well as an alternate standard (if valuable use cases arise).

## Derived Addresses

An EIP-3 wallet uses the external branch (`0`). The actual change address depends on the wallet. In the [reference node](wallet.md#sending-funds), an explicit change address must belong to the wallet. [Node versions 4.0.13 through 4.0.15](https://www.ergoforum.org/t/an-issue-with-change-address-of-node-wallet/2940) could send change to the root address even when the wallet did not display it. Compare the addresses returned by your wallet with a known receiving address during recovery.

## Deriving Addresses

On your trusted local node, [authorize in Swagger UI](swagger.md#authorization-process-via-swagger-ui), unlock the wallet and choose `POST /wallet/deriveKey`. Supply the path as a JSON object.

```json
{"derivationPath": "m/44'/429'/0'/0/0"}
```

The [wallet route](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) returns an `address`. Change only the last index to derive another address on the same branch. Check `GET /wallet/addresses` for addresses already tracked by the wallet.
