---
owner: docs
last_reviewed: 2026-05-26
source_repos:
  - repo: mgpai22/ergpy
    branch: main
    paths:
      - examples/example_5_bulk_mint_with_royalty.py
source_of_truth:
  - https://github.com/mgpai22/ergpy/tree/main/examples/example_5_bulk_mint_with_royalty.py
---

# NFT Examples

## Using Scala

See the historical [Scala minting example](https://github.com/LiliumErgo/lens/blob/cd99049f13eb6ab4489f0f880e8d36e33b27bdb2/src/main/scala/app/MintForDummiesCommands.scala#L11) for the `mint()` logic in Minting for Dummies.

## Using Ergo Python Appkit

[Ergo Python Appkit](https://github.com/ergo-pad/ergo-python-appkit) builds a minting output with `mintToken`. [EIP-4](https://github.com/ergoplatform/eips/blob/master/eip-0004.md) ties the new token ID to the first spending input. Keep that input first when assembling the transaction.

This example takes a configured `ErgoAppKit` instance, the selected first `InputBox` and the recipient's address on the same network. It creates one indivisible token and locks the output to that address.

```python
def build_nft_output(app_kit, first_input, recipient_address):
    return app_kit.mintToken(
        value=1_000_000,  # nanoERG
        tokenId=first_input.getId().toString(),
        tokenName="Example NFT",
        tokenDesc="One of one",
        mintAmount=1,
        decimals=0,
        contract=app_kit.contractFromAddress(recipient_address),
    )
```

The result is an `OutBox`. Add it to a transaction with the selected inputs, fee and change, then sign and submit the transaction. For media metadata, see the [EIP-4 register conventions](https://github.com/ergoplatform/eips/blob/master/eip-0004.md).

Reference links:

- [ErgoBox](https://github.com/ergo-pad/ergo-python-appkit/blob/main/ergo_python_appkit/ErgoBox.py)
- [ErgoAppKit](https://github.com/ergo-pad/ergo-python-appkit/blob/main/ergo_python_appkit/appkit.py)
- [ErgoTransaction](https://github.com/ergo-pad/ergo-python-appkit/blob/main/ergo_python_appkit/ErgoTransaction.py)
- [ergo-python-appkit module](https://github.com/ergo-pad/ergo-python-appkit/blob/main/ergo_python_appkit/__init__.py)
- [Building transaction and minting a token using AppKit from Python](appkit-node.md).

## More Examples

- [Bulk Mint with Royalties using v1 design in Python](https://github.com/mgpai22/ergpy/blob/main/examples/example_5_bulk_mint_with_royalty.py)
- [On-Chain NFTs](on-chain.md)

## References

- [Eip4TokenBuilder on GitHub](https://github.com/ergoplatform/ergo-appkit/blob/develop/lib-impl/src/main/java/org/ergoplatform/appkit/impl/Eip4TokenBuilder.java)
- [Eip4Token on GitHub](https://github.com/ergoplatform/ergo-appkit/blob/develop/common/src/main/java/org/ergoplatform/appkit/Eip4Token.java)
