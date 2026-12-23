---
tags:
  - ErgoLand
  - Sigmaverse
  - Ecosystem
  - dApp
owner: docs
last_reviewed: 2026-12-23
source_repos:
  - repo: andrehafner/ergoland
    branch: main
    paths:
      - README.md
      - sort.json
source_of_truth:
  - https://ergoland.ergoplatform.com/
  - https://github.com/andrehafner/ergoland
ia_status: directory
---

# ErgoLand (formerly Sigmaverse)

[ErgoLand](https://ergoland.ergoplatform.com/) is a directory of Ergo applications, wallets, explorers, games and tools. Use **Dev** to find developer resources and **Archive** to identify projects that are no longer maintained or online. A listing alone does not establish that a project is safe to use.

## Add or update a listing

1. Follow the [submission guide](https://ergoland.ergoplatform.com/add-dapp.html) and find the project in [`projects.json`](https://github.com/andrehafner/ergoland/blob/main/projects.json). Edit an existing entry instead of creating a duplicate.
2. Choose a category exactly as it appears in [`sort.json`](https://github.com/andrehafner/ergoland/blob/main/sort.json). A category outside that list will hide the project from the directory.
3. Open a pull request against the [ErgoLand repository](https://github.com/andrehafner/ergoland). For a retired project, set `category` to `"Archive"`. To hide a listing, set `"publish": false`.

The [ErgoDocs project directory](project-directory.md) is maintained separately.
