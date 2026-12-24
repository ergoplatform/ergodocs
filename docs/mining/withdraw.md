---
tags:
  - Withdraw
  - Mining Rewards
  - Wallet
  - Node API
  - Transactions
  - P2PK
  - Seed Phrase
---

# Spending Mining Rewards

This guide covers solo mining with the reference node. Pool payouts follow the pool's own rules. For the current reward schedule, see [EIP-27](eip27.md).

### Keys Overview

Miners may encounter various keys in different formats. Here are the key formats commonly encountered:

1. **Base16-encoded raw public key**: Mining software and mining support in the node use this format, represented as a serialized point on an elliptic curve. Miners can use this key without the need for Base58 encoding or address formation.

2. **Pay-To-Public-Key (P2PK) addresses**: Mainnet P2PK addresses start with `9`. In addition to the elliptic curve point, P2PK addresses also include the network prefix and a checksum, similar to Bitcoin's P2PK and P2PKH addresses.

3. **`GET /mining/rewardAddress`**: This method is intended for external tools that generate block candidates. It displays a special encoded script, such as `88dhgzEuTXaSfKEbxfa6vghvEGdBH39sn9h7As2Y2Z6SGd8bKXCXmRLY5JtU4g4RYBP4WcZWb3JwjXDK`, used to pay a miner.

Check `GET /mining/rewardPublicKey` and `GET /mining/rewardAddress` on the node that built the block candidate. A public key lets the miner direct rewards to the corresponding script. Spending a matured reward requires the matching private key.

### Viewing Your Balance and Withdrawing Funds

The [reward script](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/interpreter/shared/src/main/scala/org/ergoplatform/settings/MonetarySettings.scala) locks a mainnet reward for 720 blocks. The reward address can differ from your ordinary wallet address. See the [Solo Mining FAQ](solo-faq.md).

<a id="step-1-clear-node-state-if-stopping-the-node"></a>

### Step 1: Protect the existing wallet

Stopping or restarting a node requires **no deletion**. The [default configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) stores the wallet keystore in `.ergo/wallet/keystore` under the node's working directory. Check `ergo.directory` and `ergo.wallet.secretStorage.secretDir` for overrides. Preserve the keystore, configuration and offline recovery backup before changing any node data.

If the node wallet already controls the mining key, skip restoration and check the wallet's scan height in step 3.

<a id="step-2-restoring-a-local-wallet-from-the-autolykos-miners-seed-phrase"></a>

### Step 2: Restore only if needed

Use the [wallet restoration guide](wallet.md) on a trusted local node with an uninitialized wallet. To keep a different wallet intact, use a separate data directory and keystore. Enter the original mnemonic and any original mnemonic passphrase only in the local wallet interface. Never submit them to a public node or explorer.

For direct API integrations, [`POST /wallet/restore`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) requires `pass`, `mnemonic` and a Boolean `usePre1627KeyDerivation`. Match the original wallet's derivation mode. The new encryption password (`pass`) and optional original mnemonic passphrase (`mnemonicPass`) serve different purposes. Verify the recovered address against your records before using the wallet.

### Step 3: Checking Your Balance

Use [authenticated local requests](swagger.md#accessing-the-api). Compare `walletHeight` from `GET /wallet/status` with `fullHeight` from `GET /info`. Check the confirmed `balance` in nanoERGs from `GET /wallet/balances`.

If the wallet missed historical rewards, verify that the node retains the full blocks from before the first relevant payment. Use `POST /wallet/rescan` with a JSON body such as `{"fromHeight": 0}` to scan from genesis on a node with that history. A pruned node cannot rescan discarded blocks. Wait for the wallet to catch up before checking the balance again.

### Step 4: Making a Transaction to Spend Your Reward

Unlock the wallet locally. Verify the destination, amount and fee before proceeding. [`POST /wallet/payment/send`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) signs and broadcasts immediately. It takes a JSON **array** even for a single payment. Replace the placeholder with your verified address. This example sends 0.01 ERG plus a separate transaction fee.

```json
[
  {
    "address": "<your verified recipient address>",
    "value": 10000000
  }
]
```

Record the returned transaction ID, lock the wallet when finished and [check confirmation](transaction-lifecycle.md#42-monitor). A transaction ID alone does not establish that a block included the payment.
