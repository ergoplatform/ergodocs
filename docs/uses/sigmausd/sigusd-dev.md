---
owner: docs
last_reviewed: 2026-05-27
source_repos:
  - repo: MrStahlfelge/mosaik-ageusddemo
    branch: master
    paths:
      - src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdController.kt
      - src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdService.kt
  - repo: mgpai22/sigusd-ballot
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/MrStahlfelge/mosaik-ageusddemo/tree/master/src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdController.kt
  - https://github.com/MrStahlfelge/mosaik-ageusddemo/tree/master/src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdService.kt
  - https://github.com/mgpai22/sigusd-ballot
ia_status: directory
---

### Accessing SigmaUSD as a Developer

The examples below illustrate how a Mosaik interface reads bank state, how an AppKit client builds a transaction and how ErgoMixer handles a mint request. The snippets are sketches and omit application-specific setup, contract parameters and wallet integration.

---

### 1. **Accessing SigmaUSD through Mosaik**

Mosaik is a lightweight framework designed for building decentralized applications on Ergo. It provides an intuitive way to access and interact with SigmaUSD.

#### **Setup**

1. **Mosaik Integration**:
   - Mosaik uses the `AgeUsdService.kt` to interact with SigmaUSD. This service manages key operations such as fetching the current state of the AgeUSD bank and calculating exchange rates for SigmaUSD and SigmaRSV.

   ```kotlin
   // Fetching current bank details
   fun getAgeUsdBank(): AgeUsdBank {
       Thread.sleep(1000)
       return AgeUsdBank(340, 4184100, 623497)
   }

   // Calculating SigmaUSD exchange
   fun calcSigmaUsdExchange(sigmaUsdAmount: Long): AgeUsdExchangeInfo {
       val ageUsdBank = getAgeUsdBank()
       val ergAmount = ageUsdBank.sigUsdPrice * sigmaUsdAmount
       val feeAmount = kotlin.math.abs((ergAmount * 2) / 100)
       return AgeUsdExchangeInfo(
           ageUsdBank.sigUsdPrice,
           ergAmount,
           "${formatSigmaUsdAmount(sigmaUsdAmount)} x ${formatErgAmount(ageUsdBank.sigUsdPrice)} ERG",
           feeAmount,
           "2% AgeUSD bank fee",
           ergAmount + feeAmount
       )
   }
   ```

   - **Source Files**:
     - [AgeUsdService.kt](https://github.com/MrStahlfelge/mosaik-ageusddemo/blob/master/src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdService.kt)
     - [AgeUsdController.kt](https://github.com/MrStahlfelge/mosaik-ageusddemo/blob/master/src/main/kotlin/org/ergoplatform/mosaik/example/ageusd/AgeUsdController.kt)

2. **User Interface**:
   - The Mosaik DSL is used to create user interfaces that interact with SigmaUSD. The example UI from the Mosaik demo application demonstrates how users can interact with the protocol.

   ```kotlin
   column(Padding.DEFAULT) {
       layout(HAlignment.JUSTIFY) {
           card(Padding.HALF_DEFAULT) {
               layout(HAlignment.JUSTIFY, VAlignment.CENTER) {
                   column(Padding.HALF_DEFAULT) {
                       label("Reserve ratio", LabelStyle.HEADLINE2)
                       label("${ageUsdBank.reserveRatio}%", LabelStyle.HEADLINE1)
                   }
               }
           }
       }
   }
   ```

---

### 2. **Accessing SigmaUSD through AppKit**

AppKit is a comprehensive framework for interacting with Ergo smart contracts and UTXO management, making it ideal for integrating SigmaUSD into your dApp.

#### **Setup**

1. **Setting Up Ergo Node**:
   - Set up an Ergo node and install the necessary dependencies. AppKit integrates seamlessly with Java or Kotlin-based projects, providing a powerful API to interact with the Ergo blockchain.

2. **Creating Transactions**:
   - Use AppKit to interact with the SigmaUSD contract. This involves creating transactions, managing UTXOs, and signing transactions before submitting them to the Ergo network.

   ```java
   ErgoClient client = RestApiErgoClient.create("http://node:9053/", NetworkType.MAINNET, "", "");
   UnsignedTransactionBuilder txB = client.getUnsignedTransactionBuilder();

   OutBoxBuilder outBoxB = txB.outBoxBuilder()
       .value(1000000L)  // set value in nanoErgs
       .contract(SigmaUSDContract);

   List<InputBox> inputs = txB.boxesToSpend(inputsList).build();
   UnsignedTransaction tx = txB.build();

   // Signing the transaction
   SignedTransaction signedTx = client.getWallet().sign(tx);

   // Sending the transaction
   String txId = client.getNode().sendTransaction(signedTx);
   ```

   - **Source Files**:
     - [AppKit Examples and Documentation](https://github.com/ergoplatform/ergo-appkit)

---

### 3. Minting through ErgoMixer

ErgoMixer's [AgeUSDController](https://github.com/ergoMixer/ergoMixBack/blob/master/mixer/app/controllers/AgeUSDController.scala) separates state queries from minting. Its `oracleBox` and `bankBox` actions look up boxes by token ID.

The `mint` action expects a `reducedTransaction` and a `mixId`. It looks up the full mix box and the participant's role, then calls `aliceOrBob.mint` with `sendTx = true`. It records the transaction as an AgeUSD withdrawal and returns the transaction JSON. This handler submits a transaction, so use the read actions for a quote or a preview.

### Other examples

Community examples also include [sigusd-ballot](https://github.com/mgpai22/sigusd-ballot), a small TypeScript/Bun tool for signing and submitting SigmaUSD-related transactions with Fleet-style tooling. Its README notes that an indexed node is required, so use it as a reference for indexed-node-backed workflows rather than a general wallet flow.
