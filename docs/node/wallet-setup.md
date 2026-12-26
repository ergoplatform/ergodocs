---
tags:
  - Wallet
  - Setup
  - Security
  - Node
  - API
  - BIP32
  - BIP39
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-wallet/src/main/resources/wordlist
      - src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala
      - src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/ergo-wallet/src/main/resources/wordlist
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala
---

# Ergo Wallet Setup and Security

The Ergo node includes a built-in wallet function to securely store your private keys and sign transactions. This section provides instructions on setting up and protecting your Ergo node wallet.

Use a wallet-generated BIP-39 mnemonic. The wallet uses the mnemonic together with any mnemonic passphrase to derive a seed, then derives keys with BIP-32. Keep the recovery material offline. For the standard address path, see [EIP-3](eip3.md).

All wallet interactions with the node are performed through its REST API. Before proceeding, ensure you have [set an API key hash](conf.md#rest-api-settings) in your node's configuration file to protect sensitive API calls.

## Configuring the Wallet

Wallet-related settings are managed in the `ergo.wallet` section of the node configuration file. Key parameters include:

* `seedStrengthBits`: Specifies the bit-length (entropy) for newly generated seeds. A higher value results in a longer, more secure mnemonic phrase. Options: `128, 160, 192, 224, 256`. The [v6.0.8 default](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) is `160` (15 words).
* `secretStorage.secretDir`: Selects the encrypted keystore directory, by default `wallet/keystore` under `ergo.directory`.
* `mnemonicPhraseLanguage`: Selects the word list used when generating a mnemonic. For recovery, supply the original phrase exactly as recorded. Options: `"chinese_simplified", "chinese_traditional", "english", "french", "italian", "japanese", "korean", "spanish"`. Default is "english".

## Initializing the Wallet for the First Time

Use only the [wallet API](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) on your own trusted local node. Check `GET /wallet/status` first. If `isInitialized` is false, choose one of the following methods. The request bodies show placeholders. Omit `mnemonicPass` when no mnemonic passphrase is used.

1. **Initialize a New Wallet**: The node generates a new seed phrase for you.
   * **Endpoint**: `POST /wallet/init`
   * **Request Body**: `{"pass": "YOUR_WALLET_PASSWORD", "mnemonicPass": "OPTIONAL_PASSPHRASE"}`
   * **Action**: Creates a new wallet file encrypted with `YOUR_WALLET_PASSWORD`. The response will contain the newly generated mnemonic phrase – **save this phrase securely and offline immediately!** The `mnemonicPass` (BIP-39 passphrase) is optional and adds an extra layer of security to the seed derivation. If used, it must be provided every time the seed is restored.

2. **Restore from Existing Mnemonic**: Use a previously generated mnemonic phrase.
   * **Endpoint**: `POST /wallet/restore`
   * **Request Body**: `{"pass": "YOUR_WALLET_PASSWORD", "mnemonic": "<original mnemonic>", "usePre1627KeyDerivation": false, "mnemonicPass": "OPTIONAL_PASSPHRASE"}`
   * **Action**: Supply the original mnemonic and its exact passphrase, if any. The required `usePre1627KeyDerivation` flag must match the original wallet. The example uses the current derivation mode. Verify that the restored addresses match your records and check the wallet scan height.

## Unlocking the Wallet

Check `isUnlocked` in `GET /wallet/status`. Before signing, unlock a locked wallet with `POST /wallet/unlock` and a JSON body such as `{"pass": "<wallet encryption password>"}`. The password decrypts the local keystore. It is separate from the REST API key and mnemonic passphrase.

## Locking the Wallet

Explicitly call `GET /wallet/lock` when finished. Check `GET /wallet/status` and confirm that `isUnlocked` is `false`. Do not rely on an inactivity timeout.

## Managing Keys

The wallet implements BIP-32, enabling the creation of hierarchical deterministic wallets. During initialization, the master key is derived from the seed. To derive additional keys (and their corresponding addresses) based on specific derivation paths (e.g., following EIP-3 standard paths like `m/44'/429'/0'/0/0`), use the `POST /wallet/deriveKey` endpoint with the desired path in the request body: `{"derivationPath": "m/44'/429'/0'/0/0"}`.

Alternatively, you can derive the *next* available key in the sequence according to the wallet's internal counter using the `GET /wallet/deriveNextKey` endpoint.

Recent node versions rebuild wallet cache state during `/wallet/init` and `/wallet/restore`, so deriving additional keys after initialization or restore keeps the tracked public-key cache in sync. Wallet restore is still unavailable when pruning is enabled.

Note: All these wallet operations are performed via the Ergo node's REST API, typically accessed through the Swagger UI or programmatically.
