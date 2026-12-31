---
title: Ergo Agent SDK
description: Python package for programs and AI agents which read Ergo data or send payments with limits.
tags:
  - Python
  - AI
  - agents
  - SDK
owner: docs
last_reviewed: 2026-12-31
source_repos:
  - repo: a-shannon/ergo-agent-sdk
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/a-shannon/ergo-agent-sdk
  - https://ergo-agent-sdk.readthedocs.io/
---

# Ergo Agent SDK

[Ergo Agent SDK](https://github.com/a-shannon/ergo-agent-sdk) is a Python package for programs and AI agents which read Ergo data or send payments. An agent gets the functions as tools for OpenAI, Anthropic, or LangChain.

!!! warning "Use version 0.3.1 or later"
    Versions 0.2.0, 0.2.1, and 0.3.0 were withdrawn from PyPI on 30 December 2026. Their actions for SigmaUSD, Rosen, and Spectrum could lose funds, and they also sent the API key of your node to public servers. If you used one of them, change this key and check the transactions that it sent.

## What it can do

| Task | Version 0.3.3 |
| --- | --- |
| Read balances (including exact `erg_nanoerg`), boxes, and waiting transactions | Yes |
| Read the ERG price and an estimate for a Spectrum swap | Yes, for information only |
| Read the state of SigmaUSD and Rosen | Yes |
| Check whether a transaction is pending or confirmed in a block, with height and confirmations | Yes |
| Send ERG and tokens (including consecutive payments within one block), mint a token | Yes, your own node signs |
| Swap on Spectrum, mint or redeem SigmaUSD, use the Rosen bridge | No, these calls stop with an error |

Install it with `pip install "ergo-agent-sdk>=0.3.3"`. The [README](https://github.com/a-shannon/ergo-agent-sdk/blob/main/README.md) has examples for reading, sending, persistent limits, and checking confirmations.

## Before an agent pays

- Give the agent its own wallet with a small amount, and try everything on testnet first.
- Set the limits in `SafetyConfig`: ERG for each payment and for each day, actions for each hour, the list of receivers, and `state_file` so counters persist across restarts and are shared across processes. Without `state_file`, counters reset when the process restarts. The limits count ERG, not tokens and not the miner fee. Refused direct calls (`send_funds`, `mint_token`) raise `SafetyViolation`.
- A payment counts against the limits before broadcast. If the node gives no clear answer, `send_funds` raises `SubmissionUnknown` with the `tx_id`; check `get_transaction_status` before retrying.
- Only calls through `ErgoToolkit` are checked. A transaction that you build with `TransactionBuilder` has no limits.
- Let a person confirm large payments.
- Do not put a seed phrase or the API key of a node into a prompt.
- Balances and boxes are read from the public mainnet explorer by default, which sees your addresses; pass `explorer_url` on `ErgoNode` to use a testnet or private explorer. Your node signs, submits, and is queried for its own pending transactions when building consecutive payments. Four read tools also contact third-party public APIs even on a private network: `get_erg_price` (falls back to `api.spectrum.fi`), `get_swap_quote` (`api.spectrum.fi`), `get_sigmausd_state` (`api.tokenjay.app`), and `get_rosen_bridge_status` (`api.llama.fi`).

## Links

- [Source code](https://github.com/a-shannon/ergo-agent-sdk)
- [Package on PyPI](https://pypi.org/project/ergo-agent-sdk/)
- [Changelog](https://github.com/a-shannon/ergo-agent-sdk/blob/main/CHANGELOG.md)
