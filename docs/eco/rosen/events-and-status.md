---
owner: docs
last_reviewed: 2026-12-29
ia_status: directory
source_repos:
  - repo: rosen-bridge/ui
    branch: master
    paths:
      - packages/event-list-view/lib/constants.ts
      - apps/rosen/src/app/(main)/events/(list)/config.ts
      - apps/rosen/src/app/(main)/faqs/config.tsx
source_of_truth:
  - https://github.com/rosen-bridge/ui/blob/master/packages/event-list-view/lib/constants.ts
  - https://app.rosen.tech/events
  - https://app.rosen.tech/faqs
---

# RosenBridge Events & Status

Open [Events](https://app.rosen.tech/events) and search by **Source Tx ID**. Copy the transaction ID from the wallet you sent from. A success message after sending tells you the source transaction was submitted. Check the destination payment separately.

!!! warning "If a transfer is pending"
    Keep the original transaction ID. Sending again creates a second transfer. If the app shows a pause or warning, read the banner and follow the project's announcements. A transfer already in progress can also be delayed. See [Rosen's transfer guidance](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L565-L610).

## Event Lifecycle

1. **Source transaction.** Check that the source chain included your transaction. Watchers report the observed transfer on Ergo.
2. **Trigger.** The watcher reports can produce an event trigger. Guards check the transfer and coordinate payment.
3. **Payment.** Once a payment transaction is available, use **Payment Tx ID** to look it up on the destination chain. Check the asset, amount, destination and confirmations.
4. **Reward.** Rosen tracks the reward transaction separately. A pending reward alone does not mean the recipient is still waiting for payment.

## Status Mapping in the App

The [Events filters](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/events/%28list%29/config.ts#L111-L143) distinguish the source and payment transaction IDs. The [status labels](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/packages/event-list-view/lib/constants.ts) and [event mapping](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/packages/event-list-view/lib/migrations/sqlite/1797326767643-migration.ts#L35-L68) distinguish these stages.

| Status | What to check |
| --- | --- |
| Created, Triggered | Rosen has recorded the observation or its trigger. Check source confirmations. |
| Payment Pending, Payment Approved, Signing Payment, Payment Signed | Payment processing is underway. A signature alone does not show that the destination chain accepted the transaction. |
| Payment Sent | Look up the payment transaction on the destination chain. |
| Paid | Rosen records the payment as complete. Check the destination address and asset in the payment transaction. |
| Reward Pending, Reward Approved, Signing Reward, Reward Signed, Reward Sent, Rewarded | These refer to reward processing. Use the payment transaction to check what the recipient received. |
| Completed | Rosen reports a completed event. If the token is absent from your wallet, [check token visibility](rosen-troubleshooting.md#rstoken-not-visible-on-target-chain). |
| Payment Stalled, Payment Aborted, Reward Stalled, Reward Aborted | Identify which transaction is affected. Preserve the event link and transaction IDs for support. |
| Reached Limit, Timeout, Rejected, Fraud, Unknown | Read the event details and seek official support before taking further action. |

An event may also have a [custom status label](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/events/eventStatusParser.ts). Copy the exact label if you open a ticket.

## Typical Timing

Rosen's [FAQ](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L565-L593) estimates one to two hours for a typical transfer. A large transfer can take one to two days if funds must move from offline storage. Confirmation requirements, network congestion, destination fees and service interruptions can extend these estimates.

## What to Do at Each Stage

- **Before sending**, confirm that the [app](https://app.rosen.tech/) offers the source, destination and asset together. Check the minimum transfer, fees and receiving address.
- **If there is no event**, check the source explorer first. After confirmation, allow a few minutes for the event to appear, then search by source transaction ID again.
- **If the payment has been sent**, use the destination explorer to check inclusion and confirmations. A wallet or DEX may need to import the wrapped token before displaying it.

## When to Troubleshoot

If the event stays missing, stops progressing or displays an error, use the [troubleshooting guide](rosen-troubleshooting.md#when-to-escalate). Include the event link, transaction IDs, destination, asset and time in a private support ticket. Keep recovery phrases, signing keys and wallet passwords private.

## Visual Reference

This is one successful flow. The app can skip intermediate labels between updates.

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Triggered
    Triggered --> PaymentPending
    PaymentPending --> PaymentSigned
    PaymentSigned --> PaymentSent
    PaymentSent --> Paid
    Paid --> RewardPending
    RewardPending --> Rewarded
    Rewarded --> Completed
    Completed --> [*]
```

See [token transfer flows](token-transfer-flows.md) for the two transfer directions.
