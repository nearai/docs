#!/usr/bin/env python3
"""Refresh api-reference/openapi.json from the live API and regenerate the
API Reference sidebar in docs.json.

Why this exists: the upstream spec has no `servers` entry (Mintlify's playground
needs one), and Mintlify's auto-populated OpenAPI navigation orders groups by
path, which puts Admin first. Listing endpoints explicitly keeps a sensible order.
"""
import json, os, sys, urllib.request
from openapi_contract import (
    HTTP_METHODS, normalize_contract, prune_components, used_tags, validate_contract,
    supplement_inference_contract, update_legacy_descriptions,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("OPENAPI_URL", "https://cloud-api.near.ai/api-docs/openapi.json")
SPEC = "api-reference/openapi.json"
TAG_ORDER = [  # unlisted tags are appended alphabetically
    "Chat", "Responses", "Messages", "Embeddings", "Models", "Images", "Audio", "Rerank", "Score", "Decisions",
    "Privacy", "Attestation", "Users", "Organizations",
    "Organization Members", "Invitations", "Workspaces", "Usage", "Reporting",
    "Billing", "Staking Farm", "Services", "Health", "Feature Requests",
]
# These endpoints remain in the live schema until their planned removal, but
# should not be introduced to new API Reference readers.
EXCLUDED_TAGS = {"Conversations", "Files"}
EXCLUDED_OPERATIONS = {
    ("get", "/v1/responses/{response_id}"),
    ("delete", "/v1/responses/{response_id}"),
    ("post", "/v1/responses/{response_id}/cancel"),
    ("get", "/v1/responses/{response_id}/input_items"),
}
# Administrative and internal operations are not part of the published reference.
EXCLUDED_PATH_PREFIXES = ("/v1/admin/", "/v1/internal/")
EXCLUDED_PATHS = {"/v1/check_api_key"}

# `--cloud-platform` mode: build the Cloud Platform API tab from the cloud-platform
# public spec file, read from the local path in CP_SPEC_FILE (never fetched).
CLOUD_PLATFORM = "--cloud-platform" in sys.argv[1:]
CP_SPEC = "api-reference/cloud-platform-openapi.json"
CP_TAB = "Cloud Platform API"
CP_DIR = "cloud-platform-reference"
CP_INTRO = "api-reference/cloud-platform/introduction"
CP_TAG_ORDER = [  # unlisted tags are appended alphabetically
    "Authentication", "Account", "Organizations", "Members", "Invitations",
    "Workspaces", "API keys", "Usage", "Billing", "Reporting tokens", "Services",
]

os.chdir(ROOT)
if CLOUD_PLATFORM:
    cp_file = os.environ.get("CP_SPEC_FILE")
    if not cp_file:
        sys.exit("CP_SPEC_FILE must point to the cloud-platform public spec file")
    try:
        with open(cp_file) as f:
            spec = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read CP_SPEC_FILE: {type(e).__name__}")
    SPEC, TAG_ORDER = CP_SPEC, CP_TAG_ORDER
    EXCLUDED_TAGS, EXCLUDED_OPERATIONS = set(), set()
    spec["servers"] = [{"url": "https://cloud-platform.near.ai", "description": "NEAR AI Cloud Platform"}]
else:
    spec = json.load(urllib.request.urlopen(SRC))
    spec["info"]["description"] = (
        "NEAR AI Cloud API for private AI model inference and organization administration."
    )
stateless_request = None if CLOUD_PLATFORM else spec.get("components", {}).get("schemas", {}).get(
    "StatelessCreateResponseRequestSchema"
)
if stateless_request:
    store = stateless_request["properties"]["store"]
    store["type"] = ["boolean", "null"]
    store["enum"] = [False, None]
    store["description"] = (
        "Must be `false` or `null` when supplied; omitted or `null` is normalized to `false`."
    )
# The upstream operation has no summary; Mintlify derives the page title and slug from it.
decision_op = None if CLOUD_PLATFORM else spec["paths"].get("/v1/systemone", {}).get("post")
if decision_op is not None and not decision_op.get("summary"):
    decision_op["summary"] = "Create a decision"
if not CLOUD_PLATFORM:
    spec["servers"] = [{"url": "https://cloud-api.near.ai", "description": "NEAR AI Cloud"}]

tags_before = used_tags(spec)
for path in list(spec["paths"]):
    if path in EXCLUDED_PATHS or path.startswith(EXCLUDED_PATH_PREFIXES):
        del spec["paths"][path]

for path, path_item in list(spec["paths"].items()):
    for method in HTTP_METHODS:
        operation = path_item.get(method)
        if operation and (
            set(operation.get("tags", ())) & EXCLUDED_TAGS
            or (method, path) in EXCLUDED_OPERATIONS
        ):
            del path_item[method]
    if not any(method in path_item for method in HTTP_METHODS):
        del spec["paths"][path]

# Drop tags that only the excluded operations used.
dropped_tags = tags_before - used_tags(spec)
if "tags" in spec:
    spec["tags"] = [t for t in spec["tags"] if t.get("name") not in dropped_tags]

if not CLOUD_PLATFORM:
    with open("api-reference/inference-supplement.json") as f:
        supplement_inference_contract(spec, json.load(f))
    update_legacy_descriptions(spec)

normalize_contract(spec)
# Keep only schemas reachable from remaining paths and security schemes in use.
prune_components(spec)
validate_contract(spec)

with open(SPEC, "w") as f:
    json.dump(spec, f, indent=2, ensure_ascii=False); f.write("\n")

by_tag = {}
for path, ops in spec["paths"].items():
    for method, op in ops.items():
        if method in HTTP_METHODS and not op.get("x-hidden"):
            by_tag.setdefault((op.get("tags") or ["Other"])[0], []).append(f"{method.upper()} {path}")
order = TAG_ORDER + sorted(t for t in by_tag if t not in TAG_ORDER)

docs = json.load(open("docs.json"))
tabs = docs["navigation"]["tabs"]
if CLOUD_PLATFORM:
    tab = next((t for t in tabs if t["tab"] == CP_TAB), None)
    if tab is None:
        tab = {"tab": CP_TAB, "icon": "cloud"}
        tabs.append(tab)
    intro = CP_INTRO
else:
    tab = next(t for t in tabs if t["tab"] == "API Reference")
    intro = "api-reference/introduction"
# A separate `directory` keeps generated page URLs of this spec apart from the
# main API Reference tab, which shares many method+path pairs and summaries.
tab["openapi"] = {"source": SPEC, "directory": CP_DIR} if CLOUD_PLATFORM else SPEC
tab["groups"] = [{"group": "Getting Started", "pages": [intro]}]
tab["groups"] += [{"group": t, "pages": by_tag[t]} for t in order if t in by_tag]
with open("docs.json", "w") as f:
    json.dump(docs, f, indent=2, ensure_ascii=False); f.write("\n")
print(f"{sum(map(len, by_tag.values()))} endpoints in {len(by_tag)} groups")
