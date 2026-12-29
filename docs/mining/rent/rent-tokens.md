# What about tokens, NFTs, etc?

A token's market value does not contribute to the ERG used to cover storage rent. Check **the box containing the token**, even if the wallet holds plenty of ERG in other boxes.

The [v6.0.9 interpreter](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L42-L54) distinguishes two cases.

- **More ERG than the calculated rent.** The replacement must preserve the tokens, guarding script and additional registers. Only the value and the creation information can change.
- **ERG equal to or below the rent.** The whole box can be consumed. The original owner can lose the tokens. The reference node's [mining settings](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/resources/application.conf#L100-L116) let miners retain specified tokens in their proceeds. Other tokens may be burned. A miner's selection policy gives the original owner no guarantee of recovery.

Check the [age of the box](rent.md#how-to-check-the-age-of-your-boxes) and [rent calculation](rent-fees.md). Spending the box into a fresh output you control before it becomes eligible lets you preserve the tokens. Check every token ID and amount in the new outputs before signing.

The [EIP-33 discussion](https://github.com/ergoplatform/eips/pull/68) concerns a proposal for token burning during collection.
