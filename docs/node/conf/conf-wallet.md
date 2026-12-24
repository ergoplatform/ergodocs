# Wallet Configuration

Use these settings under `ergo.wallet` in `ergo.conf`. The secret directory belongs under `ergo.wallet.secretStorage` and encryption parameters under `ergo.wallet.secretStorage.encryption`. See the [v6.0.8 defaults](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf).

## Secret Storage

### Secret Directory

```conf
secretDir = ${ergo.directory}"/wallet/keystore"
```

This configures the directory where the wallet's secret information, such as private keys, will be stored. The directory is set to a "keystore" folder inside the "wallet" folder at the location specified by `${ergo.directory}`.

### Encryption

The encryption section contains configurations related to how the wallet's secret information is encrypted.

#### Pseudo-random function

```conf
prf = "HmacSHA256"
```

The `prf` configures the pseudo-random function used in the encryption. In this case, it is set to "HmacSHA256".

#### Number of PBKDF2 Iterations

```conf
c = 128000
```

The `c` configures the number of iterations used in the PBKDF2 (Password-Based Key Derivation Function 2) encryption algorithm.

#### Desired Bit-length of the Derived Key

```conf
dkLen = 256
```

The `dkLen` sets the desired length of the derived encryption key, in bits.

## Seed Strength Bits

```conf
seedStrengthBits = 160
```

This configures the length of the seed used in generating the wallet's private keys, in bits. Options include 128, 160, 192, 224, and 256.

## Mnemonic Phrase Language

```conf
mnemonicPhraseLanguage = "english"
```

This sets the language to be used for the wallet's mnemonic seed phrase. Options include "chinese_simplified", "chinese_traditional", "english", "french", "italian", "japanese", "korean", and "spanish".

## Keep Spent Boxes

```conf
keepSpentBoxes = false
```

This option determines whether to keep spent transaction outputs or to delete them immediately.

## Default Transaction Fee

```conf
defaultTransactionFee = 1000000
```

The [payment route](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/http/api/WalletApiRoute.scala) adds this fee in nanoERG for `POST /wallet/payment/send`. For `/wallet/transaction/generate`, `/wallet/transaction/generateUnsigned` and `/wallet/transaction/send`, include the `fee` field explicitly. The [request builder](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/requests/RequestsHolder.scala) adds no fee output when that field is omitted.

## Use Pre-EIP3 Derivation

```conf
usePreEip3Derivation = false
```

This setting determines whether to use the pre-EIP3 key derivation scheme or not.

## Dust Limit

```conf
dustLimit = null
```

The [wallet scan](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/WalletScanLogic.scala) compares each box's value in nanoERGs with this optional threshold. With `dustLimit = 1000000`, it ignores boxes worth **0.001 ERG or less**, even if they carry valuable tokens. Leave it at `null` to disable this filter. The setting has no effect on the minimum value required to create an output.

## Maximum and Optimal Inputs

```conf
maxInputs = 100
optimalInputs = 3
```

### Configuration Parameters Explained

`maxInputs` caps the wallet's automatic input selection. `optimalInputs` is a target for consolidating small boxes when building a transaction. Neither overrides network validation limits.

### How Optimal Inputs Works

With `optimalInputs = 3`, a payment needing one input can include up to two additional small inputs if suitable boxes are available. The [selector](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/ReplaceCompactCollectBoxSelector.scala) recalculates change after adding inputs. It does not send background transactions.

### Benefits of This Approach

Consolidating eligible boxes during ordinary payments can reduce the number of inputs needed later. For high-volume wallets, see [Dust Collection](dust-collection.md).

## Test Mnemonic and Keys Quantity

`testMnemonic` and `testKeysQty` are for isolated tests only. Never put a real wallet mnemonic in a configuration file or use a test wallet to receive funds.

## Tokens Whitelist

```conf
tokensWhitelist = null
```

**An empty list (`[]`) targets all input tokens for burning.** With a nonempty list the wallet targets every unlisted input token. If it's null, no tokens will be automatically burnt.

## Check EIP27

```conf
checkEIP27 = false
```

This setting determines whether to handle re-emission tokens in the wallet correctly. For example, it affects how transfers are done in the presence of re-emission tokens.

## Profile

```conf
profile = "user"
```

The wallet profile helps the wallet understand the expected load and allocate memory for caches and Bloom filters accordingly. Options are: "user" (for ordinary usage), "exchange" (for high load situations, consuming ~20MB of RAM for Bloom filters), and "appServer" (in between).
