---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ScorexFoundation/sigmastate-interpreter
    branch: develop
    paths:
      - core/shared/src/main/scala/sigma/data/SigmaBoolean.scala
source_of_truth:
  - https://github.com/ScorexFoundation/sigmastate-interpreter/tree/develop/core/shared/src/main/scala/sigma/data/SigmaBoolean.scala
---

# SigmaBoolean

`SigmaBoolean` is the interpreter's representation of a proposition, such as a requirement to prove knowledge of the secret corresponding to a public key. In ErgoScript, expressions that represent these conditions have type `SigmaProp`.

## Exploring SigmaBoolean Structure

A [`SigmaBoolean`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/core/shared/src/main/scala/sigma/data/SigmaBoolean.scala#L12-L21) describes a tree. Its `size` counts nodes, and `opCode` identifies the node for serialization. A `ProveDlog` leaf holds a public key. A conjunction, disjunction or threshold node combines child propositions.

The [proposition codes](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/core/shared/src/main/scala/sigma/data/SigmaPropCodes.scala) describe this tree. For example, `CAND` uses `0x96`. The ErgoTree expression `SigmaAnd` that builds a conjunction has a different [operation code](lang-ops.md#opcodes), `0xea`.

## Serializing SigmaBoolean from a P2PK Address

A [P2PK address](address_types.md) contains a compressed public key. Choose the byte format required by the receiving API. For a standard P2PK address, let `K` be the complete 33-byte compressed key. Each row below shows the bytes in order.

| Representation | Hex layout | Bytes |
| --- | --- | ---: |
| Decoded address | `01` (mainnet) or `11` (testnet), `K`, four checksum bytes | 38 |
| Raw `SigmaBoolean` (`ProveDlog`) | `cd`, `K` | 34 |
| Serialized `SigmaProp` constant | `08 cd`, `K` | 35 |
| Standard P2PK ErgoTree | `00 08 cd`, `K` | 36 |

The [address decoder](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L289-L316) checks the network and checksum. The [proposition serializer](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/core/shared/src/main/scala/sigma/data/SigmaBoolean.scala#L35-L46) writes the node code followed by its data. Preserve the key's first byte (`02` or `03`). Replacing it can change the key. Neither the address prefix nor its checksum belongs in the proposition.

### Reading a Base58 address (TypeScript) { #serialization-with-bs58-typescript }

A Base58 decoder such as `bs58` only gives you bytes. Validate the address first. This example uses [Fleet Core 0.12.0](https://github.com/fleet-sdk/fleet/blob/a742312ea5cf0339c407bccfbda3243fdd52a8e5/packages/core/src/models/ergoAddress.ts) and `@fleet-sdk/crypto` 0.11.0. Pass the expected network explicitly.

```typescript
import { AddressType, ErgoAddress, Network } from "@fleet-sdk/core";
import { base58 } from "@fleet-sdk/crypto";

export function p2pkProposition(text: string, expected: Network): Uint8Array {
  const address = ErgoAddress.decode(text);
  const bytes = base58.decode(text);
  if (address.network !== expected || bytes.length !== 38 ||
      bytes[0] !== expected + AddressType.P2PK) {
    throw new Error("Expected a P2PK address on the selected network");
  }
  const key = bytes.subarray(1, 34);
  return Uint8Array.of(0xcd, ...key);
}
```

### Serialization using Fleet (TypeScript)

For a typed constant, [Fleet](fleet.md) can extract the key and [serialize the constant](https://github.com/fleet-sdk/fleet/blob/7d06847afea124c5fdc71c0e8d813db0a1791978/packages/serializer/src/sigmaConstant.ts) directly. This standalone example uses `@fleet-sdk/core` 0.12.0 and `@fleet-sdk/serializer` 0.11.0.

```typescript
import { AddressType, ErgoAddress, Network } from "@fleet-sdk/core";
import { SGroupElement, SSigmaProp } from "@fleet-sdk/serializer";

export function p2pkConstant(text: string, expected: Network): Uint8Array {
  const address = ErgoAddress.decode(text);
  if (address.network !== expected ||
      ErgoAddress.getAddressType(text) !== AddressType.P2PK) {
    throw new Error("Expected a P2PK address on the selected network");
  }
  const [key] = address.getPublicKeys();
  if (!key || key.length !== 33) throw new Error("Invalid public key");
  return SSigmaProp(SGroupElement(key)).toBytes();
}
```

If an API requires Base64 or hex, encode the requested byte sequence once. Check whether it expects a proposition, a typed constant or a full script.

### ErgoTree and its Role in Transactions

The [standard P2PK script](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L94-L106) stores one `SigmaProp` constant inline after a `00` header. For this script the header comes before the entire typed constant, including the `08` type byte. Other [ErgoTrees](ergotree.md) can use different headers, separate constants and more complex expressions. Use the appropriate script serializer for those cases.
