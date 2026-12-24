import json
from pathlib import Path
import re
import unittest

import yaml


class NodeApiReferenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "docs" / "node" / "swagger"
        cls.indexed = (root.parent / "indexed-node.md").read_text(encoding="utf-8")
        cls.schema = yaml.safe_load((root / "openapi.yaml").read_text(encoding="utf-8"))
        cls.reference = (root / "openapi.md").read_text(encoding="utf-8")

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

    def test_snapshot_manifests_are_a_map_in_the_get_response(self):
        responses = self.schema["paths"]["/utxo/getSnapshotsInfo"]["get"]["responses"]
        body = responses["200"]["content"]["application/json"]["schema"]
        self.assertEqual(body["$ref"], "#/components/schemas/SnapshotsInfo")
        self.assertIn("default", responses)
        schema = self.schema["components"]["schemas"]["SnapshotsInfo"]
        manifests = schema["properties"]["availableManifests"]
        self.assertEqual(manifests["type"], "object")
        self.assertEqual(manifests["additionalProperties"]["type"], "string")
