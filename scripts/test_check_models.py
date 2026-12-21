import unittest

from check_models import GUIDES, ROOT, check_examples, check_metadata, quick_test


class ModelExamplesTests(unittest.TestCase):
    def test_alias_in_prose_is_allowed_but_selector_must_be_listed(self):
        text = """<Note>
An old ID like `org/retired` can be an alias.
</Note>
| Model ID | `org/current` |
   ```bash
   jq -e '.data[] | select(.id == "org/retired")'
   ```"""

        models, errors = check_examples(text, {"org/current": {}}, "model-discovery")

        self.assertEqual(models, {"org/current", "org/retired"})
        self.assertEqual(errors, ["6: org/retired is absent from /v1/models"])

    def test_client_prefixes_and_model_fields(self):
        for client, line in (
            ("aider-zed", "aider --model openai/org/current"),
            ("opencode", '  "model": "nearai/org/current",'),
            ("litellm", "  model: openai/org/current"),
            ("cline-roo-kilo", '  "org/current": {'),
            ("continue", "  model: org/current"),
            (None, "  model='org/current',"),
            ("codex", '  model = "org/current"'),
            (None, "org/current"),
        ):
            with self.subTest(line=line):
                text = f"```\n{line}\n```"
                models, errors = check_examples(text, {"org/current": {}}, client)

                self.assertEqual(models, {"org/current"})
                self.assertFalse(errors)

    def test_direct_gateway_requires_the_full_catalog_id(self):
        text = (ROOT / "api-reference/introduction.mdx").read_text()
        _, body = quick_test(text)
        model = body["model"]
        catalog = {model: {}}

        for invalid in ("openai/" + model, "nearai/" + model, model.split("/", 1)[1]):
            for client in (None, "aider-zed", "opencode"):
                with self.subTest(invalid=invalid, client=client):
                    changed = text.replace(model, invalid)
                    _, errors = check_examples(changed, catalog, client)

                    self.assertEqual(len(errors), 1)
                    self.assertIn(f"{invalid} is absent", errors[0])

    def test_two_part_ids_and_native_messages(self):
        catalog = {"openai/current": {}, "anthropic/claude-current": {}}
        text = '```bash\nexport ANTHROPIC_MODEL="claude-current"\n```'
        models, errors = check_examples(text, catalog, "claude-code")

        self.assertEqual(models, {"anthropic/claude-current"})
        self.assertFalse(errors)

        text = '```yaml\nmodel: openai/current\n```'
        models, errors = check_examples(text, catalog, "litellm")

        self.assertEqual(models, {"openai/current"})
        self.assertFalse(errors)

    def test_unrelated_paths_are_ignored(self):
        text = '```\n  "encoding/json"\nimport "@scope/package"\n```'
        self.assertEqual(check_examples(text, {}), (set(), []))

    def test_each_client_config_uses_its_own_model(self):
        text = (GUIDES / "integrations/continue.mdx").read_text()
        _, body = quick_test(text)
        current = body["model"]
        catalog = {
            current: {"context_length": 1048576, "supported_features": ["tools"]},
            "org/other": {"context_length": 1000000, "supported_features": ["tools"]},
        }
        changed = text.replace(f"model: {current}", "model: org/other", 1)

        models, errors = check_examples(changed, catalog, "continue")

        self.assertEqual(models, {current, "org/other"})
        self.assertEqual(len(errors), 1)
        self.assertIn("org/other: contextLength", errors[0])

        fixed = changed.replace("contextLength: 1048576", "contextLength: 1000000")
        self.assertFalse(check_examples(fixed, catalog, "continue")[1])

    def test_separate_entries_within_a_config(self):
        text = """```yaml
models:
  - model: org/one
    contextLength: 512
  - model: org/two
    contextLength: 1024
```"""
        catalog = {"org/one": {"context_length": 512}, "org/two": {"context_length": 1024}}

        _, errors = check_examples(text, catalog, "continue")
        self.assertFalse(errors)

        changed = text.replace("contextLength: 1024", "contextLength: 512")
        _, errors = check_examples(changed, catalog, "continue")
        self.assertEqual(len(errors), 1)
        self.assertIn("org/two: contextLength", errors[0])

    def test_zed_reserves_reply_space_but_aider_reports_exact_limits(self):
        guide = (GUIDES / "integrations/aider-zed.mdx").read_text()
        _, body = quick_test(guide)
        catalog = {body["model"]: {"context_length": 1048576, "max_output_length": 1048576}}

        _, errors = check_examples(guide, catalog, "aider-zed")
        self.assertFalse(errors)

        for old, new, expected in (
            ('"max_output_tokens": 32768', '"max_output_tokens": 1048576', "Zed max_output_tokens"),
            ('"max_output_tokens": 1048576', '"max_output_tokens": 32768', "max_output_length"),
            ('"max_tokens": 1048576', '"max_tokens": 32768', "context_length"),
        ):
            with self.subTest(setting=old):
                _, errors = check_examples(guide.replace(old, new), catalog, "aider-zed")
                self.assertEqual(len(errors), 1)
                self.assertIn(expected, errors[0])

    def test_zed_reply_budget_must_fit_the_catalog_limit(self):
        model = {"context_length": 1024, "max_output_length": 512}
        check_metadata('"max_output_tokens": 512', model, zed=True)

        for budget in (0, 513):
            with self.assertRaisesRegex(ValueError, "Zed max_output_tokens"):
                check_metadata(f'"max_output_tokens": {budget}', model, zed=True)

    def test_limits_exclude_request_budget(self):
        model = {"context_length": 1024, "max_output_length": 512}
        check_metadata('contextLength: 1024\n"max_tokens": 32', model)

        with self.assertRaisesRegex(ValueError, "max_output_length"):
            check_metadata("max_output_tokens: 1024", model)

    def test_client_capabilities_and_table_limits(self):
        with self.assertRaisesRegex(ValueError, "image input"):
            check_metadata("supports_vision: true", {"input_modalities": ["text"]})

        with self.assertRaisesRegex(ValueError, "tools"):
            check_metadata("supports_function_calling: true", {"supported_features": []})

        with self.assertRaisesRegex(ValueError, "context_length"):
            check_metadata("| Context size | `512` |", {"context_length": 1024})

    def test_quick_test_uses_gateway_instead_of_local_proxy(self):
        guide = GUIDES / "integrations/litellm.mdx"
        path, body = quick_test(guide.read_text())

        self.assertEqual(path, "chat/completions")
        self.assertIn("/", body["model"])
        self.assertIn("near-ai-ok", body["messages"][0]["content"])

    def test_missing_quick_test_fails(self):
        with self.assertRaisesRegex(ValueError, "missing gateway quick test"):
            quick_test("```bash\ncurl /models\n```")
