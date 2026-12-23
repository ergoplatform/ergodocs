---
owner: docs
last_reviewed: '2026-05-29'
ia_status: directory
---
# Bonding Curves

Bonding curves are a useful primitive for continuous token offerings (CTOs), [augmented bonded curves](https://medium.com/giveth/deep-dive-augmented-bonding-curves-3f1f7c1fa751), and perhaps AMM DEXes.

There is a cheap way to do bonding curves on Ergo, with most of the load performed off-chain.

Suppose a project sells 100 tokens. The first costs 100 ERG, and each subsequent token costs 100 ERG more than the previous one. The last token costs 10,000 ERG. Selling all 100 raises `100 × (100 + 10,000) / 2 = 505,000` ERG. This is a linear bonding curve.

Sell-only
-------------

First, assume a token sale scenario only. The token issuer creates 100 boxes with one token each, with a set price for the token in register R4 of a box. The box is spendable if the spending transaction pays the price to the issuer's address (issuer's script in general).

Sell with buy-back
--------------------------

Now assume that token sell comes with a buy-back guarantee, e.g. seller is buying back tokens within one year since selling for 95% of the selling price. The selling contract requires a spending transaction to lock 95% of the price, at least with buying contract. Buying contract is time-locked and requires a spending transaction to send token bought-back to a predefined address (e.g. issuer's).

Clients
----------

As the curve is made upon many boxes, some work is required on the client-side, namely the possibility of finding boxes associated with the token and selling-script, and then sorting the boxes by R4.
