---
tags:
  - rsERG
  - Liquidity Pool
  - LP
  - Uniswap
  - Ethereum
  - ETH
  - Rosen Bridge
  - Bridging
  - DeFi
  - Yield Farming
  - Tutorial
  - Guide
---

# Comprehensive Guide: Participating in rsERG Liquidity Pools

This guide walks you through the process of participating in rsERG/ETH liquidity pools. It covers essential precautions, the bridging process, and how to provide liquidity on Uniswap step by step.

## Important Notes

### rsERG token contract on Ethereum

Rosen Bridge represents ERG on Ethereum as **rsERG**, an ERC-20 token with nine decimal places. Its Ethereum token contract is `0x6C060Ba738af39A09F3b45ac6487dFC9Ebb885f6`.

Compare the full address with the [Rosen mainnet token map](https://github.com/rosen-bridge/contract/blob/c512022ef6c396f7ad22140bd49c26c0db01b192/tokensMap/Erg.mainnet-public-launch.json) and the [rsERG contract on Etherscan](https://etherscan.io/address/0x6C060Ba738af39A09F3b45ac6487dFC9Ebb885f6). Use the [Rosen asset list](https://app.rosen.tech/assets) to check the destination network. A pool contract has a different address. Neither contract address is your receiving address.

### Liquidity Pools (LPs)

A Uniswap v3 position earns a share of swap fees while the price is within the selected range. Outside the range, the position holds one asset and stops earning swap fees until the price returns. Even after fees, the position can be worth less than holding the original tokens separately.

Read [Uniswap’s liquidity risk overview](https://support.uniswap.org/hc/en-us/articles/37113550065549-What-are-the-risks-when-providing-liquidity) before depositing. Using a bridged token also introduces dependence on the bridge.

---

## Preparing for the Bridge

Before bridging ERG to Ethereum, make sure you control the receiving wallet. You will need ETH in that wallet for Ethereum network fees.

---

## Bridging Assets Using Rosen

To bridge ERG through Rosen, follow these steps:

1. **Access Rosen Bridge**: Visit the [Rosen Bridge application](https://app.rosen.tech/).
2. **Select Source and Target Chains**: Choose 'Ergo' as the source and 'Ethereum' as the target.
3. **Enter Destination Address**: Fill in the Ethereum destination address where you want to receive the assets.
4. **Select Token and Amount**: Choose 'ERG' as the token and specify the amount you wish to bridge.
5. **Review Fees**: The Rosen UI will display both the transaction fee and the bridge fee before you proceed.

After you review and submit the transfer, track it on the [Rosen events page](https://app.rosen.tech/events). Wait until you can verify receipt of rsERG on Ethereum before opening a liquidity position.

---

## Step-by-Step: Providing Liquidity on Uniswap

The screenshots illustrate a Uniswap v3 position. The interface can change. Check the [current Uniswap v3 instructions](https://support.uniswap.org/hc/en-us/articles/7423194619661-How-to-add-a-new-liquidity-position-to-Uniswap-v3) if your screen differs.

### Step 0: Check Gas Fees

Review the wallet’s network fee estimate before submitting each transaction. A transaction that executes and reverts can still [consume gas](https://ethereum.org/en/developers/docs/gas/).

### Step 1: Open Uniswap

Open the [Uniswap app](https://app.uniswap.org/) and select Ethereum.

### Step 2: Connect Your Wallet

Choose **Connect wallet** and select your wallet provider.

![Opening Uniswap](2.jpg)

Select the Ethereum account that holds your rsERG.

![Connecting Wallet](3.jpg)

### Step 3: Confirm Permission

Check the site and the connected account. Connecting a wallet and authorizing a contract to spend tokens are separate steps.

![Confirming Permission](4.jpg)

### Step 4: Access the Pool Section

Navigate to the “Pool” tab and click on “+ New Position.”

![Access Pool](5.jpg)

### Step 5: Choose Pair

Select ETH and look up rsERG using the verified Ethereum token address above. Check the full address before selecting the token.

### Step 6: Select the Fee Tier

The example shows the 1% fee tier. Verify the pool, fee tier and price range in the app. The range determines when your liquidity is active.

![Selecting Fee Tier](8.jpg)

### Step 7: Enter the Deposit Amount

Enter an amount for one asset. The required amounts depend on the current price and the selected range. A v3 position does not require a fixed 50/50 split.

![Entering Deposit Amount](9.jpg)

### Step 8: Preview and Confirm the Transaction

Click **Preview** to review the deposit details. Check the token amounts and selected range before choosing **Add**.

![Previewing Transaction](10.jpg)

### Step 9: Approving rsERG Interaction with Uniswap

If the existing allowance is insufficient, your wallet may request a token approval. Verify the spender, token contract and spending limit. An unlimited approval can cover future transfers as well as this deposit. See [how to review and revoke an approval](https://support.uniswap.org/hc/en-us/articles/15724901841037-How-to-revoke-a-token-approval).

### Step 10: Confirm the Transaction in MetaMask

Review the network, account, token amounts, price range, fee tier and estimated network fee before confirming. Reject any unexpected request.

### Step 11: Verify the Position

An approval alone does not create the position. Check that the liquidity transaction succeeded and that your wallet received the NFT representing the Uniswap v3 position.

![Confirming Transaction](12.jpg)

## Additional Tips and Notes

You can view the position under **Pool** in the Uniswap app. Check the price range and fees for that position. To verify the asset shown in your wallet, use the [rsERG token contract](https://etherscan.io/address/0x6C060Ba738af39A09F3b45ac6487dFC9Ebb885f6).

On Ergo, trading SigmaUSD in a pool and redeeming it through the [SigmaUSD bank](sigmausd.md) are separate operations. Pool prices can differ from the bank’s quote. Check the reserve conditions and fees before comparing them.

*Credit for this guide goes to Vadim on Telegram.*

## Resources

1. **Ethereum Token Details**:
   - **Token Name**: rsERG
   - **Contract Address**: `0x6C060Ba738af39A09F3b45ac6487dFC9Ebb885f6`
   - **[Uniswap v3 pool contract](https://etherscan.io/address/0x85bb44d0a6f2a5844975ef19149d9c4b0bb77b7d)**: `0x85bb44d0a6f2a5844975ef19149d9c4b0bb77b7d`

2. **Cardano Token Details**:
   - **Asset ID**: `asset1a7ej28cdf078tndzcvswm5whk2jrpd0z98vlg4`
   - **Policy ID**: `04b95368393c821f180deee8229fbd941baaf9bd748ebcdbf7adbb14`
   - **Token Explorer**: [rsERG on AdaStat](https://adastat.net/tokens/04b95368393c821f180deee8229fbd941baaf9bd748ebcdbf7adbb147273455247)
