"""Check model IDs in published examples and optionally run the integration quick tests."""

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "cloud/guides"
API = "https://cloud-api.near.ai/v1"

MODEL = re.compile(
    r"""
    (?:
        \b(?:model|model_id|goose_model|anthropic_model|titleModel|name)["']?\s*[:=]\s*(?:r\#)?
      | \.id\s*==\s*                       # jq selection
      | (?:--model|-m|add\s+model)\s+       # CLI or settings path
      | ^\s*(?:-\s+|(?=\w)|(?="[^"]+":))   # list item, bare ID, or JSON key
      | "whitelist":\s*\[
    )
    ["']?((?:[\w-]+/){1,2}[\w.-]+|claude-[\w.-]+)(?=["'\s,\]]|$)
    """,
    re.IGNORECASE | re.VERBOSE,
)
INLINE_ID = re.compile(r"`((?:[\w-]+/){1,2}[\w.-]+)`")


def canonical_id(value, messages=False):
    """Strip only client prefixes, preserving the provider in a two-part ID."""
    if messages and value.startswith("claude-"):
        return "anthropic/" + value
    if value.count("/") == 2 and value.startswith(("nearai/", "openai/")):
        return value.split("/", 1)[1]
    return value


def examples(text, messages=False, inline=False):
    fenced = False
    note = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            for value in MODEL.findall(line):
                yield number, canonical_id(value, messages)
        elif line.strip() in ("<Note>", "</Note>"):
            note = line.strip() == "<Note>"
        elif inline and not note:
            for value in INLINE_ID.findall(line):
                yield number, canonical_id(value)


def quick_test(text):
    """Read the JSON from the gateway curl example without executing shell code."""
    for block in re.findall(r"```bash\n(.*?)\n[ \t]*```", text, re.DOTALL):
        for path in ("chat/completions", "responses", "messages"):
            if not block.startswith(f"curl {API}/{path} "):
                continue
            body = re.search(r"-d '([^']+)'", block)
            if not body:
                raise ValueError("missing curl request body")
            return path, json.loads(body[1])
    raise ValueError("missing gateway quick test")


def check_metadata(text, model):
    """Compare client settings to the quick test model, excluding reply budgets."""
    limits = {
        "context_length": (
            r"max_input_tokens|contextLength|model_context_window|context|Context length|Context size"
        ),
        "max_output_length": r"max_output_tokens|output|Output limit|Maximum output tokens",
    }
    for field, names in limits.items():
        pattern = rf'^\s*(?:\| )?"?({names})"?\s*[:=|]\s*`?(\d+)'
        for setting, value in re.findall(pattern, text, re.MULTILINE):
            if int(value) != model.get(field):
                raise ValueError(f"{setting} is {value}, catalog {field} is {model.get(field)}")

    if "supports_vision: true" in text and "image" not in model.get("input_modalities", []):
        raise ValueError("the model no longer lists image input")
    features = {
        "tools": ('"tool_call": true', "supports_function_calling: true", "`Tool Call`", "- tool_use"),
        "reasoning": ('"reasoning": true', "supports_reasoning: true", "`Both Modes`"),
        "structured_outputs": ("| Structured Output | `Support`",),
    }
    for feature, settings in features.items():
        enabled = any(setting in text for setting in settings)
        if enabled and feature not in model.get("supported_features", []):
            raise ValueError(f"model does not list {feature} in supported_features")


def smoke_test(path, body, key):
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    if path == "messages":
        headers["anthropic-version"] = "2023-06-01"
    request = Request(f"{API}/{path}", data=body.encode(), headers=headers)
    with urlopen(request, timeout=60) as response:
        result = json.load(response)

    if path == "chat/completions":
        answer = result["choices"][0]["message"]["content"]
    elif path == "messages":
        answer = "".join(part["text"] for part in result["content"] if part["type"] == "text")
    else:
        answer = "".join(
            part["text"]
            for item in result["output"]
            if item["type"] == "message"
            for part in item["content"]
            if part["type"] == "output_text"
        )
    if not answer or "near-ai-ok" not in answer:
        raise ValueError("expected near-ai-ok in the final answer")


def check(catalog, key=None):
    integrations = set((GUIDES / "integrations").glob("*.mdx"))
    integrations.discard(GUIDES / "integrations/index.mdx")
    integrations.add(GUIDES / "opencode-goose.mdx")
    files = [ROOT / "index.mdx"]
    for folder in ("cloud", "api-reference"):
        files.extend((ROOT / folder).rglob("*.mdx"))

    errors = []
    tests = set()
    checked = set()
    for file in sorted(files):
        text = file.read_text(encoding="utf-8")
        name = file.relative_to(ROOT)
        for line, model in examples(
            text, messages=file.name == "claude-code.mdx", inline=file in integrations
        ):
            checked.add(model)
            if model not in catalog:
                errors.append(f"{name}:{line}: {model} is absent from /v1/models")

        if file in integrations:
            try:
                path, body = quick_test(text)
                model = body["model"]
                if path == "messages":
                    model = canonical_id(model, messages=True)
                if model not in catalog:
                    raise ValueError(f"unlisted quick test model {model}")
                tests.add((path, json.dumps(body, sort_keys=True)))
                check_metadata(text, catalog[model])
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f"{name}: {error}")

    if not checked or not tests:
        errors.append("no model examples or integration tests found")

    if key:
        for path, body in sorted(tests):
            model = json.loads(body)["model"]
            print(f"Testing {path} with {model}")
            try:
                smoke_test(path, body, key)
            except (OSError, KeyError, ValueError, IndexError, TypeError) as error:
                errors.append(f"{path} ({model}): {error}")

    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked {len(checked)} model IDs and {len(integrations)} integration guides.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Send the integration quick tests")
    args = parser.parse_args()
    key = os.environ.get("NEARAI_API_KEY") if args.smoke else None
    if args.smoke and not key:
        parser.error("--smoke requires NEARAI_API_KEY")
    try:
        with urlopen(f"{API}/models", timeout=30) as response:
            models = json.load(response)["data"]
        catalog = {model["id"]: model for model in models}
    except (OSError, KeyError, ValueError, TypeError) as error:
        sys.exit(f"Cannot read /v1/models: {error}")
    if not catalog:
        sys.exit("Empty model catalog")
    check(catalog, key)
