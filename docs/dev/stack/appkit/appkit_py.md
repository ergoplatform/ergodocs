# Using AppKit from Python

To use Appkit from Python, you need to bridge to a JVM instance running the Appkit code. To do so, we use [JPype](https://github.com/jpype-project/jpype) for this guide. It is presumed that you've already set up a proper Python environment.

### General setup

The examples use Python 3.12, JPype1 1.8.1 and the [AppKit 6.0.0 release JAR](https://github.com/ergoplatform/ergo-appkit/releases/tag/v6.0.0) with bundled dependencies. Install a compatible JDK for your Python architecture and put `ergo-appkit-6.0.0.jar` in the working directory.

    python -m pip install JPype1==1.8.1

Start the JVM once per process. Run this setup check as a separate script. JPype [cannot restart the JVM](https://jpype.readthedocs.io/en/latest/userguide.html) in the same process after shutdown.

```python
import jpype
import jpype.imports

jpype.startJVM(classpath=["ergo-appkit-6.0.0.jar"])
try:
    from org.ergoplatform.appkit import NetworkType
    print(NetworkType.TESTNET)
finally:
    jpype.shutdownJVM()
```

You have two options to implement your ergo related code: You can do everything in your Python code
and call all necessary Appkit methods from Python, or you create an own Java/Kotlin/Scala project and
implement your necessary logic in these languages providing some methods for simpler use from Python.

A general recommendation which approach is more useful can't be given - while Appkit is a bit more easier
to use from JVM, you most likely are more comfortable coding Python if you read this guide, so you might
prefer using Python.

A downside is that code completion is not working for Appkit methods within Python (or at least there was
no way found so far). The good news is that most things work pretty straightforward so code completion is
not a must have.

### Construct an Ergo transaction

The examples use a synced testnet node on the same machine (`http://127.0.0.1:9052/`). Set `ERGO_TESTNET_ADDRESS` to a testnet address you control with enough unspent ERG for the output and fee. Use an indexed node or a reachable testnet Explorer for box selection. The code reduces an unsigned transaction for a wallet to review and sign.

Let's take a look on how to construct an ergo transaction in Appkit. In Java this is done the following way:

        // file header
        import org.ergoplatform.appkit.Address;
        import org.ergoplatform.appkit.ErgoContract;
        import org.ergoplatform.appkit.UnsignedTransaction;
        import org.ergoplatform.appkit.BoxOperations;
        import org.ergoplatform.appkit.NetworkType;
        import org.ergoplatform.appkit.RestApiErgoClient;

        // within a method taking Address sender, Address recipient and long amountToSend
        NetworkType networkType = NetworkType.TESTNET;
        RestApiErgoClient.create(
                "http://127.0.0.1:9052/",
                networkType,
                "",
                RestApiErgoClient.getDefaultExplorerUrl(networkType)
        ).execute(ctx -> {
            ErgoContract contract = recipient.toErgoContract();
            UnsignedTransaction unsignedTransaction = BoxOperations.createForSender(sender, ctx)
                    .withAmountToSpend(amountToSend)
                    .putToContractTxUnsigned(contract);

            // reduce the transaction for use with ErgoPay
            return ctx.newProverBuilder().build().reduce(unsignedTransaction, 0);
        });

How to translate this to Python?

At first we need to declare all used imports. These can be done straightforward by looking at the Java imports:

    from org.ergoplatform.appkit import RestApiErgoClient, NetworkType, BoxOperations, Address

Constructing the `ErgoClient` is also a straightforward copy from the Java code:

    network_type = NetworkType.TESTNET
    node_client = RestApiErgoClient.create("http://127.0.0.1:9052/", network_type, "",
                                           RestApiErgoClient.getDefaultExplorerUrl(network_type))

To execute code within a `BlockchainContext`, a lambda function is used within Java:

    ergoClient.execute(ctx -> {
        // ....
        });

Internally, lambda functions in Java are nothing more than an anonymous class implementing a special interface.
So to adapt this construct into Python, we need to define such a class implementing this interface. JPype provides
special annotations for this:

    @JImplements(java.util.function.Function)
    class BlockchainContextExecutor(object):

        @JOverride
        def apply(self, blockchain_context):
            # use blockchain_context here
            return something

Putting this all together, we can use the following code to construct and a 1 ERG roundtrip transaction, convert it
into a `ReducedTransaction` and use Python features for Base64 encoding. This way, we've built the juicy part of an
ErgoPay Request in Python.

```python
import base64
import os
from jpype import JImplements, JOverride

# Enable Java imports
import jpype.imports

# Launch the JVM
jpype.startJVM(classpath=["ergo-appkit-6.0.0.jar"])

import java.lang

from org.ergoplatform.appkit import RestApiErgoClient, NetworkType, BoxOperations, Address


# Prepare a 1 ERG round trip without signing or broadcasting
@JImplements(java.util.function.Function)
class ReducedRoundTripExecutor(object):
    def __init__(self, address):
        self.address = address

    @JOverride
    def apply(self, blockchain_context):
        round_trip_address = self.address
        unsigned_tx = BoxOperations.createForSender(Address.create(round_trip_address),
                                                    blockchain_context).withAmountToSpend(
            1000 * 1000 * 1000).putToContractTxUnsigned(Address.create(round_trip_address).toErgoContract())
        return blockchain_context.newProverBuilder().build().reduce(unsigned_tx, 0)


def get_base64_reduced_tx(executor):
    network_type = NetworkType.TESTNET
    node_client = RestApiErgoClient.create("http://127.0.0.1:9052/", network_type, "",
                                           RestApiErgoClient.getDefaultExplorerUrl(network_type))
    reduced_tx = node_client.execute(executor)
    return base64.urlsafe_b64encode(bytes(reduced_tx.toBytes())).decode('utf-8')


testnet_address = os.environ["ERGO_TESTNET_ADDRESS"]
print(get_base64_reduced_tx(ReducedRoundTripExecutor(testnet_address)))
```

### Minting a token

Append this example to the preceding Python script while the JVM is running. Put an image named `picture.png` in the working directory. [EIP-4](https://github.com/ergoplatform/eips/blob/master/eip-0004.md) puts the SHA-256 hash of the picture in R8. The content link in R9 is optional. The example omits it.

```python
import hashlib
from pathlib import Path
from org.ergoplatform.appkit.impl import Eip4TokenBuilder


@JImplements(java.util.function.Function)
class TokenBuilder:
    def __init__(self, picture):
        self.digest = hashlib.sha256(picture.read_bytes()).digest()

    @JOverride
    def apply(self, token_id):
        return Eip4TokenBuilder.buildNftPictureToken(
            token_id, 1, "Picture token", "Description", 0,
            bytearray(self.digest), None
        )


@JImplements(java.util.function.Function)
class MintTokenExecutor:
    def __init__(self, address, picture):
        self.address = address
        self.builder = TokenBuilder(picture)

    @JOverride
    def apply(self, blockchain_context):
        sender = Address.create(self.address)
        unsigned_tx = (
            BoxOperations.createForSender(sender, blockchain_context)
            .withAmountToSpend(1_000_000)
            .mintTokenToContractTxUnsigned(sender.toErgoContract(), self.builder)
        )
        return blockchain_context.newProverBuilder().build().reduce(unsigned_tx, 0)


picture = Path("picture.png")
print(get_base64_reduced_tx(MintTokenExecutor(testnet_address, picture)))
```

`BoxOperations` supplies the new token ID to `TokenBuilder.apply` after choosing inputs. The mint and round-trip examples build separate unsigned transactions that may select the same inputs. Review the selected boxes before signing. When embedding this code in a larger script, call `jpype.shutdownJVM()` in a `finally` block after the last JVM operation.

### Please note

You can find published Python artefacts here <https://github.com/ergo-pad/ergo-python-appkit>
