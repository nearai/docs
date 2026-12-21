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

# A literal model field must be checked even when the provider is missing.
MODEL = re.compile(
    r"""
    (?:
        \b(?:model|model_id|goose_model|anthropic_model|titleModel)["']?\s*[:=]\s*(?:r\#)?
      | \.id\s*==\s*
      | (?:--model|add\s+model)\s+
    )
    (?:"([^"]+)"|'([^']+)'|([\w.-]+(?:/[\w.-]+)*)(?=["'\s,\]]|$))
    """,
    re.IGNORECASE | re.VERBOSE,
)
# Other settings can also contain display names, paths, or package names.
CONFIG_ID = re.compile(
    r"""(?:\bname["']?\s*:\s*|-m\s+|^\s*(?:-\s+|(?=\w)|(?="[^"]+":))|"whitelist":\s*\[)"""
    r"""["']?((?:[\w-]+/){1,2}[\w.-]+)(?=["'\s,\]]|$)"""
)
INLINE_ID = re.compile(r"`((?:[\w-]+/){1,2}[\w.-]+)`")


def blocks(text):
    """Yield each fenced example, settings table, or line of prose with its first line number."""
    lines = text.splitlines()
    note = False
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if line.startswith("```"):
            language = line[3:].partition(" ")[0]
            start = i
            while i < len(lines) and not lines[i].lstrip().startswith("```"):
                i += 1
            yield start + 1, language, "\n".join(lines[start:i])
            i += 1
        elif line in ("<Note>", "</Note>"):
            note = line == "<Note>"
        elif not note and line.startswith("|"):
            start = i - 1
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                i += 1
            yield start + 1, "table", "\n".join(lines[start:i])
        elif not note and "`" in line:
            yield i, "prose", line


def client_id(value, client):
    """Only client-specific model fields can include a routing prefix."""
    if client == "claude-code" and value.startswith("claude-"):
        return "anthropic/" + value
    if value.count("/") == 2:
        if client in ("aider-zed", "litellm") and value.startswith("openai/"):
            return value.split("/", 1)[1]
        if client in ("opencode", "cline-roo-kilo") and value.startswith("nearai/"):
            return value.split("/", 1)[1]
    return value


def block_models(language, block, client):
    if language == "mermaid":
        return
    if re.search(r"^\s*curl\s", block, re.MULTILINE):
        if client == "litellm" and API not in block:
            return  # The local proxy uses its own alias.
        client = "claude-code" if f"{API}/messages " in block else None
    if client == "aider-zed" and '"available_models"' in block:
        client = None  # Zed uses the gateway ID directly.

    for offset, line in enumerate(block.splitlines()):
        if language in ("prose", "table"):
            if client:
                for value in INLINE_ID.findall(line):
                    yield offset, client_id(value, client)
            continue

        for match in MODEL.finditer(line):
            value = next(group for group in match.groups() if group is not None)
            yield offset, client_id(value, client)
        for value in CONFIG_ID.findall(line):
            yield offset, client_id(value, client)


def quick_test(text):
    """Read the JSON from the gateway curl example without executing shell code."""
    for _, language, block in blocks(text):
        if language != "bash":
            continue
        for path in ("chat/completions", "responses", "messages"):
            if not block.startswith(f"curl {API}/{path} "):
                continue
            body = re.search(r"-d '([^']+)'", block)
            if not body:
                raise ValueError("missing curl request body")
            return path, json.loads(body[1])
    raise ValueError("missing gateway quick test")


def check_metadata(text, model, *, zed=False):
    """Compare a single model's declared client settings with its catalog entry."""
    if zed:
        limits = {"context_length": "max_tokens"}
        window = model["context_length"]
        ceiling = min(window - 1, model.get("max_output_length") or window)
        for budget in re.findall(r'"max_output_tokens"\s*:\s*(-?\d+)', text):
            if not 0 < int(budget) <= ceiling:
                raise ValueError(f"Zed max_output_tokens must be between 1 and {ceiling}")
    else:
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


def check_examples(text, catalog, client=None):
    checked = set()
    errors = []
    for start, language, block in blocks(text):
        refs = list(block_models(language, block, client))
        is_config = client and language in ("json", "yaml", "toml", "table")
        lines = block.splitlines()
        for index, (offset, model) in enumerate(refs):
            checked.add(model)
            if model not in catalog:
                errors.append(f"{start + offset}: {model} is absent from /v1/models")
                continue
            if not is_config:
                continue

            # Each new model entry starts its own settings within a configuration.
            zed = client == "aider-zed" and '"available_models"' in block
            begin = offset if index else 0
            end = refs[index + 1][0] if index + 1 < len(refs) else len(lines)
            settings = "\n".join(lines[begin:end])

            try:
                check_metadata(settings, catalog[model], zed=zed)
            except ValueError as error:
                errors.append(f"{start + offset}: {model}: {error}")
    return checked, errors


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
        client = file.stem if file in integrations else None
        models, problems = check_examples(text, catalog, client)
        checked.update(models)
        errors.extend(f"{name}:{problem}" for problem in problems)

        if file in integrations:
            try:
                path, body = quick_test(text)
                model = body["model"]
                if path == "messages":
                    model = client_id(model, "claude-code")
                if model not in catalog:
                    raise ValueError(f"unlisted quick test model {model}")
                tests.add((path, json.dumps(body, sort_keys=True)))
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
