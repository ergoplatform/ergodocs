import assert from "node:assert/strict";
import { serializeTransaction, deserializeTransaction, serializeBox } from "@fleet-sdk/serializer";

// Synthetic bytes only. No wallet, chain access or submission.
const assets = Array.from({ length: 129 }, (_, i) => ({
  tokenId: (i + 1).toString(16).padStart(64, "0"), amount: 1n
}));
// Version 1 ErgoTree for sigmaProp(true), used only for the serialization round trip.
const outputs = [assets.slice(0, 65), assets.slice(65)].map(tokens => ({
  value: 1_000_000n, creationHeight: 100, ergoTree: "1906010101d17300",
  assets: tokens, additionalRegisters: {}
}));
const tx = { inputs: [{ boxId: "ff".repeat(32), extension: {} }], dataInputs: [], outputs };
const bytes = Buffer.from(serializeTransaction(tx).toBytes());
const decoded = deserializeTransaction(bytes);
assert.deepEqual(decoded.outputs.map(out => out.assets), outputs.map(out => out.assets));
const sizes = decoded.outputs.map(out => serializeBox(out).toBytes().length);
assert.ok(sizes.every(size => size <= 4096));
// One input count + box ID + empty proof, extension and data input list.
const start = 1 + 32 + 3;
console.log(JSON.stringify({
  count: bytes.subarray(start, start + 2).toString("hex"),
  // The last index precedes amount 1 and the empty register list.
  index: bytes.subarray(-4, -2).toString("hex")
}));
