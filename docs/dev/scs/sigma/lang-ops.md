# Language Operations

## Opcodes

An ErgoTree expression can contain constants and operations. To decode an expression, first identify the format at the current position. The [value reader](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/serialization/ValueSerializer.scala#L397-L410) treats a leading byte up to `LastConstantCode` as the start of a constant. For operations it looks up the byte in the serializer registry. The first byte of a whole ErgoTree is its header.

[Ergo node 6.0.9](https://github.com/ergoplatform/ergo/blob/v6.0.9/build.sbt#L46-L51) uses Sigma-State 6.0.10 by default. In that version [`LastConstantCode` is 112](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/ast/TypeCodes.scala#L10-L33). The [opcode definitions](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/serialization/OpCodes.scala) add a shift to that base. For example, `LtCode` uses a shift of 31, so its byte is `112 + 31 = 143` (`0x8f`).

The table gives selected *unsigned* byte values. For the operands that follow each opcode, consult the [registered serializers](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/serialization/ValueSerializer.scala) and the [serialization guide](serialization.md).

| Interpreter constant | Decimal | Hex |
| --- | ---: | --- |
| `TaggedVariableCode` | 113 | `0x71` |
| `ValUseCode` | 114 | `0x72` |
| `ConstantPlaceholderCode` | 115 | `0x73` |
| `SubstConstantsCode` | 116 | `0x74` |
| `LongToByteArrayCode` | 122 | `0x7a` |
| `ByteArrayToBigIntCode` | 123 | `0x7b` |
| `ByteArrayToLongCode` | 124 | `0x7c` |
| `DowncastCode` | 125 | `0x7d` |
| `UpcastCode` | 126 | `0x7e` |
| `TrueCode` | 127 | `0x7f` |
| `FalseCode` | 128 | `0x80` |
| `GroupGeneratorCode` | 130 | `0x82` |
| `ConcreteCollectionCode` | 131 | `0x83` |
| `TupleCode` | 134 | `0x86` |
| `SelectFieldCode` | 140 | `0x8c` |
| `LtCode` | 143 | `0x8f` |
| `LeCode` | 144 | `0x90` |
| `GtCode` | 145 | `0x91` |
| `GeCode` | 146 | `0x92` |
| `EqCode` | 147 | `0x93` |
| `NeqCode` | 148 | `0x94` |
| `IfCode` | 149 | `0x95` |
| `AndCode` | 150 | `0x96` |
| `OrCode` | 151 | `0x97` |
| `AtLeastCode` | 152 | `0x98` |
| `MinusCode` | 153 | `0x99` |
| `PlusCode` | 154 | `0x9a` |
| `XorCode` | 155 | `0x9b` |
| `MultiplyCode` | 156 | `0x9c` |
| `DivisionCode` | 157 | `0x9d` |
| `ModuloCode` | 158 | `0x9e` |
| `MinCode` | 161 | `0xa1` |
| `MaxCode` | 162 | `0xa2` |
| `HeightCode` | 163 | `0xa3` |
| `InputsCode` | 164 | `0xa4` |
| `OutputsCode` | 165 | `0xa5` |
| `LastBlockUtxoRootHashCode` | 166 | `0xa6` |
| `SelfCode` | 167 | `0xa7` |
| `MinerPubkeyCode` | 172 | `0xac` |
| `MapCollectionCode` | 173 | `0xad` |
| `ExistsCode` | 174 | `0xae` |
| `ForAllCode` | 175 | `0xaf` |
| `FoldCode` | 176 | `0xb0` |
| `SizeOfCode` | 177 | `0xb1` |
| `ByIndexCode` | 178 | `0xb2` |
| `AppendCode` | 179 | `0xb3` |
| `SliceCode` | 180 | `0xb4` |
| `FilterCode` | 181 | `0xb5` |
| `ExtractAmountCode` | 193 | `0xc1` |
| `ExtractScriptBytesCode` | 194 | `0xc2` |
| `ExtractBytesCode` | 195 | `0xc3` |
| `ExtractBytesWithNoRefCode` | 196 | `0xc4` |
| `ExtractIdCode` | 197 | `0xc5` |
| `ExtractRegisterAs` | 198 | `0xc6` |
| `ExtractCreationInfoCode` | 199 | `0xc7` |
| `ProveDlogCode` | 205 | `0xcd` |
| `ProveDiffieHellmanTupleCode` | 206 | `0xce` |
| `GetVarCode` | 227 | `0xe3` |
| `SigmaAndCode` | 234 | `0xea` |
| `SigmaOrCode` | 235 | `0xeb` |

The [SigmaBoolean serializer](sigmaboolean.md#exploring-sigmaboolean-structure) has its own set of node codes. In particular, the bytes for a proposition tree and for an expression that constructs a proposition can differ.

## UnknownByteArray

A byte collection has type `Coll[Byte]` in ErgoScript. The interpreter calls this [`SByteArray`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/ast/SType.scala#L830-L843). A [byte array constant](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/ast/values.scala#L638-L650) carries a type and data. It has no separate `UnknownByteArray` opcode.

## TaggedVariable

[`TaggedVariable` is deprecated](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/ast/values.scala#L449-L475). Version 6.0.10 [retains its serializer](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/serialization/ValueSerializer.scala#L94-L98) for code `0x71`. For new expressions, distinguish local value references (`ValUse`) from reads of a context extension variable (`GetVar`).

## SGroupElement

[`SGroupElement`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/ast/SType.scala#L608-L613) is the interpreter type for an ErgoScript `GroupElement`. See how a [P2PK script](sigmaboolean.md#serializing-sigmaboolean-from-a-p2pk-address) uses a compressed public key.

## Blockchain related objects

### BoxLeafConstant

The [`BoxConstant` constructor](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/ast/values.scala#L555-L557) creates a constant with type `SBox`. To access the box being spent in an ErgoScript expression, use `SELF`.

### SAvlTree (AvlTreeData)

The interpreter represents the ErgoScript `AvlTree` type as [`SAvlTree`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/ast/SType.scala#L913-L918). [`AvlTreeData`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/core/shared/src/main/scala/sigma/data/AvlTreeData.scala#L40-L54) includes a digest, flags for allowed operations, the key length and an optional fixed value length.

## Height

[`HEIGHT`](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/data/shared/src/main/scala/sigma/ast/values.scala#L1477-L1488) reads the current height from the evaluation context as an `Int`. The expression serializes to `0xa3`. The actual height comes from the context during evaluation.
