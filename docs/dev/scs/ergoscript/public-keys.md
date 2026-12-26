# Public Key Scripts in ErgoScript

In ErgoScript, `proveDlog(ecPoint)` constructs a `SigmaProp`. To spend a box guarded by this proposition, a spender must provide a valid proof for that public key.

The [group element serializer](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/core/shared/src/main/scala/sigma/serialization/GroupElementSerializer.scala#L7-L17) uses a 33-byte compressed secp256k1 public key. Preserve its first byte (`02` or `03`).

!!! warning "Public example key"
    The secret for the example below is public. Anyone who knows it can spend funds locked to this key. Never send assets to this address or use this key for a wallet.

The example encodes an explicit script as a [P2S address](address_types.md). For the standard P2PK layout, see [P2PK serialization](sigmaboolean.md#serializing-sigmaboolean-from-a-p2pk-address).

1. First, obtain the Elliptic Curve (EC) point that corresponds to the public key. For this example, we'll use [the same one as Bitcoin](https://en.bitcoin.it/wiki/Technical_background_of_version_1_Bitcoin_addresses).
    1. The corresponding EC point, hex-encoded, is `0250863ad64a87ae8a2fe83c1af1a8403cb53f53e486d8511dad8a04887e5b2352`.
    2. Convert the EC point from hex to Base64, which gives `AlCGOtZKh66KL+g8GvGoQDy1P1PkhthRHa2KBIh+WyNS`.

2. Then, create the corresponding script `proveDlog(decodePoint(fromBase64("AlCGOtZKh66KL+g8GvGoQDy1P1PkhthRHa2KBIh+WyNS")))`.

3. The [P2S compilation example](https://wallet.plutomonkey.com/p2s/?source=cHJvdmVEbG9nKGRlY29kZVBvaW50KGZyb21CYXNlNjQoIkFsQ0dPdFpLaDY2S0wrZzhHdkdvUUR5MVAxUGtodGhSSGEyS0JJaCtXeU5TIikpKQ==) shows the address `LQ7iQ4egnCPsZZy5QKsXmaypCRuMxPNtdyGE95fYWCLze8C2hMMwDcAgPNeV8s`.

For a historical example, see transaction [dfca9eaa745c79dafbed43b73379fb0008608119080954c337a4022a2a5070a3](https://explorer.ergoplatform.com/en/transactions/dfca9eaa745c79dafbed43b73379fb0008608119080954c337a4022a2a5070a3).
