import unittest

from check_models import GUIDES, canonical_id, check_metadata, examples, quick_test


class ModelExamplesTests(unittest.TestCase):
    def test_alias_in_prose_is_allowed_but_selector_must_be_listed(self):
        text = """<Note>
An old ID like `org/retired` can be an alias.
</Note>
| Model ID | `org/current` |
   ```bash
   jq -e '.data[] | select(.id == "org/retired")'
   ```"""

        self.assertEqual(list(examples(text, inline=True)), [(4, "org/current"), (6, "org/retired")])

    def test_client_prefixes_and_model_fields(self):
        for line in (
            "aider --model openai/org/current",
            '  "model": "nearai/org/current",',
            '  "org/current": {',
            "  model: org/current",
            "  model='org/current',",
            '  model = "org/current"',
            "org/current",
        ):
            with self.subTest(line=line):
                self.assertEqual(list(examples(f"```\n{line}\n```")), [(2, "org/current")])

        self.assertEqual(canonical_id("openai/current"), "openai/current")
        self.assertEqual(canonical_id("claude-current", messages=True), "anthropic/claude-current")

    def test_unrelated_paths_are_ignored(self):
        text = '```\n  "encoding/json"\nimport "@scope/package"\n```'
        self.assertEqual(list(examples(text)), [])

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
