---
owner: docs
last_reviewed: 2026-12-23
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-installer.sh
source_of_truth:
  - https://github.com/ergoplatform/ergo/blob/master/ergo-installer.sh
---

# How to set up and configure a full Ergo node

Use the [manual setup guide](manual.md) to verify the release JAR, configure local API access and start the node as an unprivileged user.

The upstream [Linux installer](https://github.com/ergoplatform/ergo/blob/master/ergo-installer.sh) takes the API key as a command-line argument and prints it in the installation summary. Avoid running it in a shared terminal or a job that records output. If you have already exposed a key, generate a new one and [update the hash](conf.md#rest-api-settings) before restarting the node.
