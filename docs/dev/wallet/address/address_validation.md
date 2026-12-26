---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: fleet-sdk/fleet
    branch: master
    paths:
      - packages/core/src/models/ergoAddress.ts
source_of_truth:
  - https://github.com/fleet-sdk/fleet/tree/master/packages/core/src/models/ergoAddress.ts
---

# Address validation

[ergo-simple-addresses](https://github.com/kushti/ergo-simple-addresses) provides Java utilities. In TypeScript, see [Fleet’s address model](https://github.com/fleet-sdk/fleet/blob/master/packages/core/src/models/ergoAddress.ts). Exchange operators should also check the [integration guide](guide.md).

Use `validateAddress()` for a structural check, then compare the decoded network with the network your application expects. A valid testnet address must still be rejected for a mainnet withdrawal.

In the [Fleet core 0.13 beta](https://github.com/fleet-sdk/fleet/releases/tag/%40fleet-sdk/core%400.13.0-beta.0), `validateAddress()` returns `false` for malformed strings. It rejects message hashes, unknown address types, invalid networks and P2SH payloads of the wrong length. Earlier builds can throw on malformed text, so handle errors when supporting both versions.

The [node address decoder](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/data/shared/src/main/scala/org/ergoplatform/ErgoAddress.scala#L289-L329) separates the prefix byte, content and four-byte checksum. The lengths below refer only to the content, excluding the prefix and checksum.

| Type | Mainnet prefix | Testnet prefix | Content |
| --- | --- | --- | --- |
| P2PK | `0x01` | `0x11` | 33-byte compressed public key |
| P2SH | `0x02` | `0x12` | 24-byte hash of the serialized proposition |
| P2S | `0x03` | `0x13` | Serialized ErgoTree of variable length |

The [Fleet beta validator](https://github.com/fleet-sdk/fleet/blob/dde73b63733bbec630e1bc5a7e76ce859f907b0c/packages/core/src/models/utils.ts#L71-L107) checks the address format. For P2S it does not parse the script. Verify the intended recipient and [address type](address_types.md) separately.

For example, this mainnet P2S address

> 88dhgzEuTXaRxf1rbqBRZ6Zbw9iigdB4PCdjyFKLrk22gnmjKcxZBe53vqJVetRa4tTNF9oowQWPp2c6

decodes to a `03` prefix, 54 bytes of script and the checksum `8c 23 55 af`.

> **03** 10 02 04 a0 0b 08 cd 02 a1 f5 67 16 cb 8d f4 fe b9 37 14 37 90 4b 91 25 b8 2d b9 39 23 8c d7 d9 48 78 6d b3 3d e3 13 9f ea 02 d1 92 a3 9a 8c c7 a7 01 73 00 73 01 8c 23 55 af
