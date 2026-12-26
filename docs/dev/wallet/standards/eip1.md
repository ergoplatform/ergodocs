---
tags:
  - EIP
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/api/openapi.yaml
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/master/eip-0001.md
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
---

# EIP-0001: UTXO-Set Scanning Wallet API

Motivation
----------

[EIP-1](https://github.com/ergoplatform/eips/blob/master/eip-0001.md) introduced scans so applications could track boxes beyond the wallet's own payment and mining scripts. The proposal and the early implementation use some historical route names. For calls against a v6.0.8 node, use the [scanner routes](scanner-ops.md#core-routes).

Each scan has a given scan ID, and each box found that matches said scan is tracked by the wallet and thus is associated with the scan ID. Among possible scans, there are some pre-defined scans
implemented by the node wallet, to track wallet's public keys and also mining rewards. Other scans are not directly implemented inside of
the wallet but can be added by a user or an external application.

Specification: Scanning
-----------------------

Register a scan with `POST /scan/register`. It applies to new boxes as the wallet processes them. To review earlier blocks, read the [rescan precautions](scanner-ops.md#operator-notes) first.

A tracking rule combines [predicates](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/scanning/ScanningPredicateJsonCodecs.scala). In the JSON request, `contains` and `equals` default to R1, the script register, when `register` is omitted.

* `CONTAINS(register, value)` looks for a byte sequence in a register.
* `EQUALS(register, value)` tests for an exact match.
* `CONTAINS_ASSET(assetId)` checks for a token ID.
* `AND(predicate1, predicate2, ..., predicateN)` requires every child predicate to match.
* `OR(predicate1, predicate2, ..., predicateN)` requires at least one match.

Encode `value` as a serialized Sigma value in hex. For `assetId`, use the raw 32-byte token ID encoded as 64 hex characters.

The following is an example of a predicate which states that the registered scan will search for boxes that contain a
given asset and also the provided bytes in R1 (*"0e24..."* in the example is a byte array which contains a script
represented in ErgoTree form).

```haskell
AND(
    CONTAINS_ASSET("bc01de24311298068c07857d3860625abf3277997e2a2b8ff8ea91dda28d47a5"),
    CONTAINS("0e240008cd029f2230dbe53f6b84d8a884a3407c3dffe43daf8037445441be7cdcd261feeaa4")
   )
```

Send the same rule as JSON with a scan name of at most [255 UTF-8 bytes](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/scanning/Scan.scala#L30-L34).

```json
{
    "scanName": "Asset and script tracker",
    "trackingRule" : {
        "predicate": "and",
        "args":[
            {"predicate": "contains", "value": "0e240008cd029f2230dbe53f6b84d8a884a3407c3dffe43daf8037445441be7cdcd261feeaa4"},
            {"predicate": "containsAsset", "assetId": "bc01de24311298068c07857d3860625abf3277997e2a2b8ff8ea91dda28d47a5"}
        ]
    }
}
```

A successful registration returns a scan ID, for example `{"scanId":11}`. Store the ID returned by your node. `GET /scan/listAll` lists registered scans. `POST /scan/deregister` takes a JSON object with the `scanId` to remove.

Specification: Interaction With the Wallet
------------------------------------------

The external scan tracks matching boxes. `walletInteraction` controls whether those boxes can also enter the wallet's payment scan. In v6.0.8, the [registration defaults](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/scanning/Scan.scala#L89-L101) are `"shared"` and `removeOffchain: true`.

* **off** keeps a match in the external scan alone when no other matching scan requests wallet interaction.
* **shared** also includes the box in the payment scan if its script matches a tracked wallet payment script.
* **forced** can add a box to the payment scan even when its script is outside the wallet's usual scripts. Tracking a box does not give the wallet permission to spend it.

The following rule illustrates `forced`. Use it only when the additional wallet tracking is intentional.

```json
{
    "scanName": "Script tracker",
    "trackingRule" : {
        "predicate": "contains",
        "value": "0e240008cd029f2230dbe53f6b84d8a884a3407c3dffe43daf8037445441be7cdcd261feeaa4"
    },
    "walletInteraction": "forced"
}
```

Specification: Adding Boxes Externally
--------------------------------------

An application can supply a known box to [`POST /scan/addBox`](openapi.md#addbox) with `scanIds` and `box`. The response is the ID of that box. Verify the box against the chain before adding it.

Specification: Removing False Positive Boxes
--------------------------------------------

To remove a box from a scan in v6.0.8, call [`POST /scan/stopTracking`](scanner-ops.md#core-routes) with `scanId` and `boxId` in the JSON body.

Specification: Reading Boxes
-----------------------------

Use `GET /scan/unspentBoxes/{scanId}` for available boxes and `GET /scan/spentBoxes/{scanId}` for spent boxes. Both return pages of results.

Specification: List Of All Proposed Endpoints
-----------------------------

These are the historical names from the proposal. See [Scanner Operations](scanner-ops.md) for current routes.

* POST: `/scan/register` - Registers/begins tracking a scan based on a provided predicate
* POST: `/scan/deregister` - Stops tracking a given scan based on the ID provided
* POST: `/scan/addBox` - Manually add box
* POST: `/scan/stopTracking` - To inform the wallet that a box does not belong to a given scan
* GET: `/scan/listAll` - Returns all the registered scans
* GET: `/scan/boxes/{scanId}` - List all boxes that have ever been tracked by the scan
* GET: `/scan/boxesUnspent/{scanId}` - List all boxes that have been tracked by the scan and are still unspent/part of the UTXO set

Specification: List Of Implemented Endpoints
--------------------------------------------

EIP-1 lists the following early implementation, including the v3.3.0 route names.

* POST: `/scan/register` - 3.3.0
* POST: `/scan/deregister` - 3.3.0
* POST: `/scan/addBox`
* POST: `/scan/stopTracking` - 3.3.0
* GET: `/scan/listAll` - 3.3.0
* GET: `/scan/boxesUnspent/{scanId}` - 3.3.0

Objects and endpoints description can be found in [openapi.yaml file in Ergo protocol reference client repository](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/api/openapi.yaml).

For lookups outside the wallet's scans, the [indexed node API](indexed-node.md) also supports unspent box queries.

Specification: Predefined Scans
----------------------------------------

The node [reserves scan IDs](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-wallet/src/main/scala/org/ergoplatform/wallet/Constants.scala#L6-L16) below 11. Mining rewards use 9 and wallet payments use 10. User scans start at 11.

Matching an external scan does not always exclude a box from the payment scan. The [wallet scan logic](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/WalletScanLogic.scala#L190-L250) checks the matching scans' interaction settings and compares scripts with the wallet's tracked scripts.

UTXO-Set Scanning dApp Examples
--------------------

Below example scenarios for dApp use cases are presented.

* *Crowdfunding*

The simplest crowdfunding script is provided in Section 2.3 of [ErgoScript Whitepaper](https://old.ergoplatform.com/docs/ErgoScript.pdf).

There are two roles in the script, a user and a project. For a user, scanning pledge boxes of self would be
just `EQUALS(script)`, where `script` are the bytes of a script from the Whitepaper that embeds both the backer and
project public keys. The user can withdraw the pledge box if it is still unspent after the crowdfunding deadline.
However, a user may be interested to know the state of the campaign at a given moment. The project also needs to collect all of the pledge boxes.
For this, the simplest option is to use `CONTAINS(projectPubKey)` predicate
, however if the project is using its key for other purposes than the crowdfunding, then the filter will
give false-positives. To reduce false positives count, instead of the public key, a larger part of the script which
contains *projectPubKey* but does not contain *backerPubKey* could be used within `CONTAINS()`.

* *Mixing*

For mixing scripts, see Section 3.3.1 of
[Advanced ErgoScript Tutorial](https://old.ergoplatform.com/docs/AdvancedErgoScriptTutorial.pdf). To find her half-mix coin
in the mixing application, Alice can simply watch for her public key. Then she is watching for this box, and once the
box is spent, she figures out the outputs of the spending transaction and adds her output manually to the wallet. Bob can
on his side can track a large enough part of the half-mix script not including Alice's pubkey u.

* *LETS*

We consider a trusted LETS as described [here](trustless-lets.md)

Management contract uses a singleton token, as does the exchange contract as well. Thus for both the managers
and the user, boxes can be tracked via `CONTAINS_ASSET()` filter.
