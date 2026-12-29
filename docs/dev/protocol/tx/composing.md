# Composing Transactions

An Ergo transaction consumes existing [boxes](box.md) and creates new ones in a single state transition.

## Anatomy of a Transaction

- **Spending inputs** supply ERG and tokens. A transaction must spend at least one box. Each selected box is consumed in full.
- **Outputs** distribute the ERG and tokens. Include at least one output and account for payments, change and the [miner fee](min-fee.md).
- **Data inputs** optionally make other boxes available for inspection without spending them.

### Data Inputs

For example, two payments can read the same oracle price. Each payment includes the oracle box ID in its [data input list](read-only-inputs.md). The [block serializer](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/BlockTransactions.scala#L142-L159) writes each transaction separately. If the oracle box has already been spent, refresh the reference and review the new price before signing.

The transaction does not need to satisfy the oracle box's spending script just to read it. The spending scripts can still check the oracle's identity and data. The node [charges validation cost](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L389-L398) for each data input.

## Overview

- Check the [validation rules](validation.md) and provide any context extension values and proofs required by the spending inputs.
- Transactions are not encrypted, which means that transactions included in blocks can be viewed publicly.

## Tools for Composing Transactions

- [Transaction builder](https://thierrym1212.github.io/txbuilder/): This application enables you to manipulate Ergo JSON transactions with a UI and to sign them with a wallet or to prepare the JSON for the Swagger API. It can also load the JSON of an unsigned transaction for editing. [GitHub](https://github.com/ThierryM1212/transaction-builder/) | [Video](https://youtu.be/0VhfY7osT2k)
- Refer to this [basic tutorial for sending a transaction](basics.md#sending-payments) for an introduction.

Ergo also supports ['*Chained transactions*'](chained.md) (spending outputs of off-chain transactions).
