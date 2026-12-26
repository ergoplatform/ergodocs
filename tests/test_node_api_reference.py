import json
from pathlib import Path
import re
import textwrap
import unittest

import yaml


class NodeApiReferenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "docs" / "node" / "swagger"
        cls.indexed = (root.parent / "indexed-node.md").read_text(encoding="utf-8")
        cls.scans = (root.parents[1] / "dev/wallet/standards/eip1.md").read_text(encoding="utf-8")
        cls.schema = yaml.safe_load((root / "openapi.yaml").read_text(encoding="utf-8"))
        cls.reference = (root / "openapi.md").read_text(encoding="utf-8")
        cls.sections = {
            section.partition("\n")[0].strip(): section
            for section in re.split(r"^### ", cls.reference, flags=re.MULTILINE)[1:]
        }

    def test_local_references_resolve_without_ignored_fields(self):
        def check(value):
            if isinstance(value, list):
                for item in value:
                    check(item)
            elif isinstance(value, dict):
                if "$ref" in value:
                    ref = value["$ref"]
                    self.assertEqual(set(value), {"$ref"}, ref)
                    self.assertTrue(ref.startswith("#/"), ref)
                    target = self.schema
                    for part in ref[2:].split("/"):
                        key = part.replace("~1", "/").replace("~0", "~")
                        self.assertIn(key, target, ref)
                        target = target[key]
                for item in value.values():
                    check(item)

        check(self.schema)

    def test_request_samples_match_their_operation(self):
        for route, path in self.schema["paths"].items():
            for method, operation in path.items():
                if not isinstance(operation, dict) or "operationId" not in operation:
                    continue
                with self.subTest(method=method, route=route):
                    section = self.sections[operation["operationId"]]
                    samples, marker, rest = section.partition(f"`{method.upper()} {route}`")
                    self.assertTrue(marker)
                    blocks = re.findall(
                        r'^=== "(\w+)"\n\n    ```\1\n(.*?)^    ```$',
                        samples,
                        re.MULTILINE | re.DOTALL,
                    )
                    self.assertCountEqual(
                        [language for language, _ in blocks],
                        ["shell", "http", "javascript", "ruby", "python", "php", "java", "go"],
                    )
                    # v5.0.15 uses withAuth on these prefixes and two individual routes.
                    protected = route.startswith(("/wallet/", "/node/", "/scan/")) or route in {
                        "/peers/connect", "/mining/candidateWithTxs"
                    }
                    self.assertEqual(operation.get("security", []), [{"ApiKeyAuth": []}] if protected else [])
                    self.assertEqual("<code>api_key</code>" in rest, protected)
                    self.assertEqual("This operation does not require authentication" in rest, not protected)
                    has_body = "requestBody" in operation
                    code = {language: textwrap.dedent(body) for language, body in blocks}
                    headline, _, raw_body = code["http"].partition("\n\n")
                    verb, target, protocol = headline.splitlines()[0].split()
                    self.assertEqual((verb, target.split("?")[0], protocol), (method.upper(), route, "HTTP/1.1"))
                    self.assertIn("Host: 127.0.0.1:9053", headline)
                    for language, snippet in code.items():
                        if language != "http":
                            self.assertIn(f"http://127.0.0.1:9053{target}", snippet, language)
                        self.assertEqual("api_key" in snippet, protected, language)
                        self.assertEqual("Content-Type" in snippet, has_body, language)
                    for language, body_marker in {
                        "shell": "--data-binary @request.json",
                        "http": "Content-Length:",
                        "javascript": "body: inputBody",
                        "ruby": "payload: request_body",
                        "python": "data=request_body",
                        "php": "'body' => $request_body",
                        "java": "ofByteArray(requestBody)",
                        "go": "bytes.NewReader(requestBody)",
                    }.items():
                        self.assertEqual(body_marker in code[language], has_body, language)
                    if not has_body:
                        self.assertFalse(raw_body)
                        continue
                    media = operation["requestBody"]["content"]["application/json"]
                    self.assertNotIn("description", media)
                    self.assertIn(f"Content-Length: {len(raw_body.rstrip().encode())}", headline)
                    js = re.search(r"const inputBody = `(.*?)`;", code["javascript"], re.DOTALL)
                    example = re.search(r"> Body parameter.*?```json\n(.*?)\n    ```", rest, re.DOTALL)
                    self.assertIsNotNone(js)
                    self.assertIsNotNone(example)
                    body = json.loads(raw_body)
                    self.assertEqual(body, json.loads(js[1]))
                    self.assertEqual(body, json.loads(example[1]))
                    if "example" in media["schema"]:
                        self.assertEqual(body, media["schema"]["example"])
                    if "example" in media:
                        self.assertEqual(body, media["example"])
                    if isinstance(body, str):
                        self.assertFalse(body.startswith('"'))

    def test_wallet_requests_require_the_reader_to_supply_addresses(self):
        for path in ("/wallet/updateChangeAddress", "/wallet/getPrivateKey", "/wallet/payment/send",
                     "/wallet/transaction/generate", "/wallet/transaction/generateUnsigned",
                     "/wallet/transaction/send"):
            with self.subTest(route=path):
                body = self.schema["paths"][path]["post"]["requestBody"]["content"]["application/json"]["example"]
                if path in ("/wallet/updateChangeAddress", "/wallet/getPrivateKey"):
                    self.assertEqual(body, {"address": "YOUR_WALLET_P2PK_ADDRESS"})
                else:
                    payments = body if isinstance(body, list) else body["requests"]
                    self.assertTrue(payments)
                    for payment in payments:
                        self.assertEqual(payment["address"], "VERIFIED_RECIPIENT_ADDRESS")

    def test_wallet_and_indexed_box_json_follow_the_node_codecs(self):
        schemas = self.schema["components"]["schemas"]
        wallet = schemas["WalletBox"]["properties"]
        for field in ("address", "inclusionHeight", "spendingHeight", "spendingTransaction"):
            self.assertTrue(wallet[field]["nullable"], field)
        indexed = schemas["IndexedErgoBox"]["allOf"][1]
        self.assertNotIn("spendingHeight", indexed["properties"])
        self.assertNotIn("spendingHeight", indexed["required"])
        self.assertTrue(indexed["properties"]["spentTransactionId"]["nullable"])
        for route in ("/wallet/getPrivateKey", "/wallet/updateChangeAddress"):
            operation = self.schema["paths"][route]["post"]
            body = operation["requestBody"]["content"]["application/json"]["schema"]
            self.assertEqual(body["$ref"], "#/components/schemas/AddressHolder")
            section = self.sections[operation["operationId"]]
            examples = re.findall(r"    ```json\n(.*?)^    ```", section, re.MULTILINE | re.DOTALL)
            self.assertIsInstance(json.loads(examples[0])["address"], str)
            if route == "/wallet/getPrivateKey":
                self.assertIsInstance(json.loads(examples[1]), str)

    def test_scan_examples_preserve_string_flags_and_register_values(self):
        schemas = self.schema["components"]["schemas"]
        request = schemas["ScanRequest"]["properties"]
        self.assertEqual(request["walletInteraction"]["default"], "shared")
        self.assertIs(request["removeOffchain"]["default"], True)
        for name in ("ScanRequest", "Scan"):
            scan = schemas[name]
            flags = scan["properties"]["walletInteraction"]["enum"]
            self.assertEqual(flags, ["off", "shared", "forced"])
            self.assertIn(scan["example"]["walletInteraction"], flags)
            self.assertRegex(scan["example"]["trackingRule"]["assetId"], r"^[a-f0-9]{64}$")
        for name in ("ContainsPredicate", "EqualsPredicate"):
            predicate = schemas[name]["allOf"][1]
            self.assertIn("value", predicate["required"])
            self.assertIn("value", predicate["properties"])

    def test_eip1_registration_uses_the_token_and_script_in_the_predicate(self):
        token = re.search(r'CONTAINS_ASSET\("([0-9a-f]{64})"\)', self.scans)
        script = re.search(r'CONTAINS\("([0-9a-f]+)"\)', self.scans)
        self.assertIsNotNone(token)
        self.assertIsNotNone(script)
        rule = json.loads(self.scans.split("```json", 1)[1].split("```", 1)[0])["trackingRule"]
        self.assertEqual(rule["predicate"], "and")
        self.assertIn({"predicate": "containsAsset", "assetId": token[1]}, rule["args"])
        self.assertIn({"predicate": "contains", "value": script[1]}, rule["args"])

    def test_scan_returns_the_box_id_and_uses_the_registered_scan(self):
        _, registration = self.response_example("/scan/register", "post")
        self.assertGreaterEqual(registration["scanId"], 11)
        body = self.sections["addBox"].split("> Body parameter", 1)[1]
        request = json.loads(body.split("```json", 1)[1].split("```", 1)[0])
        schema, result = self.response_example("/scan/addBox", "post")
        self.assertEqual(schema["$ref"], "#/components/schemas/TransactionBoxId")
        self.assertEqual(result, request["box"]["boxId"])
        self.assertNotEqual(result, request["box"]["transactionId"])
        self.assertIn(registration["scanId"], request["scanIds"])
        _, removed = self.response_example("/scan/stopTracking", "post")
        self.assertEqual(removed, {"scanId": registration["scanId"], "boxId": result})

    def test_complete_box_examples_match_the_verified_fixtures(self):
        # Synthetic IDs independently derived with Fleet 0.12.0 and the v6.0.8 node codec.
        _, output = self.response_example("/utxo/byId/{boxId}")
        _, collected = self.response_example("/wallet/boxes/collect", "post")
        change_source = collected["boxes"][0]
        self.assertEqual(output["boxId"], "a03f822eab50507834624a15786d0384c8c1f7fd369fa6b631f89df246117cf6")
        self.assertEqual(change_source["boxId"], "fe7833261b76ad330beaf2b0a9f7b461be920b96914bf729639cd499e2b56912")
        fixtures = {box["boxId"]: box for box in (output, change_source)}
        _, converted = self.response_example("/utils/ergoTreeToAddress", "post")
        address = converted["address"]

        def check_box(obj):
            if output.keys() <= obj.keys():
                self.assertEqual({key: obj[key] for key in output}, fixtures[obj["boxId"]])
                if "address" in obj:
                    self.assertEqual(obj["address"], address)
            elif "box" in obj and "address" in obj:
                self.assertEqual(obj["address"], address)
            return obj

        for sample in re.findall(r"^    ```json\n(.*?)^    ```", self.reference, re.M | re.S):
            json.loads(sample, object_hook=check_box)

    def test_p2pk_conversion_examples_round_trip(self):
        _, raw = self.response_example("/utils/addressToRaw/{address}")
        self.assertEqual(set(raw), {"raw"})
        self.assertRegex(raw["raw"], r"^0[23][0-9a-f]{64}$")
        _, tree = self.response_example("/script/addressToTree/{address}")
        self.assertEqual(tree, {"tree": "0008cd" + raw["raw"]})
        _, encoded = self.response_example("/script/addressToBytes/{address}")
        self.assertEqual(encoded, {"bytes": "0e24" + tree["tree"]})
        _, checked = self.response_example("/utils/address", "post")
        self.assertIs(checked["isValid"], True)
        self.assertNotIn("error", checked)
        for route, method in (
            ("/utils/rawToAddress/{pubkeyHex}", "get"),
            ("/utils/ergoTreeToAddress/{ergoTreeHex}", "get"),
            ("/utils/ergoTreeToAddress", "post"),
        ):
            with self.subTest(route=route):
                schema, converted = self.response_example(route, method)
                self.assertEqual(schema["$ref"], "#/components/schemas/AddressHolder")
                self.assertEqual(converted, {"address": checked["address"]})

    def test_wallet_balances_map_token_ids_to_amounts(self):
        schemas = self.schema["components"]["schemas"]
        assets = schemas["BalancesSnapshot"]["properties"]["assets"]
        self.assertEqual(assets["type"], "object")
        self.assertEqual(assets["additionalProperties"]["format"], "int64")
        self.assertEqual(schemas["ErgoTransactionOutput"]["properties"]["assets"]["type"], "array")
        for path in ("/wallet/balances", "/wallet/balances/withUnconfirmed"):
            with self.subTest(route=path):
                _, balances = self.response_example(path)
                self.assertIsInstance(balances["assets"], dict)
                self.assertTrue(balances["assets"])
                for token, amount in balances["assets"].items():
                    self.assertRegex(token, r"^[0-9a-f]{64}$")
                    self.assertIsInstance(amount, int)

    def test_emission_includes_the_requested_height(self):
        _, emission = self.response_example("/emission/at/{blockHeight}")
        fields = {"height", "minerReward", "totalCoinsIssued", "totalRemainCoins", "reemitted"}
        self.assertEqual(set(emission), fields)
        self.assertEqual(set(self.schema["components"]["schemas"]["EmissionInfo"]["required"]), fields)
        self.assertEqual(emission["height"], 1)

    def test_unique_operation_ids_match_the_reference_anchors(self):
        operations = [
            operation["operationId"]
            for path in self.schema["paths"].values()
            for operation in path.values()
            if isinstance(operation, dict) and "operationId" in operation
        ]
        anchors = re.findall(r'<a id="opId([^"]+)">', self.reference)
        self.assertTrue(operations)
        self.assertEqual(len(operations), len(set(operations)))
        self.assertCountEqual(anchors, operations)

    def test_indexed_route_table_agrees_with_examples(self):
        pattern = r"(GET|POST|PUT|PATCH|DELETE) (/blockchain/[\w/{}-]+)"
        table = set()
        examples = set()
        for line in self.indexed.splitlines():
            target = table if line.startswith("|") else examples
            target.update(re.findall(pattern, line))
        self.assertTrue(table)
        self.assertTrue(examples)
        example_routes = {route for _, route in examples}
        for method, route in table:
            if route in example_routes:
                self.assertIn((method, route), examples)

    def test_reference_has_one_request_per_http_operation(self):
        methods = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}
        fields = {"$ref", "summary", "description", "servers", "parameters"}
        requests = []
        for route, path in self.schema["paths"].items():
            for key, operation in path.items():
                if key in fields or key.startswith("x-"):
                    continue
                self.assertIn(key, methods, route)
                self.assertNotIn("content", operation, route)
                requests.append(f"{key.upper()} {route}")
        documented = re.findall(r"^`([A-Z]+ /[^`\n]+)`$", self.reference, re.MULTILINE)
        self.assertCountEqual(documented, requests)

    def test_multiline_javascript_request_bodies_are_valid_json_strings(self):
        bodies = re.findall(
            r"""^    const inputBody = (['"`])([\[{]\n.*?\n    [\]}])\1;$""",
            self.reference,
            re.MULTILINE | re.DOTALL,
        )
        self.assertTrue(bodies)
        for delimiter, body in bodies:
            self.assertEqual(delimiter, "`", "Multiline strings require template literals")
            self.assertIsInstance(json.loads(body), (dict, list))

    def response_example(self, route, method="get"):
        operation = self.schema["paths"][route][method]
        schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
        response = self.sections[operation["operationId"]].split("> 200 Response", 1)[1]
        return schema, json.loads(response.split("```json", 1)[1].split("```", 1)[0])

    def test_block_query_defaults_and_limits_match_v5_routes(self):
        def parameters(path):
            return {p["name"]: p["schema"] for p in self.schema["paths"][path]["get"]["parameters"]}

        blocks = parameters("/blocks")
        self.assertEqual(blocks["offset"]["default"], 1)
        self.assertEqual(blocks["limit"], {
            "type": "integer", "format": "int32", "minimum": 0, "maximum": 16384, "default": 50,
        })
        chain = parameters("/blocks/chainSlice")
        self.assertEqual(chain["fromHeight"]["default"], 1)
        self.assertEqual(chain["toHeight"]["default"], 16384)

    def test_info_matches_the_v5_startup_response(self):
        _, info = self.response_example("/info")
        schema = self.schema["components"]["schemas"]["NodeInfo"]
        self.assertIsInstance(info, dict)
        self.assertTrue(set(schema["required"]) <= info.keys())
        self.assertEqual(info["network"], "mainnet")
        self.assertIsInstance(info["isExplorer"], bool)
        self.assertIs(info["eip37Supported"], True)
        for timestamp in ("launchTime", "currentTime", "lastSeenMessageTime"):
            self.assertGreaterEqual(info[timestamp], 10**12)  # milliseconds
        for field in ("fullHeight", "bestFullHeaderId", "bestHeaderId", "stateRoot", "difficulty"):
            self.assertIsNone(info[field])
            self.assertTrue(schema["properties"][field]["nullable"])

    def test_peer_timestamps_and_omitted_optional_fields(self):
        peer = self.schema["components"]["schemas"]["Peer"]
        self.assertEqual(set(peer["required"]), {"address", "name", "lastMessage", "lastHandshake"})
        for key in ("connectionType", "restApiUrl"):
            self.assertFalse(peer["properties"][key].get("nullable", False))
        for path in ("/peers/all", "/peers/connected"):
            with self.subTest(route=path):
                _, peers = self.response_example(path)
                self.assertIsInstance(peers, list)
                self.assertTrue(peers)
                for item in peers:
                    self.assertTrue(set(peer["required"]) <= item.keys())
                    self.assertNotIn("lastSeen", item)
                    if path == "/peers/all":
                        self.assertEqual(item["lastMessage"], 0)

    def test_single_record_responses_are_objects(self):
        for path, name in (
            ("/peers/status", "PeersStatus"),
            ("/peers/trackInfo", "TrackInfo"),
            ("/wallet/transactionById", "WalletTransaction"),
        ):
            with self.subTest(route=path):
                schema, example = self.response_example(path)
                self.assertEqual(schema.get("$ref"), f"#/components/schemas/{name}")
                self.assertIsInstance(example, dict)
                self.assertTrue(set(self.schema["components"]["schemas"][name]["required"]) <= example.keys())
        _, status = self.response_example("/peers/status")
        self.assertIsInstance(status, dict)
        self.assertEqual(set(status), {"lastIncomingMessage", "currentSystemTime"})

    def test_indexed_unspent_boxes_are_arrays_and_history_is_paged(self):
        for lookup, method in (("byAddress", "post"), ("byErgoTree", "post"), ("byTokenId/{tokenId}", "get")):
            with self.subTest(lookup=lookup):
                route = "/blockchain/box/"
                schema, boxes = self.response_example(route + "unspent/" + lookup, method)
                self.assertEqual(schema["type"], "array")
                self.assertIsInstance(boxes, list)
                self.assertTrue(boxes)
                for box in boxes:
                    self.assertIsInstance(box, dict)
                    self.assertIsNone(box["spentTransactionId"])
                schema, page = self.response_example(route + lookup, method)
                self.assertEqual(schema["type"], "object")
                self.assertIsInstance(page, dict)
                self.assertIsInstance(page["items"], list)
                self.assertGreaterEqual(page["total"], len(page["items"]))

    def test_box_collection_uses_token_maps_and_separates_change(self):
        schemas = self.schema["components"]["schemas"]
        assets = schemas["BoxesRequestHolder"]["properties"]["targetAssets"]
        self.assertEqual(assets["type"], "object")
        self.assertEqual(assets["additionalProperties"]["format"], "int64")
        section = self.sections["walletBoxesCollect"].split("> Body parameter", 1)[1]
        request = json.loads(section.split("```json", 1)[1].split("```", 1)[0])
        self.assertIsInstance(request["targetAssets"], dict)
        _, result = self.response_example("/wallet/boxes/collect", "post")
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result), {"boxes", "changeBoxes"})
        self.assertIsInstance(result["boxes"], list)
        self.assertIsInstance(result["changeBoxes"], list)
        self.assertTrue(result["changeBoxes"])
        for change in result["changeBoxes"]:
            self.assertIsInstance(change["tokens"], dict)

    def test_snapshot_manifests_are_a_map_in_the_get_response(self):
        responses = self.schema["paths"]["/utxo/getSnapshotsInfo"]["get"]["responses"]
        body = responses["200"]["content"]["application/json"]["schema"]
        self.assertEqual(body["$ref"], "#/components/schemas/SnapshotsInfo")
        self.assertIn("default", responses)
        schema = self.schema["components"]["schemas"]["SnapshotsInfo"]
        manifests = schema["properties"]["availableManifests"]
        self.assertEqual(manifests["type"], "object")
        self.assertEqual(manifests["additionalProperties"]["type"], "string")
