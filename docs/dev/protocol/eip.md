---
tags:
  - EIP
owner: docs
last_reviewed: 2026-12-23
source_of_truth:
  - https://github.com/ergoplatform/eips/pull/112
  - https://github.com/ergoplatform/eips/pull/111
  - https://github.com/ergoplatform/eips
  - https://github.com/ergoplatform/eips/pull/103
  - https://github.com/ergoplatform/eips/pull/105
---

# Ergo Improvement Proposals (EIPs)

Ergo Improvement Proposals (EIPs) are a set of guidelines and standards designed for the continuous improvement of Ergo. These proposals encompass a wide range of aspects, including but not limited to, core protocol specifications, client APIs, dApp/contract standards, and more.

Here are some of the EIPs that have been proposed and implemented:

- [x] [EIP-0001: UTXO-Set Scanning Wallet API](eip1.md): This EIP focuses on extending the wallet to serve the needs of external applications by providing a flexible scanning interface.
- [x] [EIP-0020: ErgoPay](eip20.md): An interaction protocol between wallet application and dApp for creating, signing and sending Ergo transactions.
- [x] [EIP-0037: Tweaking Difficulty Adjustment Algorithm](eip37.md): This EIP proposes changes to make the current difficulty readjustment more reactive and smoother.
- [x] [EIP-0027: Emission Retargeting Soft-Fork](eip27.md): This EIP proposes an amendment to the emission schedule to ensure the long-term sustainability of the mining protocol.

To gain a better understanding of the structure and formatting of EIPs, review the existing EIPs in the **[EIP Repository on GitHub](https://github.com/ergoplatform/eips)**. The [Standards & Specs](../../nav/reference/standards-and-specs/index.md) reference groups the token, wallet, and payment standards documented on this site.

#### Open EIPs

The [upstream pull request list](https://github.com/ergoplatform/eips/pulls) tracks proposals under review. A proposal number alone does not establish network activation or wallet support.

- [ ] [EIP-0042: Multi-Signature Wallet](https://github.com/ergoplatform/eips/pull/88)
- [ ] [EIP-0045, Native STARK Proof Verification Opcode](https://github.com/ergoplatform/eips/pull/103) proposes a new opcode.
- [ ] [EIP-0046](https://github.com/ergoplatform/eips/pull/101) covers atomic transaction chains and [EIP-0047](https://github.com/ergoplatform/eips/pull/102) covers pooled transaction inputs.
- [ ] [EIP-0048](https://github.com/ergoplatform/eips/pull/105) proposes storage-rent repairs gated by block version 5. [EIP-0049](https://github.com/ergoplatform/eips/pull/107) explores prepaid rent, archival and revival.
- [ ] [EIP-0050](https://github.com/ergoplatform/eips/pull/100) is the working draft for the 6.0 soft fork.
- [ ] [EIP-0053](https://github.com/ergoplatform/eips/pull/110) proposes a storage-rent grace period. [EIP-0051](https://github.com/ergoplatform/eips/pull/108) covers refresh during that period and [EIP-0052](https://github.com/ergoplatform/eips/pull/109) covers miner-attested claims. See [storage rent](rent-spending.md) for the current rules.
- [ ] [EIP-0054](https://github.com/ergoplatform/eips/pull/111) proposes optional, read-only transport for precomputed [NiPoPoW V2](nipopows.md) certificates.
- [ ] [EIP-0055](https://github.com/ergoplatform/eips/pull/112) proposes an application-level wallet key derivation and descriptor backup format. It does not change node consensus or establish support in existing wallets.

## Hardfork Wishlist

- [Why does the limitation of 1 new token per transaction exist?](https://github.com/ergoplatform/ergo/issues/2013)
