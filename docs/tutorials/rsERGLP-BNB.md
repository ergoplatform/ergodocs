---
tags:
  - rsERG
  - Liquidity Pool
  - LP
  - PancakeSwap
  - BNB Chain
  - Rosen Bridge
  - Bridging
  - DeFi
  - Tutorial
  - Guide
owner: docs
last_reviewed: '2026-12-26'
source_of_truth:
  - https://github.com/rosen-bridge/contract/blob/c512022ef6c396f7ad22140bd49c26c0db01b192/tokensMap/Erg.mainnet-public-launch.json
  - https://developer.pancake.xyz/contracts/v3/addresses
  - https://docs.pancake.xyz/earn/pancake-pools/liquidity-guide
---

# Guide: How to Use rsERG on BNB Chain with PancakeSwap

This example follows ERG from Ergo through Rosen Bridge to an rsERG/USDT V3 liquidity position on BNB Smart Chain (BSC). PancakeSwap [now uses the name Pancake](https://blog.pancake.xyz/articles/pancake). Bridging and providing liquidity are separate operations, each with its own fees and risks.

## Step 1: Prerequisites

- An Ergo wallet holding enough ERG for the transfer and fees.
- A wallet you control on [BNB Smart Chain mainnet](https://docs.bnbchain.org/bnb-smart-chain/developers/wallet-configuration/) (chain ID `56`). Keep enough BNB for the gas estimates shown by your wallet, including any approvals and a later withdrawal.
- The pool's USDT token on BSC if your chosen price range requires it. A matching ticker on another network is insufficient.

## Step 2: Bridge ERG to BNB Chain with Rosen

1. In [Rosen Bridge](https://app.rosen.tech/), choose Ergo as the source, BNB Chain as the destination and ERG as the asset. Confirm that the route is available.
2. Enter the amount and your **own BSC receiving address**. Never use the pool or token contract as the destination.
3. Check the address, route, minimum amount, fees and expected receipt. Review the lock transaction in your Ergo wallet before signing.
4. Save the source transaction ID and follow the transfer in [Rosen Events](https://app.rosen.tech/events). Wait for the destination transfer to complete before using the tokens.

## Step 3: Verify and Import rsERG on BNB Chain

Compare the **full contract addresses** in your wallet and the pool. The [Rosen mainnet token map](https://github.com/rosen-bridge/contract/blob/c512022ef6c396f7ad22140bd49c26c0db01b192/tokensMap/Erg.mainnet-public-launch.json) lists the wrapped ERG contract under `binance`.

| BSC contract | Address | Check |
| --- | --- | --- |
| rsERG | `0xe0e8a04242f35b95dc64b07e0eae23a8e43a78e4` | 9 decimals |
| USDT | `0x55d398326f99059ff775485246999027b3197955` | 18 decimals |
| rsERG/USDT V3 pool | `0x609fc7345c5f98ef610650cba921a52a0cea9291` | 0.25% fee tier |

If the transfer is confirmed but rsERG is missing from the token list, select BSC and [display the token in MetaMask](https://support.metamask.com/manage-crypto/tokens/how-to-display-tokens-in-metamask/) using the rsERG contract. Importing a token only affects the wallet display. Stop if a contract address differs or a warning is unexplained.

## Step 4: Provide Liquidity on PancakeSwap

1. Open the [rsERG/USDT V3 pool](https://pancake.xyz/liquidity/pool/bsc/0x609fC7345C5F98ef610650CBa921A52A0ceA9291) on BSC. Compare the token pair, pool address and fee tier with the table. The same pair can have several pools.
2. Check liquidity and activity. For an independent check, the [Pancake V3 factory](https://developer.pancake.xyz/contracts/v3/addresses) on BSC should return the pool above for `getPool` with the two token addresses and fee `2500`.
3. Choose **Add Liquidity** and select a price range. For a direct V3 deposit, a range containing the current price normally requires both assets. A range entirely above or below the current price uses one asset and earns no swap fees until the price moves into range.
4. Enter the amount. Review the quoted amounts, price range and minimums. If the interface proposes a swap, review its price impact separately.
5. Check the network, contract requesting access and allowance for each approval. Limit approvals to the amounts you intend to deposit. An approval alone does not create a position.
6. Review the final transaction and gas estimate before signing. After confirmation, check that your wallet owns the new V3 position.

## Step 5: Manage Your Position and Safety Checks

- **Track the position.** [V3 positions](https://docs.pancake.xyz/earn/pancake-pools) are NFTs. Check the active range, underlying token amounts and uncollected fees. A 0.25% swap fee tier is not a guaranteed return. The position can be worth less than holding the two assets separately.
- **Plan for withdrawal.** Follow the [liquidity guide](https://docs.pancake.xyz/earn/pancake-pools/liquidity-guide) to remove liquidity and collect fees. The assets you receive depend on the price and range.
- **Review allowances.** Disconnecting a wallet leaves token approvals in place. See [MetaMask’s guide to revoking approvals](https://support.metamask.io/more-web3/learn/how-to-revoke-smart-contract-allowances-token-approvals/).

## Troubleshooting Common Issues

**Insufficient ERG.** Check the minimum transfer, the fee estimate and the spendable balance in your selected Ergo wallet. A balance error alone does not establish that you need to consolidate boxes.

**Pending bridge transfer.** Check the source transaction and Rosen event first. The [bridge guards](https://github.com/rosen-bridge/guard-service) handle the destination transaction. The recipient cannot speed up that transaction in MetaMask. Avoid submitting another transfer while the first is unresolved.

**Pending wallet transaction.** For a BSC approval or liquidity transaction you submitted yourself, check its hash and status before considering [MetaMask's replacement options](https://support.metamask.com/manage-crypto/transactions/how-to-speed-up-or-cancel-a-pending-transaction/).

**High price impact.** Check the token addresses, trade size, route and pool depth. Splitting an order does not guarantee a better total execution price.

## Quick Reference Links

- [Rosen Bridge](https://app.rosen.tech/)
- [Pancake](https://pancake.xyz/)
- [rsERG/USDT pool data on DEXTools](https://www.dextools.io/app/en/bnb/pair-explorer/0x609fc7345c5f98ef610650cba921a52a0cea9291)
