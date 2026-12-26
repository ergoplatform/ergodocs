---
tags:
  - Data Model
  - Transactions
---
# Transactions

An Ergo transaction consumes one or more [boxes](box.md) and creates new ones. The state change is atomic. If validation fails, none of the inputs are spent.

## Anatomy

Each transaction executed on Ergo consists of **these three things**.

- `One or more` **Input boxes**
  - This is the source of your funds for the transaction.
  - These boxes must already exist and will be destroyed by the transaction.  
  - Each spending input must satisfy its guarding conditions or an applicable [storage rent rule](rent-spending.md).
- `One or more` **Output boxes**  
  - This is your destination of funds.
  - These boxes will be created.
- `Zero or more` **Data-Input boxes**  
  - These are additional boxes whose data can be referenced and used by smart contracts of the inputs.
  - The guard script in these boxes will not be evaluated.

### Data Inputs

Many transactions can use the same [data input](read-only-inputs.md) while the referenced box remains available. Each transaction includes the box ID in its own [data input list](format.md#transaction-serialization). Reading the box leaves its ERG and tokens in place.

## Overview

- A spending input carries a proof and a context extension. The extension supplies any input-specific values needed during script evaluation. A transaction's data inputs are listed separately.
- Include all outputs, including change and any [miner fee](min-fee.md), when [checking the balance](validation.md).
- Transactions are not encrypted, meaning you can publicly view transactions included in blocks.

## Tools

- [Transaction builder](https://thierrym1212.github.io/txbuilder/) |  The application allows you to manipulate Ergo JSON transactions with a UI and to sign them with a wallet or to prepare the JSON for the Swagger API. It can also load the JSON of an unsigned transaction to edit it.  | [GitHub](https://github.com/ThierryM1212/transaction-builder/)  | [Video](https://youtu.be/0VhfY7osT2k)
