# Gaming on Ergo

## Overview

See the [project directory](project-directory.md) for the status of each game. Some entries below describe historical projects.

## Recent updates

- [NFT Races](nft-races.md) reached Alpha Phase 1 feature-complete after 150+ on-chain test transactions, with fatigue, training, treatment, delegation, and race lifecycle mechanics expanded. Source code is available in the [nft-races repository](https://github.com/cannonQ/nft-races/tree/main).
- [ERGatchi](https://ergatchi.degens.world) opened as a Degens.World mini-game experiment with demo mode and wallet-connected play.
- [Game of Prompts](game-of-prompts.md) finalized its on-chain/off-chain contracts and UI, with mock competitions available in dev mode.
- [Orbis](degens-world.md) opened for testing under the Degens.World umbrella.
- [CyberVerse Viewer](https://cyberverse-viewer.vercel.app/) added historical/current info and images for 12 collections covering 18,923 NFT/FT.

//// note | Metaverse Projects
/// details | Cyberverse
     {type: success, open: true}
[Cyberverse](cyberverse.md) is an open-world, pixel-based game filled with various opportunities to socialize with others and earn while doing so. Their vision is to have an open world pixel game, fit with blockchain integration to allow for unique player experiences using Ergo Blockchain.
///
/// details | SigmaValley (Inactive)
     {type: warning, open: false}
[SigmaValley](sigmavalley.md) was a virtual map of the Ergo ecosystem with plots for participants and projects.
///
////

//// note | NFT-Based Games
/// details | BlitzTCG
     {type: success, open: true}
[BlitzTCG](blitz.md) aims to revolutionize traditional TCG (*Trading Card Game*) gameplay.
///
/// details | DigiGoats (Historical)
     {type: note, open: false}
[DigiGoats](digigoats.md) was a game from the Screaming ERGoat Wine Club in which players fed, trained and battled their Ergoats.
///
/// details | Project Tesseract (Historical)
     {type: note, open: false}
[Project Tesseract](project-tesseract.md) proposed a game for collecting and battling NFT monsters.
///
/// details | Monster Pub Brawl (Paused)
     {type: warning, open: false}
[Monster Pub Brawl](monsterpub.md), Alcohol is an exceptionally rare resource capable of enhancing the monsters who use them with untold power. The raw materials to produce it are found in extremely hostile territories, and only the most skilled of alchemists are able to distill these materials into a potable concoction.
///
////

//// note | Monetary-based Games
/// details | Grand Gambit
     {type: success, open: true}
[Grand Gambit](grand-gambit.md), is the pioneering casino on Ergo. It offers a variety of games that can be played using ERG and several other tokens. The platform is compatible with both desktop and mobile devices, although currently only Android is supported.

///
/// details | Blobstopia (Inactive)
     {type: warning, open: false}
[Blobstopia](blobstopia.md) used smart contracts to represent fighters and settle bets between players.
///
/// details | NightOwl (Inactive)
     {type: warning, open: false}
[Night Owl](nightowl.md), the first decentralized casino built on the Ergo blockchain. Night Owl aims to bring the long overdue qualities of transparency, voice, and true privacy to casino gaming to provide the ideal platform on which users can build and play their favorite games. Night Owl makes use of USD-backed tokens to provide a stable platform on which to play and stake, so as to negate volatility in bets and returns.
///
////

## Developer Resources

- The [ergo-rng dice example](https://github.com/twobitEDD/ergo-rng/blob/94e43ff19e37d48842113a878da92b778d52f1bb/examples/dice-node/dice.ts) requests two rolls with a client seed. It calls `verifyDraw` with anchors supplied by the service and prints the checks that still need independent verification.
- [ObolFlip](https://github.com/ObolFlip) client can be used for taking bets on a flip or for managing flips and earning revenue, depending on what's legal in your location. You can even deploy it on a server and let other users do bets, earning extra revenue for withdrawals.
- [Hypo10use](https://github.com/hypo10use/quid-games) an example project built as part of Ergo Hack 2 and Ergo Hack 3
