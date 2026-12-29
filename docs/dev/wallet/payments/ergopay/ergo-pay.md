---
tags:
  - dApp Development
---

# ErgoPay

[ErgoPay](eip20.md) lets a dApp ask a compatible wallet to sign a transaction. You can open a link on the same device or use a wallet on another device to scan a QR code. The wallet shows the request for your review.

In this [developer discussion of ErgoPay](https://www.reddit.com/r/ergonauts/comments/sc9lbk/comment/hu9v6dk/), the wallet developer explains which parts of a transaction the dApp prepares.

## How the showcase works

The [example frontend](https://github.com/MrStahlfelge/ergopay-frontend-example) builds links for minting and burning tokens. The [example server](https://github.com/MrStahlfelge/ergopay-server-example) prepares the signing request. The original hosted demo depends on a server that is no longer available.

To try the flow, follow the [ErgoPay implementation tutorial](ep-tutorial.md) with a testnet wallet. If you reuse the frontend, point its `ERGOPAY_URL` and `BACKEND_URL` at your own server. Make sure both the browser and the wallet can reach it.

Check the network, outputs, token IDs, amounts and fee in your wallet before signing. Burning destroys the selected tokens. Use only test tokens created for the exercise.

## Implementing a dApp using ErgoPay

The dApp prepares the transaction. The wallet reviews it with the user and, if approved, signs it. See [EIP-0020](https://github.com/ergoplatform/eips/blob/master/eip-0020.md) for the request formats.

### ErgoPay vs web dApp connector

A browser connector exposes wallet functions to a web page. ErgoPay hands a request to the wallet through a URI. Both the wallet and the dApp must support the protocol.

* A **dynamic request** tells the wallet where to fetch the signing request. That endpoint must be reachable from the wallet, including when the wallet is on a different device.
* A **static request** embeds a reduced transaction directly in the URI. It avoids the extra request but has to fit in the link or QR code and cannot carry the optional message or reply URL.

## Resources

- [Ergo Wallet App](https://github.com/ergoplatform/ergo-wallet-app)
- [ergopay-payment-portal](https://github.com/MrStahlfelge/ergopay-payment-portal)
