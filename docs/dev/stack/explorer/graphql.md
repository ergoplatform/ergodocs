# GraphQL

GraphQL queries allow flexible data fetching, reducing over-fetching and under-fetching. [gql.ergoplatform.com](https://gql.ergoplatform.com) is a GraphQL server on top of Ergo Platform's explorer database schema.

## Instances

Public community/partner-maintained explorer instances with GraphQL support:

- [gql.ergoplatform.com](https://gql.ergoplatform.com)
- [graphql.erg.zelcore.io/](https://graphql.erg.zelcore.io/)

The [Official Explorer REST API](https://api.ergoplatform.com/api/v1/docs/) is also available for clients that use REST.

## Testnet Instances

- [gql-testnet.ergoplatform.com/](https://gql-testnet.ergoplatform.com/)

## Resources

- [Ergo GraphQL source](https://github.com/nautls/ergo-graphql)

## Examples

Send a JSON `POST` request with `Content-Type: application/json` to a GraphQL endpoint. Opening the URL without a query may return an error. Start with a read-only check of the server's network and indexed height.

```bash
curl --fail --show-error https://gql.ergoplatform.com \
  -H 'Content-Type: application/json' \
  --data '{"query":"{ state { height network } }"}'
```

For the [query examples](https://github.com/nautls/ergo-graphql/blob/6961174f81a49f243e34010a483c2100dffe7615/src/graphql/schema.graphql#L224-L236) below, replace the quoted example addresses, box IDs and token IDs with public values from the same network. Token quantities and nanoERG values are returned as decimal strings. Preserve integer precision when parsing them.

### Fetching Box Details with Assets

Query to fetch details about a particular box including its associated assets:

```graphql
query {
  boxes(boxId: "your_box_id") {
    boxId
    transactionId
    value
    address
    assets {
      tokenId
      amount
    }
  }
}
```

### Fetching Transactions for Specific Addresses

Query to fetch transactions associated with a list of addresses:

```graphql
query {
  transactions(addresses: ["address1", "address2"]) {
    transactionId
    inclusionHeight
    timestamp
  }
}
```

### Fetching Balance for a List of Addresses

Query to fetch the balance for a list of addresses:

```graphql
query {
  addresses(addresses: ["address1", "address2"]) {
    address
    balance {
      nanoErgs
      assets(tokenId: "your_token_id") {
        amount
        tokenId
      }
    }
  }
}
```

### Fetching Details of Specific Tokens

Query to fetch details of specific tokens:

```graphql
query {
  tokens(tokenIds: ["token_id1", "token_id2"]) {
    tokenId
    boxId
    name
    description
  }
}
```

### Fetching State of the Blockchain

Query to fetch the current state of the blockchain:

```graphql
query {
  state {
    blockId
    height
    boxGlobalIndex
    transactionGlobalIndex
    network
    difficulty
  }
}
```

### Transactions

Request a page of up to ten transactions. Use `skip` and `take` to paginate.

```graphql
query {
  transactions(take: 10) {
    transactionId
    size
    inclusionHeight
    timestamp
    inputs {
      boxId
      transactionId
    }
    outputs {
      boxId
      value
    }
  }
}
```

### Advanced Query Example 1

Filter on the creation height declared by a box. The [schema](https://github.com/nautls/ergo-graphql/blob/6961174f81a49f243e34010a483c2100dffe7615/src/graphql/schema.graphql#L224-L235) defaults to `settlement`, the inclusion height. Specify `heightType: creation` to use `creationHeight` instead.

```graphql
query {
  boxes(
    boxId: "a49076f75e8446fec018d5d32cddf6e05575ef1273232e680f4cd5d716f4e78b"
    heightType: creation
    minHeight: 453049
    maxHeight: 453049
  ) {
    boxId
    creationHeight
    settlementHeight
    value
    address
  }
}
```

The [SigUSD issuance box](https://api.ergoplatform.com/api/v1/boxes/a49076f75e8446fec018d5d32cddf6e05575ef1273232e680f4cd5d716f4e78b) on mainnet declares creation height 453,049 and settled at 453,051. The same range with `heightType: settlement` therefore returns no match.

### Advanced Query Example 2

Request up to five transactions with their output boxes and token amounts.

```graphql
query {
  transactions(take: 5) {
    transactionId
    timestamp
    outputs {
      boxId
      value
      assets {
        tokenId
        amount
      }
    }
  }
}
```

### Mutation Example

The [mutation schema](https://github.com/nautls/ergo-graphql/blob/6961174f81a49f243e34010a483c2100dffe7615/src/graphql/schema.graphql#L219-L222) distinguishes checking a signed transaction from submitting it. To check a transaction without broadcasting, supply a complete [`SignedTransaction`](https://github.com/nautls/ergo-graphql/blob/6961174f81a49f243e34010a483c2100dffe7615/src/graphql/schema.graphql#L247-L259) as a GraphQL variable. Do this only on an endpoint you trust with the signed transaction. Anyone who receives a fully signed transaction may be able to broadcast it.

```graphql
mutation CheckPayment($tx: SignedTransaction!) {
  checkTransaction(signedTransaction: $tx)
}
```

The [node service](https://github.com/nautls/ergo-graphql/blob/6961174f81a49f243e34010a483c2100dffe7615/src/services/node-service.ts#L22-L28) sends `checkTransaction` to `/transactions/check`. Its separate `submitTransaction(signedTransaction: $tx)` operation requests broadcast. A successful check cannot guarantee that the inputs will remain available until inclusion. Verify the network, recipients, change, tokens and fee in your wallet before signing, then [track the transaction](transaction-lifecycle.md#42-monitor).
