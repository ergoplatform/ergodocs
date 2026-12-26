# FleetSharp

[FleetSharp](https://github.com/pulsarz/FleetSharp) is a C# library for building Ergo transactions, inspired by the TypeScript [Fleet SDK](fleet.md).

## Usage

These methods build **unsigned** transactions with [FleetSharp 1.1.5](https://github.com/pulsarz/FleetSharp/blob/f575a1537586c3fd4c5ff9be6c5b401af662d27f/FleetSharp/Builder/TransactionBuilder.cs). Put the imports at the top of your file and the methods inside a class.

```cs
using System;
using System.Collections.Generic;
using FleetSharp;
using FleetSharp.Builder;
using FleetSharp.Models;
using FleetSharp.Sigma;
using FleetSharp.Types;
using static FleetSharp.Sigma.ConstantSerializer;
using static FleetSharp.Sigma.ISigmaCollection;
using static FleetSharp.Sigma.IPrimitiveSigmaType;
```

Use testnet boxes you control. Pass the current height and spendable wallet boxes as `height` and `inputs`. With a configured `Node` client you can request these with `await node.GetCurrentHeight()` and `await node.GetAllUnspentBoxesInWallet()`. Stop if the lookup fails or returns no boxes.

Choose the recipient separately. **Get `changeAddress` from the spending wallet.** Any remaining ERG and tokens can go there. Check the network, selected inputs, fee and every output in `tx.ToEIP12Object()` before considering a signature.

### Build an ERG payment { #example-that-sends-a-simple-erg-only-transaction-from-the-nodes-wallet }

One ERG is 1,000,000,000 nanoERG. The inputs must also cover the fee and any change box.

```cs
static ErgoUnsignedTransaction PayErg(long height, List<Box<long>> inputs,
    ErgoAddress recipient, ErgoAddress changeAddress)
{
    return new TransactionBuilder(height)
        .from(inputs)
        .to(new List<OutputBuilder> { new OutputBuilder(1_000_000_000L, recipient) })
        .sendChangeTo(changeAddress)
        .payMinFee()
        .build();
}
```

### Include tokens { #example-that-sends-a-transaction-with-some-tokens-from-the-nodes-wallet }

This payment includes 10,000 **raw units** of the specified token. Confirm the token ID and decimals before interpreting that amount.

```cs
static ErgoUnsignedTransaction PayTokens(long height, List<Box<long>> inputs,
    ErgoAddress recipient, ErgoAddress changeAddress, string tokenId)
{
    var payment = new OutputBuilder(1_000_000_000L, recipient)
        .AddToken(new TokenAmount<long> { tokenId = tokenId, amount = 10_000L });

    return new TransactionBuilder(height)
        .from(inputs)
        .to(new List<OutputBuilder> { payment })
        .sendChangeTo(changeAddress)
        .payMinFee()
        .build();
}
```

### Example minting tokens

Choose a wallet-controlled `owner` for the new tokens. Check which box the builder selects as the first input. Its box ID determines the token ID.

```cs
static ErgoUnsignedTransaction Mint(long height, List<Box<long>> inputs,
    ErgoAddress owner, ErgoAddress changeAddress)
{
    var issuance = new OutputBuilder(OutputBuilder.SAFE_MIN_BOX_VALUE, owner)
        .mintToken(new NewToken<long>
        {
            amount = 100L,
            name = "Test token",
            decimals = 0,
            description = "FleetSharp testnet example"
        });

    return new TransactionBuilder(height)
        .from(inputs)
        .to(new List<OutputBuilder> { issuance })
        .sendChangeTo(changeAddress)
        .payMinFee()
        .build();
}
```

### Select a contract input and set registers { #interacting-with-a-contract-by-ensuring-input-selection-and-setting-registers-this-is-purely-a-fictional-example-to-demonstrate-what-is-possible }

`.from(...)` supplies candidates. Use `.fromForcedInclusion(...)` to require a particular box. Reading its ErgoTree alone would only give you a script to use for an output.

This fictional contract takes an `Int` in R4 and a `Coll[Byte]` in R5. Supply a separate test contract box, its intended output address and a short byte string. The contract's own spending rules still apply. Check the draft against those rules, including any required value, tokens, proofs and context variables.

```cs
static ErgoUnsignedTransaction UpdateContract(long height, List<Box<long>> inputs,
    Box<long> contractBox, ErgoAddress contract, ErgoAddress changeAddress, byte[] data)
{
    var output = new OutputBuilder(OutputBuilder.SAFE_MIN_BOX_VALUE, contract)
        .SetAdditionalRegisters(new NonMandatoryRegisters
        {
            R4 = SConstant(SInt(47851)),
            R5 = SConstant(SColl(SigmaTypeCode.Byte, data))
        });

    return new TransactionBuilder(height)
        .from(inputs)
        .fromForcedInclusion(new List<Box<long>> { contractBox })
        .to(new List<OutputBuilder> { output })
        .sendChangeTo(changeAddress)
        .payMinFee()
        .build();
}
```

### Reading registers from a box

Use the same register layout as above. Only decode boxes whose contract and register types you have checked. Other contracts can assign entirely different meanings to R4 and R5.

```cs
static (int number, byte[] data) ReadRegisters(Box<long> box)
{
    var registers = box.additionalRegisters;
    if (registers?.R4 is null || registers.R5 is null)
        throw new ArgumentException("Expected R4 and R5.", nameof(box));

    return ((int)SParse(registers.R4), (byte[])SParse(registers.R5));
}
```
