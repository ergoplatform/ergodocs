---
owner: docs
last_reviewed: '2026-05-29'
ia_status: directory
---

# FAQs: Rosen Bridge Operations and Features

### What is the bridge fee structure?

Check the quote in the [Rosen app](https://app.rosen.tech/). The **Bridge Fee** is the greater of a minimum and a percentage. The **Transaction Fee** covers the destination payment. Both reduce the amount received. Your wallet also pays the source chain's network fee. See [Rosen's fee calculation](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L401-L442).

### Is there a maximum amount for a single transaction on Rosen Bridge?

Rosen's [FAQ](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L68-L70) lists no fixed maximum. Allow for fees and check the app's current limits. Large transfers can take longer if funds must move from offline storage.

### How is ADA managed within the system for transactions to Cardano?

Network fees in the transaction token on Ergo are sent to a dedicated address for covering network fees on different chains. Currently, the Rosen team manually manages this, with plans for future automation.

### How can a project add new token options to the bridge?

Projects pay a listing fee to the Rosen Fund, with potential discounts for open-source projects. This involves minting wrapped tokens and updating the token map. Fees are distributed to watchers and guards.

<a id="what-are-the-next-chains-to-be-added-following-ada"></a>

### How do I check whether a route is available?

Choose the source chain and then the target chain in the [Rosen app](https://app.rosen.tech/). The token list depends on the [selected route](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L54-L60). Check any warning banner before sending.

<a id="what-is-the-size-and-composition-of-the-team"></a>

### Who works on the bridge?

See the [team overview](rosen-team.md) and [Rosen repositories](https://github.com/rosen-bridge).

### How long do transfers take?

The [Rosen FAQ](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L565-L593) estimates one to two hours for a typical transfer. Timing depends on several factors.

- Source chain confirmation requirements (e.g., Bitcoin can take longer).
- Watcher consensus on Ergo and Guard validation/signatures.
- Network congestion and whether the bridge needs to move funds from offline storage.

If your event appears delayed beyond expectations, see “My event looks stuck — what should I check?” below.

### How many confirmations are required?

Confirmation thresholds are chain-specific and conservatively chosen to avoid reorgs:

- Watchers wait for a minimum number of confirmations on the source chain before proposing an event.
- Guards independently validate and may require additional confirmations for finality.
Thresholds are parameterized and may evolve; the Rosen UI tracks and enforces current requirements.

### How do I track my bridge event?

- Use the Rosen Events page: https://app.rosen.tech/events
- Monitor your source chain transaction on a reputable explorer.
- Use the [status guide](events-and-status.md#status-mapping-in-the-app) to distinguish payment processing from reward processing. Do not resend a pending transfer.

### My event looks stuck — what should I check?

- Ensure the source transaction is confirmed with enough confirmations.
- Verify you used the correct destination address.
- Check the Events page for status updates or errors.
- Consider network congestion (e.g., high gas or pending mempool).
- If significantly delayed beyond usual windows, contact support through official channels (Telegram/Discord).

### Are there minimums or maximums?

- The [minimum transfer](https://github.com/rosen-bridge/ui/blob/91e68cbf771c7a70d337d9dba8607ddbd5d98b20/apps/rosen/src/app/%28main%29/faqs/config.tsx#L461-L467) is the sum of the Bridge Fee, the Transaction Fee and one smallest unit of the token. Check **Min Transfer** on the form.
- The app may reserve part of the source chain’s native coin for fees.
- See [maximum transfer size](#is-there-a-maximum-amount-for-a-single-transaction-on-rosen-bridge).

### What fees do I pay and when?

See the [fee breakdown](#what-is-the-bridge-fee-structure) and [Ergo fee and dust handling](fees-and-dust.md). Recheck the quote before you sign, especially if you left the form open.

### How do I verify token contracts and avoid scams?

- Always use the official Rosen assets list: https://app.rosen.tech/assets
- Cross-check on reputable explorers (e.g., Etherscan, BscScan, CardanoScan).
- Avoid contracts shared via chats/DMs; use verified links from docs and the Rosen app.

### What happens during chain reorgs?

- Watchers wait for conservative confirmations; reorgs that occur before thresholds can reset the event.
- Guards validate against finalized states and only sign once safe; this improves security at the cost of latency.

### Do I need KYC to use Rosen?

- No. Rosen is an Ergo-centric bridge with a federated Guard set; normal usage does not require KYC.

### How are fees and rewards distributed?

- The bridge fee is shared between Watchers, Guards and the bridge.
- A portion of RSN emissions rewards participants during bootstrapping.
- See [Tokenomics](rosen-tokenomics.md) for the fee split and emission details.

### Where can I learn the security and operational details?

- [Design and assumptions](concepts-assumptions.md)
- [Security posture and threats](security-model.md)
- [End-to-end flows](token-transfer-flows.md)
- [Operational dust handling](fees-and-dust.md)
