# Address Types

The [address encoder](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L271-L281) combines the network and address type into one prefix byte. Network values are:

* Mainnet - `0x00`
* Testnet - `0x10`

Address types are (semantics described below):

* `0x01` - Pay-to-PublicKey(P2PK) address
* `0x02` - Pay-to-Script-Hash(P2SH)
* `0x03` - Pay-to-Script(P2S)

For an address type, we form content bytes as follows:

* **P2PK** - serialized (compressed) public key
* **P2SH** - the first 24 bytes of the Blake2b256 hash of the serialized guarding proposition
* **P2S** - the serialized ErgoTree

A P2PK output requires a proof for the public key. A P2S output carries the script directly. A P2SH output uses a wrapper that checks the proposition supplied when spending.

These are [public examples](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L43-L58) for decoding. Never use them as payment destinations.

Here are some examples of the various types of addresses you'll see on the testnet:

* **P2PK** (`3WvsT2Gm4EpsM9Pg18PdY6XyhNNMqXDsvJTbbf6ihLvAmSb7u5RN`)
* **P2SH** (`rbcrmKEYduUvADj9Ts3dSVSG27h54pgrq5fPuwB`)
* **P2S** (`Ms7smJwLGbUAjuWQ`)

Mainnet examples:

* **P2PK** (`9fRAWhdxEsTcdb8PhGNrZfwqa65zfkuYHAMmkQLcic1gdLSV5vA`)
* **P2SH** (`8UApt8czfFVuTgQmMwtsRBZ4nfWquNiSwCWUjMg`)
* **P2S** (`4MQyML64GnzMxZgm`, `BxKBaHkvrTvLZrDcZjcsxsF7aSsrN73ijeFZXtbj4CXZHHcvBtqSxQ`)

> For [address validation](address_validation.md), decode the full address and check the prefix byte and checksum. A leading Base58 character alone cannot establish the network and type.

## Summary

* **Prefix byte** = `network type + address type`
  * (for example, P2S script on the testnet starts with `0x13` before Base58)
* **checksum** = `leftmost_4_bytes (blake2b256 (prefix byte || content bytes))`
* **address** = `Base58(prefix byte || content bytes || checksum)`

## P2S vs P2SH

With P2S, the script is available from the output. With P2SH, keep the original proposition bytes and any information needed to satisfy the script. A hash alone cannot supply those bytes.

When creating a [P2SH address from an ErgoTree](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L193-L217), the reference implementation substitutes segregated constants and serializes the resulting proposition before hashing. Hashing the entire serialized ErgoTree, including its header, gives a different input.

To spend the standard [P2SH output](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L144-L186), provide the serialized proposition as `Coll[Byte]` in context variable `126` for that input. The wrapper checks the hash and evaluates the proposition. Anyone inspecting that spend can see the supplied bytes.

For reusable contract templates, see [EIP-5](eip5.md).
