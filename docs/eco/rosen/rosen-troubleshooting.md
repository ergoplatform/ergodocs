---
owner: docs
last_reviewed: '2026-05-29'
ia_status: directory
---
# RosenBridge Troubleshooting Guide

This guide helps diagnose and resolve the most common issues users see when bridging with Rosen. It complements the FAQs and Watcher/Guard docs with practical checks and fixes.

See also:

- [How it works](token-transfer-flows.md)
- [Fees and dust](fees-and-dust.md)
- [Security posture](security-model.md)
- [Watcher setup/troubleshooting](watcher.md)
- [Team/Operations FAQ](rosen-faq.md)

Useful links:

- Rosen App: https://app.rosen.tech
- Events Status: https://app.rosen.tech/events
- Asset List (verify tokens): https://app.rosen.tech/assets

## My event looks stuck

1. Check whether the source transaction was submitted and confirmed. Search the [Events page](https://app.rosen.tech/events) using **Source Tx ID**. An event can take a few minutes to appear after confirmation.
2. Check the [app](https://app.rosen.tech/) for warnings or a pause. Follow official announcements. [Rosen’s FAQ](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L574-L610) explains why an existing transfer may also wait during a pause.
3. If you see **Payment Sent**, check the payment transaction on the destination explorer. A **Reward Pending** status refers to a different transaction. See [payment and reward statuses](events-and-status.md#status-mapping-in-the-app).
4. If progress stalls, [open a support ticket](#when-to-escalate) with the original details. **Do not send again.** Resending creates another transfer.

## “Insufficient ERG” but I have funds

Cause:

- Your wallet UTXOs may be fragmented into many small boxes, causing insufficient available value for fees in a single transaction.

Fix:

- Use wallet optimization / consolidation (e.g., Nautilus “Wallet Optimization”).
- Try reducing concurrent transactions so available inputs are not locked by pending txs.

More background: [fees-and-dust.md](fees-and-dust.md)

## rsToken not visible on target chain

Symptoms:

- Bridged completed, but token not shown by your wallet/DEX

Checks:

- Verify token on official Asset List: https://app.rosen.tech/assets
- For EVMs, add the token contract manually in your wallet (MetaMask etc.).
- For Cardano/Ergo, ensure your wallet supports the asset standard and is fully synced.

Never trust token addresses from chats/DMs; always cross-check with the official Asset List.

## EVM approval or “allowance” issues

Symptoms:

- Unable to swap/provide LP; DEX asks for repeated approvals

Checks:

- Reset/cancel stuck pending approvals in your wallet
- [Review token approvals](https://support.metamask.io/more-web3/learn/how-to-revoke-smart-contract-allowances-token-approvals/) for the affected address and network.
- Ensure you’re on the correct network and the token contract matches the Asset List

## High or unexpected fees

Symptoms:

- Total fees higher than expected

Check the quote in the [Rosen app](https://app.rosen.tech/). The **Bridge Fee** is the greater of a minimum and a percentage. The **Transaction Fee** covers the destination payment. Both reduce the amount received. Your wallet also pays the source chain's network fee. See [Rosen's fee calculation](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L401-L442).

Compare the amount you would receive with the amount sent. Check [Min Transfer](rosen-faq.md#are-there-minimums-or-maximums) before submitting a small transfer.

## Long BTC/UTXO chain delays

Bitcoin & other UTXO chains:

- Delays are normal during fee spikes/mempool congestion
- Watchers require conservative confirmations before proceeding
- If using a self-run node (for Watchers), Bitcoin must be full with txindex=1 (not pruned). See [bitcoin-watcher.md](bitcoin-watcher.md)

## Wrong destination address or chain

If you provided an incorrect destination address or selected the wrong target chain:

- Transactions are final; Rosen cannot reroute assets post-finality
- Provide the full details to support immediately; outcomes depend on chain and status
- Always copy addresses from your wallet; avoid hand-typing

<a id="event-approved-but-no-finalization"></a>

## Payment approved but no finalization

Symptoms:

- **Payment Approved** appears, but you cannot yet find a payment transaction on the destination chain.

Checks:

- Guard validation/signature collection is in progress; timing varies with chain and load
- Large-value transfers can be delayed for additional checks or liquidity positioning
- Continue monitoring https://app.rosen.tech/events

## Cardano/Ergo wallet synchronization issues

Symptoms:

- Wallet doesn’t show the bridged asset or updated balance

Fix:

- Ensure wallet fully synced to tip
- Restart wallet app; some wallets cache state
- Re-import account in extreme cases (with seed); verify balances in explorer first

## Bridged token appears but DEX refuses to list/swap

- DEXs may need token metadata or listing; permissionless DEXs usually accept by contract
- Verify the token contract and decimal settings
- Some curated venues require a manual listing process

## Troubleshooting matrix

- Delayed events: Check confirmations → Events page → Chain congestion → Large-value transfers → Support
- Wallet errors (insufficient ERG) → Check whether the source transaction was already sent before building another transaction.
- Token visibility: Verify Asset List → Add token contract in wallet → Sync wallet
- EVM approvals: Reset approvals → Use official approval checkers → Confirm correct network/contract
- Watcher operators: see [watcher setup and FAQ](watcher.md) for logs, volumes, health, `minBoxValue`, and architecture-specific issues.

## When to escalate

Prepare:

- Source chain tx hash and target chain tx hash (if any)
- Destination address and asset
- Event URL from https://app.rosen.tech/events
- Time and exact error text. Redact personal information and secrets from screenshots.

Use the project's [official site](https://rosen.tech/) to find the support channel and open a private ticket. Never share a seed phrase, wallet password or signing key.
