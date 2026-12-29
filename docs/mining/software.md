---
tags:
  - Mining Software
  - Mining
  - GPU
  - AMD
  - Nvidia
  - Intel
owner: docs
last_reviewed: 2026-11-26
source_repos:
  - repo: cyberia-to/erga
    branch: main
    paths:
      - README.md
  - repo: Emryk-LLC/rigel-mining-toolbox
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/cyberia-to/erga
  - https://github.com/Emryk-LLC/rigel-mining-toolbox
---

# Software

| Coins | Miners | nvidia | AMD | Intel | Dev Fee |
|-------|--------|--------|-----|-------|---------|
| ERG | [lolminer](https://github.com/Lolliedieb/lolMiner-releases) | | | | 1.5 % |
| ERG | [Nanominer](https://github.com/nanopool/nanominer/releases) | | | | [2.5%](https://github.com/nanopool/nanominer#readme) for Autolykos |
| ERG | [SRB Miner](https://github.com/doktor83/SRBMiner-Multi/releases) | | | | 2 % |
| ERG | [NB Miner](https://github.com/NebuTech/NBMiner) | | | | 2 % |
| ERG | [Team Red Miner](https://github.com/todxx/teamredminer/releases) | | | | 2 % |
| ERG | [Trex Miner](https://github.com/trexminer/T-Rex/releases) | | | | 2 % |
| ERG+KAS | BzMiner | | | | |
| ERG+KAS | Gminer | | | | |
| ERG+KAS | [SRB Miner](https://github.com/doktor83/SRBMiner-Multi/releases) | | | | 2 % |
| ERG | [Rigel](https://github.com/rigelminer/rigel) | | | | Check upstream |

Nanominer’s developer fee and Nanopool’s pool fee are separate charges. The miner’s README and [Autolykos2 guide](https://help.nanopool.org/hc/en-us/articles/4910969348509-Autolykos2-Ergo) list a developer fee of 2.5% of mining time. The [pool information page](https://help.nanopool.org/hc/en-us/articles/4899456782237-Pool-information) lists 5% for Nanominer. Check the documentation for your installed version before estimating returns.

### Source Code Miners

- [AMD miner](https://github.com/mhssamadani/Autolykos2_AMD_Miner)
- [Nvidia miner](https://github.com/mhssamadani/Autolykos2_NV_Miner)

### Other Miners

- [erga](https://github.com/cyberia-to/erga): community Autolykos v2 pool miner for Apple Silicon, with a desktop app and CLI. The installed binary supports `erg mine`, `erg mine <host> <port> <address>`, `erg mine --intensity max|eco|min`, `erg status`, `erg link`, `erg difftest`, and `erg buildbench`; the GUI runs mining in a separate process. Upstream requires macOS 14+ and at least 16 GB of unified memory, and says releases are not notarized. Autolykos rebuilds a growing table every block: at the documented ~1.86M height it uses about 6.8 GiB for the table and roughly 7.1 GB steady / 8.5 GB peak; `max`/`eco` double-buffering needs about 3/8 GB spare and `min` disables prefetch. Back up the generated 15-word wallet seed. Hardware support and accepted pool shares do not guarantee profitability; check upstream memory and pool notes before use.
- [CUDA-based GPU miner for Ergo](https://github.com/ergoplatform/Autolykos-GPU-miner) for NVidia cards
- [OpenCL miner for ERGO](https://github.com/mhssamadani/ergoAMDminer) for AMD cards

### Toolboxes and Setup Helpers

- [Rigel Mining Toolbox](https://github.com/Emryk-LLC/rigel-mining-toolbox): Fedora Toolbox environment for mining ERG with Rigel on Aurora-DX Linux and Nvidia GPUs. Review the repository before use because it packages a miner binary and host-specific setup assumptions.
