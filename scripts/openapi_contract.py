"""Normalize and check the generated API reference contract."""

HTTP_METHODS = ("get", "post", "put", "patch", "delete", "head", "options", "trace")
PUBLIC_EMAIL_VERIFICATION = ("post", "/v1/users/contact-email/verify")


def operations(spec):
    for path, path_item in spec["paths"].items():
        for method in HTTP_METHODS:
            if method in path_item:
                yield method, path, path_item[method]


def reachable_schemas(spec):
    """Names of components/schemas referenced, directly or transitively, by paths."""
    schemas = spec.get("components", {}).get("schemas", {})
    prefix = "#/components/schemas/"
    found, pending = set(), [spec["paths"]]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith(prefix):
                name = ref[len(prefix):]
                if name not in found:
                    found.add(name)
                    pending.append(schemas.get(name, {}))
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    return found


def prune_components(spec):
    """Drop schemas no remaining path reaches (directly or through other
    components) and security schemes no operation or root requirement names.
    Returns (removed schema names, removed security scheme names)."""
    components = spec.get("components", {})
    prefix = "#/components/"
    found, pending = set(), [spec["paths"]]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith(prefix):
                section, _, name = ref[len(prefix):].partition("/")
                name = name.split("/")[0]
                if (section, name) not in found:
                    found.add((section, name))
                    pending.append(components.get(section, {}).get(name, {}))
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    schemas = components.get("schemas", {})
    removed_schemas = sorted(n for n in schemas if ("schemas", n) not in found)
    for name in removed_schemas:
        del schemas[name]
    used = {name for requirement in spec.get("security", []) for name in requirement}
    for _, _, operation in operations(spec):
        used |= {name for requirement in operation.get("security", []) for name in requirement}
    schemes = components.get("securitySchemes", {})
    removed_schemes = sorted(n for n in schemes if n not in used)
    for name in removed_schemes:
        del schemes[name]
    return removed_schemas, removed_schemes


def used_tags(spec):
    return {tag for _, _, operation in operations(spec) for tag in operation.get("tags", ())}


def normalize_contract(spec):
    for method, path, operation in operations(spec):
        for requirement in operation.get("security", []):
            if "ApiKeyAuth" in requirement:
                requirement["api_key"] = requirement.pop("ApiKeyAuth")
        if (method, path) == PUBLIC_EMAIL_VERIFICATION:
            operation["security"] = []


def validate_contract(spec):
    schemes = spec.get("components", {}).get("securitySchemes", {})
    root_security = spec.get("security", [])

    def check_security(requirements, location):
        for requirement in requirements:
            for name in requirement:
                if name not in schemes:
                    raise ValueError(f"{location}: undefined security scheme {name}")

    check_security(root_security, "Root security")
    operation_ids = {}
    for method, path, operation in operations(spec):
        location = f"{method.upper()} {path}"
        operation_id = operation.get("operationId")
        if operation_id is not None:
            if operation_id in operation_ids:
                raise ValueError(
                    f"Duplicate operationId {operation_id}: "
                    f"{operation_ids[operation_id]} and {location}"
                )
            operation_ids[operation_id] = location
        security = operation.get("security", root_security)
        check_security(security, location)
        if (method, path) == PUBLIC_EMAIL_VERIFICATION and security and {} not in security:
            raise ValueError(f"{location}: email verification must allow anonymous access")


def supplement_inference_contract(spec, supplement):
    """Fill documented inference operations absent from the supplied schema.

    Prefer supplied operations when they become available. The supplement is
    intentionally limited to the core fields covered by the public guides.
    """
    added = False
    for path, path_item in supplement["paths"].items():
        target = spec["paths"].setdefault(path, {})
        for method, operation in path_item.items():
            if method not in target:
                target[method] = operation
                added = True
    if added:
        schemas = spec.setdefault("components", {}).setdefault("schemas", {})
        for name, schema in supplement["components"]["schemas"].items():
            schemas.setdefault(name, schema)


def update_legacy_descriptions(spec):
    """Keep migration notices useful after the replacement reference is available."""
    ita = spec["paths"].get("/v1/attestation/ita-token", {}).get("get")
    if ita is not None:
        ita["description"] = (
            "Get Intel Trust Authority signed attestation tokens for Gateway "
            "and compatible model evidence. This endpoint allows requests "
            "without credentials."
        )
    old = "**Deprecated:** this endpoint is moving to cloud-platform at the same path; the cloud-platform base URL will be announced. Behaviour may differ in edge cases."
    new = (
        "**Legacy reference:** use the current Cloud Platform API reference at "
        "https://docs.near.ai/api-reference/cloud-platform/introduction for account "
        "and billing operations. See https://docs.near.ai/cloud/guides/cloud-platform-migration "
        "for removed endpoints and authentication changes. This entry is retained "
        "for migration and is not a statement of current availability."
    )
    for _, _, operation in operations(spec):
        description = operation.get("description", "")
        if old in description:
            operation["description"] = description.replace(old, new)
