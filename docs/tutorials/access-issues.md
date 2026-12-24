---
tags:
  - Access Issues
  - Wallet
  - Troubleshooting
  - Seed Phrase
  - Recovery
  - Guide
---

# Access Issues

Keep the original wallet installation and backups intact while you investigate. Record a public receiving address or transaction ID from your own records so you can check the result of recovery.

/// details | Your seed phrase / mnemonic
    {type: warning, open: true}
Only enter recovery words in the recovery flow of a verified [wallet](wallets-overview.md) you control. Never share them with support, paste them into an explorer or use an online seed checker. Keep hardware-wallet recovery on the device.
///

## I have my seed phrase but the wallet restored doesn't contain any ERG and is a different address

1. Check the network and compare the address with an old receiving address. If it matches, check synchronization and wallet scan progress before attempting another restore.
2. Verify the word order and spelling against your original backup. For English BIP-39 phrases, compare spellings offline with the [English word list](https://github.com/bitcoin/bips/blob/master/bip-0039/english.txt). Never type recovery words into a website or its search box. If you used a BIP-39 passphrase, you need the exact same one. The local password that unlocks the wallet file serves a different purpose.
3. Check whether the old address used another account or index. Try [deriving additional addresses](#deriving-additional-addresses) in the restored wallet.
4. Some older wallets used a [legacy derivation method](https://github.com/ergoplatform/ergo-appkit/pull/139). Check the originating wallet's compatibility instructions. The [node restore API](wallet-setup.md#initializing-the-wallet-for-the-first-time) exposes `usePre1627KeyDerivation` for this case. Verify a match to a known address before transferring funds.

## I do not have my seed phrase

- If the wallet still opens, check its local backup or recovery options before uninstalling it, clearing app data, changing device credentials or resetting the device.
- If you have an encrypted keystore and the password, preserve a copy before attempting a [restore](backups.md). A password by itself cannot reconstruct a lost keystore.
- If you can still sign but cannot recover the original backup, prepare a separately backed-up wallet. Check the new address and verify a small transfer before moving remaining assets.
- A public address, transaction ID or watch-only wallet can show balances but cannot authorize spending. Support cannot recreate missing private keys.

## Deriving Additional Addresses

[EIP-3](keys.md) uses `m/44'/429'/0'/0/0` for the first address in account 0. For the next address on that branch, change the last index to `1`.

### In the Ergo Mobile Wallet / Terminus

Open the restored wallet's address list and use its option to derive more addresses. Compare each address with your records. Menu names vary by version.

### In the Reference Client/Node

On a trusted local node, [authorize in Swagger UI](swagger.md#authorization-process-via-swagger-ui) and check `GET /wallet/addresses`. Unlock the wallet before deriving more keys. To request the first address, choose `POST /wallet/deriveKey` and submit this JSON body.

```json
{"derivationPath": "m/44'/429'/0'/0/0"}
```

Compare the returned `address` with your records. Use `GET /wallet/deriveNextKey` to derive the next available key. Lock the wallet again when finished.

## Best practices for storing your seed securely

- Write the complete phrase down offline in the original order and verify it. Avoid screenshots, email and cloud notes.
- Protect the backup from theft, fire and water. Keep any mnemonic passphrase separately and make sure it can be recovered.
- Avoid splitting words by hand. Losing one fragment could prevent recovery. If you use a wallet-supported recovery scheme, follow its backup and verification instructions.
- If the phrase has been exposed, treat the wallet as compromised. Changing its app password cannot revoke another person's copy of the keys.
