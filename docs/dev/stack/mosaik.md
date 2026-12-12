---
title: Mosaik
description: Overview of Ergo Mosaik, a JSON-based UI system for Ergo dApps.
tags:
  - development
  - dApp
  - kotlin
  - wallet
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: MrStahlfelge/mosaik
    branch: develop
    paths:
      - README.md
      - backend-demo
      - backend-demo-kotlin
source_of_truth:
  - https://github.com/MrStahlfelge/mosaik
---

# Mosaik

Mosaik is a UI system for Ergo dApps. It uses JSON served over a REST API so wallet apps, desktop debuggers, or browser executors can render dApp interfaces without each dApp building a separate native client.

For current hands-on material, use the maintained tutorial pages:

| Goal | Page |
| --- | --- |
| Understand the model | [Mosaik Intro](intro.md) |
| Build a simple UI | [A Simple UI](tutorial2.md) |
| Process user input | [Processing Data](tutorial3.md) |
| Add ErgoPay flows | [ErgoPay UI](tutorial4.md) |
| Run in web browsers | [Web UI](tutorial5.md) |
| Dockerize and deploy | [Deployment](mosaik-docker-flux.md) |
| Study examples | Example Apps page in this section |

## Choose a compatible view

Read the `Mosaik-mosaikVersion` request header and set `targetMosaikVersion` in the response manifest. The [Mosaik version guide](https://github.com/MrStahlfelge/mosaik#mosaik-versions) lists Ergo Wallet App through 2.5.1 as a version 2 executor. [SigmaSwap](https://github.com/andrehafner/SigmaSwap) provides examples of wallet-rendered forms that prepare transactions for review.

Older executors ignore optional card tints and searchable or segmented dropdown settings. Reserve version 3 status colors, new icons, text styles and destructive buttons for executors that support them. An unknown enum can prevent the whole view from opening.

For a status display that polls the backend, use `LazyLoadBox.loadDelay` only on version 3 or later. An older wallet ignores the delay and can request the next view immediately in a loop. Test both versions with the repository’s `:desktop-demo:preview` task.

## When to Use It

Mosaik fits dApps that want wallet-rendered UI, Kotlin/JVM backend code, ErgoPay-style signing flows, or reusable UI definitions that can run across executors.

Use a normal web frontend instead when you need full control over visual styling, pixel-level layout, or browser-only wallet connector flows.

## Related Pages

- [Frameworks](frameworks.md)
- [Kotlin](kotlin.md)
- [AppKit](appkit.md)
- [ErgoPay](ergo-pay.md)
- [dApp Connector](dApp.md)
