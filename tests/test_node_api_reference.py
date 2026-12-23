from pathlib import Path
import re
import unittest

import yaml


class NodeApiReferenceTest(unittest.TestCase):
    def test_unique_operation_ids_match_the_reference_anchors(self):
        root = Path(__file__).resolve().parents[1] / "docs" / "node" / "swagger"
        schema = yaml.safe_load((root / "openapi.yaml").read_text(encoding="utf-8"))
        reference = (root / "openapi.md").read_text(encoding="utf-8")
        operations = [
            operation["operationId"]
            for path in schema["paths"].values()
            for operation in path.values()
            if isinstance(operation, dict) and "operationId" in operation
        ]
        anchors = re.findall(r'<a id="opId([^"]+)">', reference)
        self.assertTrue(operations)
        self.assertEqual(len(operations), len(set(operations)))
        self.assertCountEqual(anchors, operations)
