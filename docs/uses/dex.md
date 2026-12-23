# Decentralised Exchanges (DEXs)

Use this page to find Ergo trading venues and related market tools. If you are new to wallets or signing transactions, start with [Using Ergo](using-ergo-intermediate.md) and [Security Basics](security-basics.md) first.

## Start Here

| Goal | Page |
| --- | --- |
| Compare routes across pools | [ErgoDEX](https://ergodex.io/) |
| Swap or provide liquidity | [Spectrum Finance](spectrum.md), [Mew Finance](mew-finance.md) |
| Explore order or grid-based trading | [Crystal Pool](crystal-pool.md), [Machina Finance](machina-finance.md), [Grid Trading](grid_trading.md) |
| Trade directly with another user | [P2P Trading](p2p-trading.md), [Single Transaction Swap](single-tx-swap.md) |
| Explore token data and markets | [Token Jay](token-jay.md), [Arbitrage](arb.md) |

## ErgoDEX routing

[ErgoDEX](https://ergodex.io/) combines quotes across existing pools and order types. Its [contract registry](https://github.com/ergodex/contracts) lists which contracts the interface uses for new trades and which only support existing orders, withdrawals or history. See [DEX bots](dex_bots.md) for template lookup examples.

The [ErgoDEX MCP server](https://github.com/ergodex/mcp) builds unsigned transactions for you to review in your own wallet. The separate [agent wallet](https://github.com/ergodex/agent-wallet) holds its own signing key and can trade within configured limits without asking you to sign every transaction. Treat it as a hot wallet.

## Background

Until 2020 DeFi Summer, Value Locked in DeFi ([TVL](https://medium.com/coinmonks/google-sheets-analytics-total-value-locked-in-defi-33b926c18a9f)) was too low to use the platforms effectively. After an increasing interest and new token issuance every day, Decentralized Exchanges (DEX) came into the sunlight.

Their benefits are for people who don’t want to give up the custody of their funds. DEXes democratized the exchange experience for both blockchain developers and crypto investors.

//// note | Decentralised Exchanges on Ergo

/// details | Mew Finance (Live)
{type: success, open: true}
[Mew Finance](mew-finance.md) is a sophisticated decentralized finance platform on the Ergo Blockchain, developed by HQ3rr and Aco Šmrkas, designed to deliver a secure, user-friendly, and innovative DeFi experience.
///

/// details | Spectrum Finance (Live)
     {type: success, open: true}
[Spectrum Finance](spectrum.md) is a pioneering open-source, cross-chain decentralized exchange (DEX) platform, currently offering liquidity provision (LP), yield farming, and babel fees on the Cardano (ADA) and Ergo (ERG) networks.
///

/// details | GuapSwap (V2 in Development)
     {type: success, open: true}
[GuapSwap](guapswap.md) is a fully decentralized smart contract profit swapping service on the Ergo Blockchain.

///
/// details | Palmyra ComDEX (MVP Live)
     {type: success, open: true}
[Palmyra ComDEX](palmyra.md), the flagship product of [zenGate](zengate.md), is an innovative ecosystem that enables the tokenization and listing of certified commodities for spot and futures trading on a global scale.
///

/// details | Machina Finance (In Development)
     {type: note, open: true}
[Machina Finance](machina-finance.md) is a grid- and limit-order DEX project with open-source contracts and a first public orders SDK for Fleet SDK transaction builders.
///

/// details | PiggyTrade (archived)
     {type: note, open: true}
[PiggyTrade](piggytrade.md) was the earlier name of [Truffle](truffle.md), a mobile trading app now archived in ErgoLand.
///

////

## Related Finance Pages

- Stable assets: [Stablecoins](stablecoins.md), [SigmaUSD](sigmausd.md), [Dexy](dexy.md), [Gluon](gluon.md)
- Lending and yield: [Lending](lending.md), [duckpools](duckpools.md), [SigmaFi](sigmafi.md), [Yield Farming](yield.md)
- Trading strategies: [Arbitrage](arb.md), [Grid Trading](grid_trading.md), [Options Trading](trading-options.md)
