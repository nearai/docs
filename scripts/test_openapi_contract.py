import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from openapi_contract import prune_components, validate_contract

ROOT = Path(__file__).resolve().parents[1]


class OpenAPIContractTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / "api-reference/openapi.json").read_text())

    def run_sync(self, spec, root):
        source = root / "source.json"
        source.write_text(json.dumps(spec))
        return subprocess.run(
            [sys.executable, str(root / "scripts/sync-openapi.py")],
            env={**os.environ, "OPENAPI_URL": source.as_uri()},
            capture_output=True, text=True,
        )

    def prepare_sync(self, root):
        (root / "scripts").mkdir()
        (root / "api-reference").mkdir()
        for name in ("sync-openapi.py", "openapi_contract.py"):
            shutil.copyfile(ROOT / "scripts" / name, root / "scripts" / name)
        for name in ("api-reference/openapi.json", "api-reference/inference-supplement.json", "docs.json"):
            shutil.copyfile(ROOT / name, root / name)

    def test_documented_inference_operations_survive_sync(self):
        self.spec["paths"].pop("/v1/embeddings", None)
        self.spec["paths"].pop("/v1/messages", None)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            result = self.run_sync(self.spec, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = json.loads((root / "api-reference/openapi.json").read_text())
            for path in ("/v1/embeddings", "/v1/messages"):
                self.assertIn("post", generated["paths"][path])
                self.assertIn("POST " + path, (root / "docs.json").read_text())
            self.assertEqual(self.dangling_refs(generated), set())

    def test_supplied_operation_takes_precedence_over_supplement(self):
        from openapi_contract import supplement_inference_contract

        operation = {"description": "Authoritative operation"}
        spec = {"paths": {"/v1/messages": {"post": operation}}}
        supplement = json.loads((ROOT / "api-reference/inference-supplement.json").read_text())
        supplement_inference_contract(spec, supplement)
        self.assertIs(spec["paths"]["/v1/messages"]["post"], operation)

    def test_no_unannounced_platform_url_in_reference(self):
        self.assertNotIn("base URL will be announced", json.dumps(self.spec))

    def test_published_contract(self):
        for name in ("openapi.json", "cloud-platform-openapi.json"):
            with self.subTest(spec=name):
                validate_contract(json.loads((ROOT / "api-reference" / name).read_text()))

    def test_cloud_platform_spec_has_no_admin_or_internal_operations(self):
        spec = json.loads((ROOT / "api-reference/cloud-platform-openapi.json").read_text())
        self.assertEqual(spec["servers"][0]["url"], "https://cloud-platform.near.ai")
        for path in spec["paths"]:
            self.assertFalse(path.startswith(("/v1/admin", "/v1/internal")), path)

    def test_cloud_platform_sync_with_fixture(self):
        def op(tag):
            return {"tags": [tag], "operationId": f"op_{tag}", "responses": {"200": {"description": "ok"}}}
        fixture = {
            "openapi": "3.1.0", "info": {"title": "t", "version": "1"},
            "servers": [{"url": "https://elsewhere.invalid"}],
            "paths": {
                "/v1/workspaces": {"get": op("Workspaces")},
                "/v1/auth/logout": {"post": op("Authentication")},
                "/v1/zeta": {"get": op("Zeta")},
                "/v1/admin/thing": {"get": op("Admin")},
                "/v1/internal/job": {"post": op("Internal")},
            },
            "components": {"securitySchemes": {}},
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            source = root / "cp.json"
            source.write_text(json.dumps(fixture))
            docs_before = json.loads((root / "docs.json").read_text())
            api_before = (root / "api-reference/openapi.json").read_bytes()
            env = {k: v for k, v in os.environ.items() if k != "OPENAPI_URL"}
            result = subprocess.run(
                [sys.executable, str(root / "scripts/sync-openapi.py"), "--cloud-platform"],
                env={**env, "CP_SPEC_FILE": str(source)}, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = json.loads((root / "api-reference/cloud-platform-openapi.json").read_text())
            self.assertEqual(sorted(generated["paths"]), ["/v1/auth/logout", "/v1/workspaces", "/v1/zeta"])
            self.assertEqual([s["url"] for s in generated["servers"]], ["https://cloud-platform.near.ai"])
            docs = json.loads((root / "docs.json").read_text())
            tabs = {t["tab"]: t for t in docs["navigation"]["tabs"]}
            groups = [g["group"] for g in tabs["Cloud Platform API"]["groups"]]
            self.assertEqual(groups, ["Getting Started", "Authentication", "Workspaces", "Zeta"])
            self.assertEqual(
            tabs["Cloud Platform API"]["openapi"],
            {"source": "api-reference/cloud-platform-openapi.json", "directory": "cloud-platform-reference"},
        )
            self.assertNotIn("/v1/admin", (root / "docs.json").read_text())
            self.assertEqual(tabs["API Reference"], next(t for t in docs_before["navigation"]["tabs"] if t["tab"] == "API Reference"))
            self.assertEqual((root / "api-reference/openapi.json").read_bytes(), api_before)

    def test_cloud_platform_mode_requires_local_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            env = {k: v for k, v in os.environ.items() if k != "CP_SPEC_FILE"}
            result = subprocess.run(
                [sys.executable, str(root / "scripts/sync-openapi.py"), "--cloud-platform"],
                env=env, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("CP_SPEC_FILE", result.stderr)

    def test_offline_sync_repairs_contract_and_is_idempotent(self):
        aliases = ("/v1/audio/transcriptions", "/v1/rerank", "/v1/score")
        for path in aliases:
            self.spec["paths"][path]["post"]["security"] = [{"ApiKeyAuth": []}]
        self.spec["paths"]["/v1/users/contact-email/verify"]["post"].pop("security", None)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            result = self.run_sync(self.spec, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = json.loads((root / "api-reference/openapi.json").read_text())
            for path in aliases:
                self.assertEqual(generated["paths"][path]["post"]["security"], [{"api_key": []}])
            self.assertEqual(generated["paths"]["/v1/users/contact-email/verify"]["post"]["security"], [])
            self.assertEqual(generated["paths"]["/v1/organizations"]["get"]["operationId"], "list_organizations")
            before = {name: (root / name).read_bytes() for name in ("api-reference/openapi.json", "docs.json")}
            result = self.run_sync(generated, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name, content in before.items():
                self.assertEqual((root / name).read_bytes(), content)

    def test_unknown_contract_errors_do_not_overwrite_outputs(self):
        for failure in ("scheme", "operation_id"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                spec = json.loads(json.dumps(self.spec))
                operation = spec["paths"]["/v1/rerank"]["post"]
                if failure == "scheme":
                    operation["security"] = [{"unknown_auth": []}]
                else:
                    operation["operationId"] = "list_organizations"
                root = Path(directory)
                self.prepare_sync(root)
                before = {name: (root / name).read_bytes() for name in ("api-reference/openapi.json", "docs.json")}
                result = self.run_sync(spec, root)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("undefined security scheme" if failure == "scheme" else "Duplicate operationId", result.stderr)
                for name, content in before.items():
                    self.assertEqual((root / name).read_bytes(), content)

    def test_published_spec_has_no_admin_or_internal_operations(self):
        for path in self.spec["paths"]:
            self.assertFalse(path.startswith(("/v1/admin", "/v1/internal")), path)
        self.assertNotIn("/v1/check_api_key", self.spec["paths"])
        self.assertFalse({"Admin", "Gateway"} & {t["name"] for t in self.spec["tags"]})
        docs = (ROOT / "docs.json").read_text()
        for text in ("/v1/admin", "/v1/internal", "check_api_key"):
            self.assertNotIn(text, docs)

    def test_published_spec_includes_decisions_operation(self):
        operation = self.spec["paths"]["/v1/systemone"]["post"]
        self.assertEqual(operation["tags"], ["Decisions"])
        self.assertTrue(operation["summary"])
        self.assertIn("Decisions", {t["name"] for t in self.spec["tags"]})
        self.assertIn("POST /v1/systemone", (ROOT / "docs.json").read_text())

    def test_sync_excludes_admin_and_internal_operations_and_prunes(self):
        spec = json.loads(json.dumps(self.spec))
        spec["tags"].append({"name": "Admin", "description": "x"})
        spec["components"]["schemas"]["OnlyAdminSchema"] = {"type": "object"}
        spec["components"]["schemas"]["SharedSchema"] = {"type": "object"}
        def op(tag, schema):
            return {"tags": [tag], "responses": {"200": {"description": "ok", "content": {
                "application/json": {"schema": {"$ref": f"#/components/schemas/{schema}"}}}}}}
        spec["paths"]["/v1/admin/widgets"] = {"get": op("Admin", "OnlyAdminSchema")}
        spec["paths"]["/v1/admin/shared"] = {"get": op("Admin", "SharedSchema")}
        spec["paths"]["/v1/internal/jobs"] = {"post": op("Admin", "SharedSchema")}
        spec["paths"]["/v1/check_api_key"] = {"post": op("Gateway", "SharedSchema")}
        spec["paths"]["/v1/systemone"] = {"post": op("Decisions", "SharedSchema")}
        spec["paths"]["/v1/shared-public"] = {"get": op("Health", "SharedSchema")}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            result = self.run_sync(spec, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = json.loads((root / "api-reference/openapi.json").read_text())
            for path in generated["paths"]:
                self.assertFalse(path.startswith(("/v1/admin", "/v1/internal")), path)
            self.assertNotIn("/v1/check_api_key", generated["paths"])
            self.assertIn("/v1/systemone", generated["paths"])
            self.assertEqual(generated["paths"]["/v1/systemone"]["post"]["summary"], "Create a decision")
            self.assertIn("/v1/shared-public", generated["paths"])
            schemas = generated["components"]["schemas"]
            self.assertNotIn("OnlyAdminSchema", schemas)
            self.assertIn("SharedSchema", schemas)
            tag_names = {t["name"] for t in generated["tags"]}
            self.assertFalse({"Admin", "Gateway"} & tag_names)
            self.assertIn("Decisions", tag_names)
            self.assertNotIn("/v1/admin", (root / "docs.json").read_text())

    def dangling_refs(self, spec):
        found, pending = set(), [spec]
        while pending:
            node = pending.pop()
            if isinstance(node, dict):
                ref = node.get("$ref")
                if isinstance(ref, str) and ref.startswith("#/"):
                    target = spec
                    for part in ref[2:].split("/"):
                        target = target.get(part) if isinstance(target, dict) else None
                    if target is None:
                        found.add(ref)
                pending.extend(node.values())
            elif isinstance(node, list):
                pending.extend(node)
        return found

    def test_published_spec_has_no_dangling_refs_or_internal_names(self):
        self.assertEqual(self.dangling_refs(self.spec), set())
        text = (ROOT / "api-reference/openapi.json").read_text()
        for needle in ("/v1/admin", "/v1/internal", "admin_token", "adm_"):
            self.assertNotIn(needle, text)

    def test_published_spec_has_no_unreferenced_components(self):
        spec = json.loads(json.dumps(self.spec))
        removed_schemas, removed_schemes = prune_components(spec)
        self.assertEqual((removed_schemas, removed_schemes), ([], []))

    def test_sync_prunes_preexisting_unreachable_schemas_and_unused_schemes(self):
        spec = json.loads(json.dumps(self.spec))
        spec["components"]["schemas"]["Orphan"] = {"properties": {"x": {"$ref": "#/components/schemas/OrphanChild"}}}
        spec["components"]["schemas"]["OrphanChild"] = {"type": "object"}
        spec["components"]["securitySchemes"]["unused_token"] = {"type": "http", "scheme": "bearer"}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_sync(root)
            result = self.run_sync(spec, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = json.loads((root / "api-reference/openapi.json").read_text())
            self.assertEqual(self.dangling_refs(generated), set())
            self.assertNotIn("Orphan", generated["components"]["schemas"])
            self.assertNotIn("OrphanChild", generated["components"]["schemas"])
            self.assertNotIn("unused_token", generated["components"]["securitySchemes"])
            self.assertEqual(
                generated["components"]["schemas"].keys(), self.spec["components"]["schemas"].keys()
            )
            self.assertIn("api_key", generated["components"]["securitySchemes"])

    def test_public_operation_cannot_inherit_required_auth(self):
        self.spec["paths"]["/v1/users/contact-email/verify"]["post"].pop("security", None)
        with self.assertRaisesRegex(ValueError, "must allow anonymous access"):
            validate_contract(self.spec)

    def test_anonymous_security_alternative_is_valid(self):
        self.spec["paths"]["/v1/users/contact-email/verify"]["post"]["security"] = [{}, {"api_key": []}]
        validate_contract(self.spec)

    def test_undefined_inherited_security_is_rejected(self):
        self.spec["security"] = [{"unknown_auth": []}]
        with self.assertRaisesRegex(ValueError, "undefined security scheme"):
            validate_contract(self.spec)


if __name__ == "__main__":
    unittest.main()
