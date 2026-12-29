---
tags:
  - On-Chain NFTs
  - NFTs
  - On-Chain
---


# On-chain NFTs

A picture NFT can point to an image or carry the image itself. In both cases, inspect the **issuance box**. Later transfers can move the token without copying that box's registers.

## On-chain NFTs: Technical Aspects

[EIP-4](eip4.md#ergo-asset-types) describes R9 as an optional UTF-8 link for picture artwork. A [data URI](https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Schemes/data) puts the content inside the link. A wallet must support that URI format to display it.

**Steps to create an on-chain SVG**

1. Simplify the SVG and make it self-contained. A reference to an external image still requires that image to be available.
2. Encode the SVG as a data URI with the correct media type. Count the encoded bytes, including the prefix and any escaping or base64 expansion.
3. Build the issuance output. Store the URI's UTF-8 bytes as `Coll[Byte]` in R9 and populate the earlier [registers](registers.md) in order.
4. Serialize the complete box. Its [4,096-byte limit](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/data/SigmaConstants.scala#L24-L45) includes the script, token entries, metadata and transaction references. There is no fixed 3.5 KB allowance for artwork.
5. Check the [minimum box value](min-fee.md#minimum-values) and review the [minting transaction](nft-examples.md) before signing.

### Examples of On-chain Collections

**Vector Minimalism** collection:

- [Landscape #06. View from the train window](https://ergotokens.org/#/?token=62e9e8fc25e148a35e4bb99d70b810a897e78a7fd26adda0e8335a2ad17ef58c)
- [Landscape #08. Flight over the desert](https://ergotokens.org/#/?token=cf3f157c32c22749742fb0acc85aa07e6640b61290b26a89efd9e40f5070a938)
- [Monument #11. Moai](https://ergotokens.org/#/?token=1d7430bacd2a0b1d83366cfad766a8dfb221c2de80ee95ab271a29bfdf7fc0a0)
- [Monument #02. Spring Temple Buddha](https://ergotokens.org/#/?token=d935e4fa226bbd89dfc37e45f5a6bbcdee259f1368210aca61f1b6183e01c408)
- ![VectorMinimalism](https://github.com/ergoplatform/ergodocs/assets/99899807/10efaf86-a7ba-46ec-a620-db9a4f59a29a)

**Tokenart** collection uses SVG as a container for **ASCII art**:

- [Tokenart Cat #2](https://ergotokens.org/#/?token=14435234f5fdf1bfc0f98c2186512db292266bf4ac8d0c74f6ad056dcfaf36d1)  
- [Tokenart Shark #2](https://ergotokens.org/#/?token=723f7eb846895bd0294619300488eb1974e6827e27d1624289019b42ec7252a3)
- The SVG contains pure text:

- ![svgASCII](https://github.com/ergoplatform/ergodocs/assets/99899807/02b1142b-a25d-4cc4-8092-c6026baa046c)

## A Brief History

During the spring and summer of 2021, there were several on-chain projects on Cardano. For instance, the [on-chain interactive NFT](https://pool.pm/6c4fd3073bca09e62e85463e3380546e49d0344e7996c4d1b4cd0bd3.SHDEMO6) stored an entire [HTML page with JS in its metadata](https://adastat.net/transactions/f685d279cfce4eedea32488c60331ea8d0e0b2f3015c6825959dc6c7f6f023fb). However, if we delve deeper into history, we find that the pioneers were the team from Larva Labs with their [autoglyphs](https://www.larvalabs.com/autoglyphs) project, which was an ETH smart contract dated April 2019.

For comparison, this [Hardhat and JavaScript tutorial](https://www.youtube.com/watch?v=9oERTH9Bkw0) covers on-chain NFT metadata in an Ethereum development environment. Ergo uses box registers.

An [early example](https://ergotokens.org/#/?token=2994d36afcfaf29bb2cfbdcc5280bdd117852ef14044bf9c01b87a83dba8b2c6) stores a PNG data URI in R9. Its [issuance box](https://api.ergoplatform.com/api/v1/boxes/349b41004f628c2c492f8f2ace52e00ddb19a7084112f9741ec20f6f30281bcc) records creation height 556,786.

## The Technical Aspects of Regular Ergo NFTs

Let's consider an NFT with the ID

[**47394b9319353dee45621c5a8d1ffb00cc21c946913f148df5fa4f721fefa8d0**](https://ergotokens.org/#/?token=47394b9319353dee45621c5a8d1ffb00cc21c946913f148df5fa4f721fefa8d0). The original [Ergo Auction House](ergo-auctions.md) listing used the auction ID `f5c660c3b9b4c2c17b98c094126134d3aacca977efe036dd41ab34b43fcfad71`.

The [issuance box](https://api.ergoplatform.com/api/v1/boxes/2bd30b37c8491715b7ebab9004ffd76217143abd2651084793be45c2f49ab99f) contains the name in R4, the description in R5 and an external image URL in R9.

- **NFT minting transaction** on Ergo explorer: [Tx](https://explorer.ergoplatform.com/en/transactions/153051163bdaeae8ff31dab0ea15e48bfe97b2f60e57fe30de08d9e102389df9)

- **NFT name** stored in register `R4`:
![NFT_R4](https://github.com/ergoplatform/ergodocs/assets/99899807/ad99a442-6569-4f66-b3e2-3c0279bc28ec)

- **NFT description** stored in register `R5`:
![NFT_R5](https://github.com/ergoplatform/ergodocs/assets/99899807/59e3428b-2ed5-45dc-aca3-29c77dbd3a05)

- **NFT image URL** stored in register `R9`:
![NFT_R9](https://github.com/ergoplatform/ergodocs/assets/99899807/5f5838ca-ae99-43eb-aab4-d2d774c3ff83)

### Reading the register bytes

The [serialized byte collection](eip4.md#ergo-tokens-standard) starts with the type byte `0e` and a variable-length byte count. Decode only the payload as UTF-8 for a text register. For example, `0e05746f6b656e` in the first box's R4 has a five-byte payload, `746f6b656e`, which reads `token`.

| Issuance box | R9 prefix in hex | Payload bytes | Payload starts with |
| --- | --- | ---: | --- |
| [Embedded PNG](https://api.ergoplatform.com/api/v1/boxes/349b41004f628c2c492f8f2ace52e00ddb19a7084112f9741ec20f6f30281bcc) | `0ede02` | 350 | `data:image/png;base64,` |
| [External image](https://api.ergoplatform.com/api/v1/boxes/2bd30b37c8491715b7ebab9004ffd76217143abd2651084793be45c2f49ab99f) | `0e30` | 48 | `https://` |

The embedded example stores the image data in the transaction. The external example stores a locator. If its host stops serving the file, the URL alone cannot recover the image.
