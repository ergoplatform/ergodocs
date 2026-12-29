# ErgoTipper

[ErgoTipper](https://luivatra.github.io/ergotipper/) lets people send ERG and supported Ergo tokens to each other on Discord and other chat platforms. Luivatra operates the service. The bot stores an encrypted copy of the tip wallet’s seed phrase so it can sign transactions on your behalf.

/// admonition | Keep the tip wallet separate
    type: warning

Never send an existing wallet’s recovery phrase, private keys or passwords in a message, a bot command or a support request. Use a separate tip wallet and keep only the amount you intend to tip in it.
///

## Supported Platforms

The [operator’s documentation](https://luivatra.github.io/ergotipper/privacy) describes a Discord bot that uses slash commands. Older Telegram and Twitter instructions used direct messages. Check current support with the operator before relying on either platform.

## Getting Started

### Discord

1. In a Discord server that has installed ErgoTipper, open the slash command picker and check which bot provides the commands.
2. Use `/start` to create a tip wallet. Receiving your first tip can also create one.
3. Use the commands shown by the bot to check your address and balance. Check the recipient, token and amount before sending a tip.

### Reddit

Reddit [retired private messages](https://support.reddithelp.com/hc/en-us/articles/40018943136660-Changelog-August-7-2025) in 2025. Older ErgoTipper instructions relied on that inbox. The compose form now sends a chat, so those instructions cannot confirm that the bot will receive your request.

## Adding a token

Check the [supported token list](https://github.com/Luivatra/ergotipper-tokens#supported-token-list) before submitting a pull request. Include the token ID, name and decimal places. Use a name without spaces and put NFTs in the separate NFT list.

## Privacy and account deletion

The [operator’s privacy policy](https://luivatra.github.io/ergotipper/privacy) explains what the bot stores and how to request deletion. Move any remaining funds out before requesting deletion. Deleting the bot account cannot remove transactions from the public blockchain.
