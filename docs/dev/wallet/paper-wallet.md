---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: arobsn/ergo-paper-wallet
    branch: master
    paths:
      - README.md
source_of_truth:
  - https://github.com/arobsn/ergo-paper-wallet
  - https://ergopaperwallet.org/
---

# Ergo Paper Wallet

The [Ergo Paper Wallet project](https://github.com/arobsn/ergo-paper-wallet) provides an offline generator. The [project site](https://ergopaperwallet.org/) links to a self-contained `standalone.html` file. The built file is in the [published branch](https://github.com/arobsn/ergo-paper-wallet/blob/gh-pages/standalone.html). The default branch contains [the build configuration](https://github.com/arobsn/ergo-paper-wallet/blob/master/vue.config.js).

1. Check the source of the downloaded file before transferring it to a trusted offline device. Disconnecting a device cannot make a modified generator trustworthy.
2. Generate a new wallet offline. Keep the recovery material away from cameras, cloud storage, shared printers and print queues. Never type an existing seed into a hosted generator.
3. Before funding the address, verify that you can restore the same address on a trusted offline device. If your chosen wallet supports a mnemonic passphrase, preserve the exact passphrase separately. A different passphrase derives a different wallet.

See the [cold wallet guide](cold-wallet.md) for backup and spending considerations.

/// details | Comprehensive Video Guide
    {type: info, open: true}
Discover how to utilize the Ergo Paper Wallet effectively by viewing the detailed video tutorial available [here](https://www.youtube.com/watch?v=0qTasq-nSNw).
///
