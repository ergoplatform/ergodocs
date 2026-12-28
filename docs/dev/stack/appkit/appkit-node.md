---
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: aslesarenko/ergo-appkit-examples
    branch: master
    paths:
      - java-examples/src/main/java/org/ergoplatform/appkit/examples/FreezeCoin.java
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/api/openapi.yaml
source_of_truth:
  - https://github.com/aslesarenko/ergo-appkit-examples/tree/master/java-examples/src/main/java/org/ergoplatform/appkit/examples/FreezeCoin.java
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
---

# Interacting with a local node

Among other things, the Appkit library allows us to communicate with Ergo nodes via the [REST API](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/api/openapi.yaml).

For dApps that read UTXO state directly from a node, recent node API versions add mempool-aware options to unspent box endpoints. The `/blockchain/box/unspent/...` routes support `includeUnconfirmed=true` to include boxes created by mempool transactions and `excludeMempoolSpent=true` to filter out boxes that are already spent by pending mempool transactions. This is useful when building transaction flows that should avoid selecting boxes likely to be invalidated before confirmation.

Nodes with `extraIndex = true` also expose indexed block lookups at `/blockchain/block/byHeaderId/{headerId}` and `/blockchain/block/byHeaderIds`. These endpoints return headers together with resolved indexed transaction bodies, which is useful for applications that need block-level history without reconstructing every transaction from lower-level routes.

Check the [schema for your node version](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/api/openapi.yaml) before generating request types. For example, the script execution context includes `costLimit`, but the node replaces it with its configured maximum transaction cost. See the [REST API guide](swagger.md) for request size limits.

For Autolykos V2, supply the nonce `n` in `PowSolutionsRequest`. When the node takes the miner key from the selected candidate, `pk`, `w` and `d` may be omitted. `WorkMessage.msg` is the Blake2b256 digest of the serialized header without its PoW solution.

Let's see how we can write ErgoTool - a simple Java console application (similar to [ergo-tool](https://github.com/ergoplatform/ergo-tool) utility) which uses Appkit library.

Use AppKit 6 and a fully synced [indexed testnet node](indexed-node.md) on this machine. The node's REST API defaults to port `9052` on testnet. Save the following configuration as `ergotool.json`.

```json
{
  "node": {
    "nodeApi": {
      "apiUrl": "http://127.0.0.1:9052/",
      "apiKey": ""
    },
    "networkType": "TESTNET"
  },
  "parameters": {
    "newBoxSpendingDelay": "30"
  }
}
```

The example uses public node endpoints and signs locally. Leave `apiKey` empty. Use a disposable testnet wallet created with standard derivation and no mnemonic passphrase. Its first EIP-3 address must have enough test ERG to cover the amount and fee. Never use a mainnet recovery phrase here.

The Java fragments below use `org.ergoplatform.appkit.*`, `org.ergoplatform.appkit.config.*`, `org.ergoplatform.sdk.SecretString` and `java.util.List`. Pass a positive amount in nanoERG as the first argument. Insert the remaining fragments in `main` and the `execute` callback as indicated.

```java
public static void main(String[] args) throws java.io.FileNotFoundException {
    long amountToPay = Long.parseLong(args[0]);
    if (amountToPay <= 0) throw new IllegalArgumentException("Expected positive nanoERG");
    ErgoToolConfig conf = ErgoToolConfig.load("ergotool.json");
    // Insert the client setup and execute call here.
}
```

Next, we connect to the running testnet node from our Java application by creating a `ErgoClient` instance.

```java
int newBoxSpendingDelay = Integer.parseInt(conf.getParameters().get("newBoxSpendingDelay"));
ErgoNodeConfig nodeConf = conf.getNode();
if (nodeConf.getNetworkType() != NetworkType.TESTNET || newBoxSpendingDelay <= 0) {
    throw new IllegalArgumentException("Expected testnet and a positive delay");
}
ErgoClient ergoClient = RestApiErgoClient.create(nodeConf, null);
```

The client supplies a `BlockchainContext` to the callback.

```java
String txJson = ergoClient.execute((BlockchainContext ctx) -> {
    // Insert the following steps here, ending with the return statement.
});
```

Inside the callback, prompt for the test wallet phrase in a terminal. `false` selects standard derivation. `withEip3Secret(0)` adds the first EIP-3 key. Use its address for both box selection and change.

```java
if (System.console() == null) throw new IllegalStateException("Run in a terminal");
SecretString phrase = SecretString.create(System.console().readPassword("Testnet phrase: "));
ErgoProver prover;
try {
    prover = ctx.newProverBuilder()
        .withMnemonic(phrase, SecretString.empty(), false)
        .withEip3Secret(0)
        .build();
} finally {
    phrase.erase();
}

Address sender = prover.getEip3Addresses().get(0);
List<InputBox> boxes = BoxOperations.createForSender(sender, ctx)
    .withAmountToSpend(amountToPay)
    .withFeeAmount(Parameters.MinFee)
    .loadTop();
```

Now that we have the input boxes to spend in the transaction, we need to create an output box with the requested `amountToPay` and the specific contract protecting that box.

```java
// the only way to create transaction is using builder obtained from the context
// the builder keeps relationship with the context to access necessary blockchain data.
UnsignedTransactionBuilder txB = ctx.newTxBuilder();

// create new box using new builder obtained from the transaction builder
// in this case we compile new ErgoContract from source ErgoScript code
OutBox newBox = txB.outBoxBuilder()
        .value(amountToPay)
        .contract(ctx.compileContract(
                ConstantsBuilder.create()
                        .item("freezeDeadline", Math.addExact(ctx.getHeight(), newBoxSpendingDelay))
                        .item("pkOwner", sender.getPublicKey())
                        .build(),
                "{ sigmaProp(HEIGHT > freezeDeadline) && pkOwner }"))
        .build();
```

Note, in order to compile `ErgoContract` from source, the `compileContract` method requires us to provide values for named constants which are used in the script.

If no such constants are used, then `ConstantsBuilder.empty()` can be passed.

The `pkOwner` constant is the public key of the sender’s first EIP-3 address. Spending the new box requires its signature and a block height strictly greater than `freezeDeadline`.

Next, we create an unsigned transaction using all the data collected so far.

```java
// tell transaction builder which boxes we are going to spend, which outputs
// to create, amount of transaction fees and address for change coins.
UnsignedTransaction tx = txB.addInputs(boxes.toArray(new InputBox[0]))
        .addOutputs(newBox)
        .fee(Parameters.MinFee)
        .sendChangeTo(sender)
        .build();
```

And finally, we use `prover` to sign the transaction, obtain a new `SignedTransaction` instance and use context to send it to the Ergo node.

**The next step broadcasts a testnet transaction.** Verify the amount, address, fee and deadline before sending. Save the returned `txId` to track it.

```java
SignedTransaction signed = prover.sign(tx);
String txId = ctx.sendTransaction(signed);
System.out.println(txId);
return signed.toJson(/*prettyPrint=*/true, /*formatJson=*/true);
```

As the last step, we serialize signed transactions into Json with pretty printing turned-on.

For the earlier implementation, see the [original source code](https://github.com/aslesarenko/ergo-appkit-examples/blob/master/java-examples/src/main/java/org/ergoplatform/appkit/examples/FreezeCoin.java) of the example.
