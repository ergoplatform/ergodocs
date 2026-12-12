---
tags:
  - Bounties
  - Grants
  - Funding
---
# Bounties

Check the [Ergo Bounties board](https://github.com/ErgoDevs/Ergo-Bounties) for open tasks, reservations and the rules for each program. A merged contribution alone does not guarantee payment.

## How to Claim a Bounty

For a listed task, check the original issue and open submission PRs before starting. Follow the [submission guide](https://github.com/ErgoDevs/Ergo-Bounties/blob/main/docs/bounty-submission-guide.md) to reserve the task with an `in-progress` submission and an expected completion date. Once the upstream PR has merged, add the work link and change the submission to `awaiting-review`.

## Educational Reward Program

The [ongoing programs guide](https://github.com/ErgoDevs/Ergo-Bounties/blob/main/docs/ongoing-programs.md) lists developer tutorials and guides. Search [ErgoDocs issues](https://github.com/ergoplatform/ergodocs/issues) for the topic and ask the bounty maintainers about eligibility and available funding before starting. For the documentation itself, follow [Contribute to the Docs](docs.md).

To claim for completed educational work, open a pull request in **ErgoDevs/Ergo-Bounties** using the program template. Add `submissions/<username>-educational-<topic>.json` with the work link, a description of its impact, `bounty_id` set to `program-edu`, `status` set to `awaiting-review` and `bounty_value` set to `0`. Title the PR `[EDUCATIONAL]` followed by the contribution title. Reviewers decide whether to approve a reward and its amount.

Submission files are public. Use a public contact method and receiving address. Never include recovery words or private keys.

## Development Reward Program

For significant contributions to Ergo repositories, link the merged upstream PR and use the development template in the [ongoing programs guide](https://github.com/ErgoDevs/Ergo-Bounties/blob/main/docs/ongoing-programs.md).

[GitCircles](gitcircles.md) is a separate experiment that maps merged contributions to on-chain rewards.
