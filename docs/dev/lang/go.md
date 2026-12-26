---
tags:
  - Go
  - Ergo
owner: docs
last_reviewed: 2026-05-27
source_repos:
  - repo: mgpai22/ergonnection-go
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/mgpai22/ergonnection-go
---

# Ergo Platform and Go

Go developers can interact with the Ergo blockchain primarily through bindings to the core `sigma-rust` library. See the main [sigma-rust bindings list](sigma-rust.md#bindings) for details.

The resources for integrating Ergo using the Go programming language are currently limited compared to some other languages. However, there are key projects available:

## Ergo-Golang

The [ergo-golang repository](https://github.com/pepenger/ergo-golang) is archived. Its early Go implementation is available for reference.

Please note that if you come across any issues or require more detailed instructions, you can always connect with the Ergo community. The [`#development` Discord channel](https://discord.gg/kj7s7nb) is an excellent platform to receive support from seasoned Ergo developers and community members.

### Ergo-lib-go

[*ergo-lib-go*](https://github.com/sigmaspace-io/ergo-lib-go/tree/main) is a Go wrapper around C bindings for ErgoLib from sigma-rust. This library provides Go developers with the ability to interact with the Ergo blockchain using the robust functionalities of ErgoLib, which is originally written in Rust.

### Ergonnection Go

[*ergonnection-go*](https://github.com/mgpai22/ergonnection-go) is a Go project related to Ergo network connectivity. Check repository status before using it in production.
