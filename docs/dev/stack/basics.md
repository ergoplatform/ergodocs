---
tags:
  - Java
  - Scala
  - Kotlin
  - JavaScript
  - Python
  - Tutorial
---

# Ergo Platform Basic Starter Tutorial

These examples derive a receiving address and prepare a payment. They use mainnet address formats. Use a disposable wallet for development and keep funds off it until you have verified the network, key derivation and transaction outputs. Never hard-code a real mnemonic, put one in browser code or send one to a node.

## Import the SDK

Choose one installation method. The JVM examples use [Appkit 6.0.0](https://github.com/ergoplatform/ergo-appkit/tree/v6.0.0) for Scala 2.12. Fleet and Ergpy are separate libraries.

=== "Gradle"

    ```kotlin
    implementation("org.ergoplatform:ergo-appkit_2.12:6.0.0")
    ```

=== "Maven"

    ```xml
    <dependency>
      <groupId>org.ergoplatform</groupId>
      <artifactId>ergo-appkit_2.12</artifactId>
      <version>6.0.0</version>
    </dependency>
    ```

=== "SBT"

    ```scala
    libraryDependencies += "org.ergoplatform" % "ergo-appkit_2.12" % "6.0.0"
    ```

=== "npm"

    ```bash
    npm install @fleet-sdk/core
    ```

=== "yarn"

    ```bash
    yarn add @fleet-sdk/core
    ```

=== "pip"

    ```bash
    python -m pip install ergpy
    ```

## Create keys and an address

A mnemonic and its optional passphrase let the wallet derive a family of key pairs. Share the receiving address. Keep the mnemonic, passphrase and private keys secret.

The [Appkit examples](https://github.com/ergoplatform/ergo-appkit/blob/v6.0.0/common/src/main/java/org/ergoplatform/appkit/Address.java) use `org.ergoplatform.appkit` classes and `org.ergoplatform.sdk.SecretString`. They assume a securely supplied `mnemonic` string, an empty mnemonic passphrase and current derivation rules. Index `0` selects the first [EIP-3](eip3.md) address. For recovery, use the original passphrase and derivation mode. [Legacy derivation](https://github.com/ergoplatform/ergo/issues/1627) can produce different addresses for some mnemonics. Check the receiving address against your records before using it.

=== "Java"

    ```java
    String ergoAddress = Address.createEip3Address(
        0, NetworkType.MAINNET, SecretString.create(mnemonic),
        SecretString.empty(), false
    ).toString();
    ```

=== "Kotlin"

    ```kotlin
    val ergoAddress = Address.createEip3Address(
        0, NetworkType.MAINNET, SecretString.create(mnemonic),
        SecretString.empty(), false
    ).toString()
    ```

=== "Scala"

    ```scala
    val ergoAddress = Address.createEip3Address(
      0, NetworkType.MAINNET, SecretString.create(mnemonic),
      SecretString.empty(), false
    ).toString
    ```

=== "JavaScript"

    With an authorized [wallet connector](eip-standards.md), ask the wallet for an address it controls. Here `ergo` is the connected wallet context. Run this in an async function or module.

    ```javascript
    const ergoAddress = await ergo.get_change_address();
    ```

=== "Python"

    Supply your local node URL as `node_url`. Keep the resulting `ergo` instance for the payment example.

    ```python
    from ergpy import appkit, helper_functions

    ergo = appkit.ErgoAppKit(node_url=node_url)
    ergo_address = helper_functions.get_wallet_address(
        ergo=ergo, amount=1, wallet_mnemonic=mnemonic
    )[0]
    ```

## Sending payments

To send 1 ERG, select unspent boxes that cover the payment and transaction fee. Return any remaining ERG and tokens to a wallet you control. Check the destination address, amounts, change and fee before signing. These snippets illustrate different stages and stop before broadcast.

=== "Java"

    Supply `nodeUrl` and `recipientAddress`. [`createForEip3Prover`](https://github.com/ergoplatform/ergo-appkit/blob/v6.0.0/lib-api/src/main/java/org/ergoplatform/appkit/BoxOperations.java) selects boxes for the EIP-3 addresses derived by the prover. This example prepares an unsigned transaction for review.

    ```java
    ErgoClient client = RestApiErgoClient.create(
        nodeUrl, NetworkType.MAINNET, "",
        RestApiErgoClient.getDefaultExplorerUrl(NetworkType.MAINNET)
    );
    Address recipient = Address.create(recipientAddress);
    UnsignedTransaction unsignedTx = client.execute(ctx -> {
        ErgoProver prover = ctx.newProverBuilder()
            .withMnemonic(SecretString.create(mnemonic), SecretString.empty(), false)
            .withEip3Secret(0)
            .build();

        return BoxOperations.createForEip3Prover(prover, ctx)
            .withAmountToSpend(1_000_000_000L)
            .withInputBoxesLoader(new ExplorerAndPoolUnspentBoxesLoader())
            .putToContractTxUnsigned(recipient.toErgoContract());
    });
    ```

=== "JavaScript"

    Give [Fleet](fleet.md) the current `creationHeight`, full unspent `inputs` from the wallet, a verified `recipientAddress` and your `ergoAddress` for change. The result is unsigned.

    ```javascript
    import { TransactionBuilder, OutputBuilder } from "@fleet-sdk/core";

    const unsignedTx = new TransactionBuilder(creationHeight)
      .from(inputs)
      .to(new OutputBuilder(1_000_000_000n, recipientAddress))
      .sendChangeTo(ergoAddress)
      .payMinFee()
      .build()
      .toEIP12Object();
    ```

=== "Python"

    [Ergpy's `simple_send`](https://github.com/mgpai22/ergpy/blob/main/ergpy/helper_functions.py) takes parallel lists of amounts in **ERG** and recipient addresses. It signs the transaction. Set `return_signed=True` to return the signed transaction without submitting it. Omitting this option broadcasts the payment.

    ```python
    signed_tx = helper_functions.simple_send(
        ergo=ergo,
        amount=[1],
        receiver_addresses=[recipient],
        wallet_mnemonic=mnemonic,
        return_signed=True,
    )
    ```

Follow the [transaction lifecycle](transaction-lifecycle.md) to sign an unsigned transaction, submit the signed transaction once and verify its inclusion.

## Receiving payments

Give the payer a verified receiving address for the same network. The examples below query the [Explorer API](https://api.ergoplatform.com/api/v1/docs/) for that address's confirmed mainnet balance. The lookup discloses the address to the Explorer service. Use [your own indexed node](indexed-node.md#post-blockchainbalance) if you need to keep queries private.

=== "Java"

    With Appkit 6.0.0 and JDK 11, use the bundled [Explorer interface](https://github.com/ergoplatform/ergo-appkit/blob/v6.0.0/java-client-generated/src/main/java/org/ergoplatform/explorer/client/DefaultApi.java). The second argument leaves the optional minimum confirmation count unset.

    ```java
    import java.io.IOException;
    import org.ergoplatform.explorer.client.DefaultApi;
    import org.ergoplatform.explorer.client.ExplorerApiClient;

    class BalanceReader {
        static long confirmedNanoErgs(String ergoAddress) throws IOException {
            DefaultApi api = new ExplorerApiClient("https://api.ergoplatform.com/")
                .createService(DefaultApi.class);
            var response = api.getApiV1AddressesP1BalanceConfirmed(ergoAddress, null).execute();
            var balance = response.body();
            if (!response.isSuccessful() || balance == null || balance.getNanoErgs() == null) {
                throw new IOException("Balance lookup failed (HTTP " + response.code() + ")");
            }
            return balance.getNanoErgs();
        }
    }
    ```

=== "JavaScript"

    Run this in an async function or module. Display the raw response to preserve integer amounts that can exceed JavaScript's safe integer range.

    ```javascript
    const response = await fetch(
      `https://api.ergoplatform.com/api/v1/addresses/${ergoAddress}/balance/confirmed`
    );
    if (!response.ok) throw new Error(`Balance lookup failed (HTTP ${response.status})`);
    console.log(await response.text());
    ```

=== "Python"

    ```python
    import json
    from urllib.request import urlopen

    url = f"https://api.ergoplatform.com/api/v1/addresses/{ergo_address}/balance/confirmed"
    with urlopen(url, timeout=10) as response:
        balance = json.load(response)
    print(balance["nanoErgs"])
    ```

A balance alone cannot identify an individual payment. Match the transaction's output address, value, token IDs and amounts against the payment request. Check [confirmations](transaction-lifecycle.md#42-monitor) before crediting a deposit.
