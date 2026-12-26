---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ThierryM1212/ergo-token-minter
    branch: main
    paths:
      - src/index.js
source_of_truth:
  - https://github.com/ThierryM1212/ergo-token-minter/tree/main/src/index.js
  - https://github.com/ergoplatform/ergo-appkit/blob/80fb0e7d3c839450fe40d4c9666ad5ac53ecdc4a/lib-api/src/main/java/org/ergoplatform/appkit/UnsignedTransactionBuilder.java
  - https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/mining/StorageRentClaimBuilder.scala
---

# Burning a token

Burning destroys units of an existing token by spending boxes containing those units and returning fewer units in the transaction's outputs. The reduction is irreversible once confirmed. If you only want to hide an unwanted token, check whether your wallet can hide it without a transaction.

!!! warning "Check every output"
    Verify the token ID and raw amount. Sending tokens to a [script](p2s.md) that always returns false leaves them in a box. It does not burn them in that transaction. The [storage rent rules](rent.md) can later apply even to that box. The [reference client's rent collector](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/mining/StorageRentClaimBuilder.scala#L141-L179) can recreate a box or consume it when it cannot cover rent.

Wallet interfaces include [TokenJay](https://www.tokenjay.app/app/#burntoken), [Ergo Token Minter / Burner](https://github.com/ThierryM1212/ergo-token-minter) and [SAFEW](https://github.com/ThierryM1212/SAFEW/blob/1fcf4a9e28c3e61ff259d90fcd742770ad288bf6/src/components/SendTransaction.js#L292-L310). Review the complete draft in your wallet before approving it. Never enter a recovery phrase into a token-burning site.

## Programmatically

For each existing token ID, sum its raw amounts in the spending inputs and subtract its amounts in **all** outputs, including change. Data inputs do not contribute tokens. For example, spending 100 units and returning 70 as change burns 30. If the builder returns all 100, nothing is burned. Check unrelated assets as well as the ERG fee and change address.

### Using AppKit

[AppKit](appkit.md) exposes [`UnsignedTransactionBuilder.tokensToBurn(ErgoToken...)`](https://github.com/ergoplatform/ergo-appkit/blob/80fb0e7d3c839450fe40d4c9666ad5ac53ecdc4a/lib-api/src/main/java/org/ergoplatform/appkit/UnsignedTransactionBuilder.java#L86-L99). Pass all tokens to burn in [one call per builder](https://github.com/ergoplatform/ergo-appkit/blob/80fb0e7d3c839450fe40d4c9666ad5ac53ecdc4a/lib-impl/src/main/java/org/ergoplatform/appkit/impl/UnsignedTransactionBuilderImpl.scala#L78-L85). AppKit 6.0.0 and 6.0.1 reject a second call. The helper below handles one token ID. Supply an `ErgoToken` with the exact ID and amount to destroy.

```java
import org.ergoplatform.appkit.UnsignedTransactionBuilder;
import org.ergoplatform.sdk.ErgoToken;

final class BurnExample {
    static UnsignedTransactionBuilder burn(
            UnsignedTransactionBuilder builder, ErgoToken amountToBurn) {
        return builder.tokensToBurn(amountToBurn);
    }
}
```

Set the inputs, outputs, fee and wallet change address before building. Inspect the unsigned transaction. AppKit's [change-output test](https://github.com/ergoplatform/ergo-appkit/blob/80fb0e7d3c839450fe40d4c9666ad5ac53ecdc4a/appkit/src/test/scala/org/ergoplatform/appkit/ChangeOutputSpec.scala#L182-L215) checks that the unburned balance returns in change.

### Ergo Token Minter Integration

The [minter implementation](https://github.com/ThierryM1212/ergo-token-minter/blob/28db4f9025e9c4b01cda2409ebd712527afff0a5/src/index.js#L194-L293) selects boxes, builds an unsigned transaction and adjusts output assets before asking the wallet to sign. Its [submission flow](https://github.com/ThierryM1212/ergo-token-minter/blob/28db4f9025e9c4b01cda2409ebd712527afff0a5/src/index.js#L447-L482) submits the signed result. Editing an already signed transaction changes what was authorized. Rebuild and review a new draft if an output needs to change.

Verify the final raw amounts independently. This version parses the display amount using floating-point arithmetic and caps a request above the balance at the available amount. Reject the draft if the resulting burn differs from what you intended.
