# Using Babel Fees

## The Problem

You have enough tokens for a transfer but too little spare ERG for the miner fee. The tokens already live in boxes that carry ERG. Some of that ERG may be needed to create the recipient's box and return change.

## Babel Fees

A wallet that supports [Babel fees](babel-fees.md) can exchange some of your tokens for ERG inside the transaction. You need an available offer for the exact token ID, at a rate you accept, with enough ERG left to complete the swap.

## Providing Babel Fee Liquidity

If you want to **buy** a token with ERG, you can create an offer. Skip this step if you only want to pay a fee.

1. Follow [TokenJay's liquidity guide](https://tokenjay.app/babel.html) to open the app, select **Purchase Tokens** and open the Babel fee dashboard.
2. Connect your ErgoPay-compatible wallet. Choose the token and verify the token ID independently. Names can be reused.
3. Set the rate and the total **ERG you are offering**. Check which units the interface uses. For example, if a token has two decimal places, one displayed token equals 100 raw units. A price of 100,000 nanoERG per raw unit equals 0.01 ERG per displayed token.
4. Review the proposed transaction in your wallet. Check the rate, amount of ERG locked, withdrawal rights, fee and change address before signing. Cancel if any detail differs from your intended offer.

## Using Babel Fee Bank Boxes

1. Enter the payment and choose a supported fee token in your wallet. Check how many **additional** token units the swap will take.
2. Review the quote. For example, [Nautilus](https://github.com/nautls/nautilus-wallet/blob/8740a53f92d6439af02f70b9d279f846afd64e78/src/chains/ergo/babelFees.ts) filters offers for sufficient liquidity and ranks eligible boxes by the nanoERG offered per raw unit.
3. Check the recipient, payment, swap, miner fee and change. The provider receives the exchanged tokens in the replacement Babel box. Any wallet change should return to an address you control.
4. If the offer has been spent, refresh the quote and review it again. A replacement offer can have a different price.

## Conclusion

If no suitable offer is available, try another supported token or fund the fee with ERG. You can [preview a testnet swap](babel-impl.md) without signing.
