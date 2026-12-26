---
owner: docs
last_reviewed: 2026-12-26
source_of_truth:
  - https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/README.md
  - https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/SendCmd.scala
  - https://github.com/bitcoin/bips/tree/master/bip-0032.mediawiki
---

# ErgoTool

## Introduction

[ErgoTool](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/ErgoTool.scala) is a Scala command-line client built with [Ergo AppKit](appkit.md). This walkthrough covers the [historical implementation](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/build.sbt) and its command syntax. Compatibility with current node releases has not been established.

!!! warning "Use disposable test data"
    Earlier versions of this tutorial printed a mnemonic and a private key and included a transfer to a fixed recipient. Treat those examples as public. Never fund a wallet created from published secrets or copy a payment destination from a tutorial.

## Getting Started

Review the [build instructions](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/README.md#installation) and [launcher](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/ergo-tool.sh) for the version you use. The commands below run from the project root. The launcher expects `target/graalvm-native-image/ergo-tool` from `sbt graalvm-native-image:packageBin`. The JAR produced by `sbt assembly` needs a different invocation.

The [example configuration](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/ergo_tool_config.json) selects mainnet and a remote node over HTTP. [AppKit loads the configuration](https://github.com/ergoplatform/ergo-appkit/blob/2df2591afbdb3706042b282e06f4c50732677621/appkit/src/main/scala/org/ergoplatform/appkit/cli/CliApplication.scala#L28-L60) even for help. Make a private copy outside the checkout in a trusted parent directory. Stop if the directory already exists.

```bash
mkdir -m 700 ../ergotool-demo && cp ergo_tool_config.json ../ergotool-demo/testnet.json
```

Edit `../ergotool-demo/testnet.json` before continuing. Set `node.networkType` to `TESTNET` and `node.nodeApi.apiUrl` to a testnet node you control. Do not send credentials to the sample endpoint. Keep these relative paths free of spaces and shell wildcards because the launcher forwards arguments using unquoted `$*`.

!!! warning "Public explorer queries"
    Even with a private node, AppKit 3.2.1 [selects a public explorer by network](https://github.com/ergoplatform/ergo-appkit/blob/2df2591afbdb3706042b282e06f4c50732677621/appkit/src/main/java/org/ergoplatform/appkit/RestApiErgoClient.java#L26-L37). Both `listAddressBoxes` and `send` use the [unspent-box lookup](https://github.com/ergoplatform/ergo-appkit/blob/2df2591afbdb3706042b282e06f4c50732677621/lib-impl/src/main/java/org/ergoplatform/appkit/impl/BlockchainContextImpl.java#L162-L166), which sends the queried address to that explorer. For `send` this is the sender’s address, even with `--dry-run`. These historical endpoints may no longer work.

Inspect the command help:

```bash
./ergo-tool.sh --conf ../ergotool-demo/testnet.json help createStorage
./ergo-tool.sh --conf ../ergotool-demo/testnet.json help extractStorage
./ergo-tool.sh --conf ../ergotool-demo/testnet.json help listAddressBoxes
./ergo-tool.sh --conf ../ergotool-demo/testnet.json help send
```

## Create a New Mnemonic Phrase

The [`mnemonic` command](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/MnemonicCmd.scala#L9-L20) prints a newly generated phrase to the terminal. Use a private, unrecorded session. Never paste a seed into command arguments, a shared terminal or a support message.

If you use a mnemonic passphrase, you need the **same phrase and passphrase** to derive the same wallet. Keep an offline backup of each. The storage password below is separate.

## Create a New Encrypted Storage

[`createStorage`](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/CreateStorageCmd.scala#L40-L68) accepts an [existing directory](https://github.com/ergoplatform/ergo-appkit/blob/2df2591afbdb3706042b282e06f4c50732677621/appkit/src/main/scala/org/ergoplatform/appkit/commands/Commands.scala#L249-L255) and a file name. It asks for the mnemonic, mnemonic password and storage password. Use only a disposable test mnemonic for this walkthrough.

```bash
./ergo-tool.sh --conf ../ergotool-demo/testnet.json createStorage ../ergotool-demo demo.json
```

The command writes an encrypted secret to `../ergotool-demo/demo.json` and refuses an existing destination. The storage password unlocks this file. It cannot replace a missing mnemonic passphrase during recovery.

## Extracting Data From Storage

Use the `address` property to display a public receiving address. [The upstream test](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/test/scala/org/ergoplatform/appkit/ergotool/ErgoToolSpec.scala#L116-L150) uses this argument order.

```bash
./ergo-tool.sh --conf ../ergotool-demo/testnet.json extractStorage ../ergotool-demo/demo.json address testnet
```

`testnet` selects the network for the address. It does not change the configured node. The [`masterKey` and `secretKey` properties](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/ExtractStorageCmd.scala#L38-L59) print sensitive key material. Neither is needed to receive a payment.

## Listing Unspent Boxes

[`listAddressBoxes`](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/ListAddressBoxesCmd.scala) takes a public address. Replace the placeholder with the testnet address you just checked.

```console
./ergo-tool.sh --conf ../ergotool-demo/testnet.json listAddressBoxes YOUR_TESTNET_ADDRESS
```

This implementation displays at most ten boxes by default. The `--limit-list` option changes the limit. The table lists box IDs and nanoERG values. Use `--print-json` to inspect the returned boxes. A limited list may omit part of the balance.

## Transfer Coins

The [`send` command](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/src/main/scala/org/ergoplatform/appkit/ergotool/SendCmd.scala#L31-L90) accepts the storage file, a P2PK recipient address and an amount in nanoERG. For example, 5,000,000 nanoERG equals 0.005 ERG. The inputs must also cover the fee. The builder directs change to the sender.

!!! warning "A dry run signs the transaction"
    This version signs **before** checking `--dry-run`. With the option it prints the signed transaction as JSON. Anyone with a valid signed transaction may be able to submit it. Without the option, ErgoTool sends it to the configured node. A returned transaction ID does not establish confirmation.

Verify the recipient, amount, fee and change independently. For workflows that require review before signing, build an [unsigned transaction](transaction-lifecycle.md) first.

## Security Notes

- Use an isolated test wallet. Keep actual recovery material and encrypted storage outside the project.
- Treat terminal recordings and log files containing secrets or signed transactions as sensitive.
- Verify network selection separately for the node and the address. Check confirmation using a trusted node.

## Conclusion

The key distinctions are between a mnemonic passphrase and a storage password, and between an unsigned draft and the signed output of `--dry-run`.

## References

- [ErgoTool commands](https://github.com/ergoplatform/ergo-tool/blob/3c77c34d8a4000c23bf61223e0cd615516c766c4/README.md#commands)
- [ErgoTool source and tests](https://github.com/ergoplatform/ergo-tool/tree/3c77c34d8a4000c23bf61223e0cd615516c766c4/src)
- [AppKit](appkit.md)
- [Wallet access and recovery](access-issues.md)
