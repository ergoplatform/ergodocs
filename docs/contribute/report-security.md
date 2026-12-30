---
title: Report a Security Problem
description: Where to report a vulnerability in Ergo software in private, what to write, and what to do when a project has no private form.
tags:
  - security
  - contribute
  - development
owner: docs
last_reviewed: 2026-12-30
---

# Report a Security Problem

If you found a bug that can stop nodes, split the chain, or let somebody take funds, report it in private first. An open issue, a pull request, or a message in a public chat also shows the bug to attackers.

## Where to report

These projects accept private reports on GitHub (checked on 30 December 2026). You need a GitHub account. Only you and the maintainers of the project can read the report.

| Project | Private form |
| --- | --- |
| Ergo node | [ergoplatform/ergo](https://github.com/ergoplatform/ergo/security/advisories/new) |
| Script interpreter (`sigmastate-interpreter`) | [ergoplatform/sigmastate-interpreter](https://github.com/ergoplatform/sigmastate-interpreter/security/advisories/new) |
| `sigma-rust`, `ergo-lib` | [ergoplatform/sigma-rust](https://github.com/ergoplatform/sigma-rust/security/advisories/new) |
| Oracle pools | [ergoplatform/oracle-core](https://github.com/ergoplatform/oracle-core/security/advisories/new) |
| Fleet SDK | [fleet-sdk/fleet](https://github.com/fleet-sdk/fleet/security/advisories/new) |
| Nautilus wallet | [nautls/nautilus-wallet](https://github.com/nautls/nautilus-wallet/security/advisories/new) |
| Rosen Bridge | The repository with the problem, for example [rosen-bridge/guard-service](https://github.com/rosen-bridge/guard-service/security/advisories/new) |

For another project, open its repository, then the tab **Security and quality** (**Security** on some pages), and look for **Report a vulnerability**. If the button is missing, ask a maintainer in the chat of the project for a private contact. Say only that it is about security, and give no details there.

## What to write

- **What can happen:** lost funds, stopped nodes, a chain split, or wrong data.
- **Where:** the version or commit, and the settings if they matter.
- **How to repeat it:** the shortest steps, on a private network or on testnet. Do not try it on mainnet or with the funds of other people.
- **Who knows:** whether you told somebody else, and whether you see signs of an attack.
- **A repair,** if you have one. Keep it in the report, because a public pull request shows the problem.

Write one report for each problem.

## What happens next

The maintainers answer in the report. Agree with them there on the repair and on the day when the problem becomes public. Each project decides on its own how fast it answers and whether it pays a reward.

If an attack is already going on, write "attack going on" into the title. Then ask a maintainer in the chat to read the report, without details.

## Related

- [Security Basics](security-basics.md) for wallets, dApps, and bridges
- [Technical Guidelines](technical-guidelines.md) for ordinary bugs and pull requests
