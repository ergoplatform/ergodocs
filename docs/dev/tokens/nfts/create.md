# Creating an NFT

/// details | How do I mint a NFT?
    {type: tip, open: true}
This [illustrated guide](https://old.ergoplatform.com/en/blog/2022-03-08-how-to-minting-a-non-fungible-token-nft-on-the-ergo-blockchain/) shows the original [Ergo Auction House](ergo-auctions.md) minting flow. If the hosted interface is unavailable, see the [programmatic examples](nft-examples.md).
///

## Creating an NFT programmatically

See [this page](nft-examples.md) for some simple examples that demonstrate how to programmatically mint a NFT on the Ergo Blockchain.

## Standard

The standard for artwork issuance on Ergo is [EIP-0024: Artwork Contract](eip24.md). This standard outlines the process of issuing NFTs, including the two different design versions, [V1 and V2](v1v2.md), and the importance of artist identity. V2 offers more flexibility and features, such as handling multiple royalty recipients, detailed artwork traits, and additional information.

## Resources

### Minting your NFT online

- [Lilium](lilium.md) is a tool for artists to mint and sell their collections.

### Developer Resources

- [ergpy](https://github.com/mgpai22/ergpy) has bulk-minting (with royalties!)
- [ergo-nft-bulk-minter](https://github.com/mgpai22/ergo-nft-bulk-minter)
