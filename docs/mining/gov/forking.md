---
tags:
  - Forking
  - Fork
---

# Forking

## Overview

Ergo's view is that disruptive hard forks should be avoided unless absolutely critical. Ergo implements various measures to prevent hard forks, such as pushing complexity to the application layer and enabling many things to be implemented via soft-forks.

The activation process depends on the proposed change. Standard [soft-fork voting](soft-fork.md#voting-process) uses a multi-epoch threshold followed by an activation delay. Other changes can specify their own signaling rules.

## Fork Types

- A [velvet fork](velvet-fork.md) adds optional data that upgraded clients can use even when only some miners include it. [NiPoPoW](nipopows.md) interlinks are an example.
- A [soft fork](soft-fork.md) narrows the set of valid blocks. Older nodes can accept compliant blocks without checking the new restrictions. [EIP-27](eip27.md) introduced re-emission through a soft fork.
- A [hard fork](hard-fork.md) allows blocks that older nodes can reject. Nodes following the new rules must upgrade. [EIP-37](eip37.md) changed the difficulty adjustment algorithm this way.

## Additional Information

For more information, refer to the [Ergo Improvement Proposals (EIPs)](https://github.com/ergoplatform/eips).

## Fork Prevention Measures

Ergo employs various measures to prevent disruptive hard forks:

- **Pushing complexity to the application layer**: By keeping the core protocol simple and pushing complexity to the application layer, Ergo reduces the need for frequent protocol-level changes that could lead to hard forks.
- **Enabling soft-forks**: Many features and improvements can be implemented through soft-forks, which allow for backward compatibility and gradual adoption without disrupting the network.

## Fork Activation Process

Check the individual EIP for the signal, voting window and activation height. For example, [EIP-27](eip27.md) counted blocks signaling an increase in the transaction output cost, while [EIP-37](eip37.md) used a separate, shorter voting window. Neither used the standard block-version voting schedule.
