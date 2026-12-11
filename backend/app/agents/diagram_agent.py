# def generate_mermaid_diagram(architecture: dict) -> str:
#     components = architecture.get("components", {})

#     lb = components.get("load_balancer", "LoadBalancer")
#     app = components.get("application_server", "AppService")
#     db = components.get("database", "Database")
#     cache = components.get("cache", "Cache")
#     queue = components.get("queue", "Queue")
#     storage = components.get("storage", "Storage")

#     diagram = f"""
# graph TD
#     User --> {lb}
#     {lb} --> {app}
#     {app} --> {db}
#     {app} --> {cache}
#     {app} --> {queue}
#     {queue} --> Worker
#     {app} --> {storage}
#     """

#     return diagram.strip()


import re

# Keyword groups used to place each component in the right layer of the diagram.
LAYERS = [
    ("entry", ["cdn", "gateway", "load balancer", "loadbalancer", "load_balancer", "ingress",
               "alb", "nlb", "waf", "dns", "route53", "cloudfront", "proxy", "api_gateway"]),
    ("queue", ["queue", "sqs", "kafka", "rabbit", "sns", "pubsub", "pub/sub", "event",
               "stream", "kinesis", "messaging", "broker", "mq"]),
    ("cache", ["cache", "redis", "memcache", "elasticache"]),
    ("data", ["database", "db", "rds", "dynamo", "sql", "aurora", "postgres", "mongo",
              "cassandra", "warehouse", "data store", "datastore"]),
    ("storage", ["storage", "s3", "blob", "bucket", "object store", "file", "media"]),
    ("compute", ["app", "server", "service", "container", "kubernetes", "k8s", "ecs", "eks",
                 "lambda", "function", "backend", "api", "compute", "microservice", "ec2",
                 "worker", "fargate"]),
]


def _clean(text, limit=36):
    """Make a string safe to use inside a Mermaid node label."""
    text = re.sub(r"[\"\[\]\(\)\{\}<>|`#;]", " ", str(text))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit].rstrip() or "Component"


def _extract_components(components):
    """Turn the 'components' field (dict, list, string or anything else) into labels."""
    labels = []

    def add(label):
        label = _clean(label)
        if label and label not in labels:
            labels.append(label)

    def from_value(key, value):
        if isinstance(value, str):
            short = _clean(value, 28)
            add(f"{key}: {short}" if key else short)
        elif isinstance(value, dict):
            name = value.get("name") or value.get("service") or value.get("type") or key
            add(name)
        elif isinstance(value, list):
            for item in value:
                from_value(key, item) if not isinstance(item, str) else add(item)
        else:
            add(key)

    if isinstance(components, dict):
        for key, value in components.items():
            from_value(str(key).replace("_", " ").title(), value)
    elif isinstance(components, list):
        for item in components:
            if isinstance(item, str):
                add(item)
            elif isinstance(item, dict):
                name = (item.get("name") or item.get("component") or item.get("service")
                        or item.get("type") or next(iter(item.values()), "Component"))
                add(name)
    elif isinstance(components, str):
        add(components)
    return labels[:18]


def _layer_of(label):
    low = label.lower()
    for layer, words in LAYERS:
        if any(w in low for w in words):
            return layer
    return "compute"


def generate_mermaid_diagram(architecture: dict) -> str:
    """Build a Mermaid flowchart from the generated architecture.

    Handles 'components' given as a dict, a list of strings, or a list of dicts,
    and always returns valid Mermaid text.
    """
    comps = architecture.get("components", {}) if isinstance(architecture, dict) else {}
    labels = _extract_components(comps)

    if not labels:  # nothing usable: fall back to a generic web-app layout
        labels = ["Load Balancer", "App Service", "Database", "Cache", "Queue", "Storage"]

    layers = {"entry": [], "compute": [], "data": [], "cache": [], "queue": [], "storage": []}
    ids = {}
    for i, label in enumerate(labels):
        ids[label] = f"n{i}"
        layers[_layer_of(label)].append(label)

    lines = ["graph TD", '    user(("User"))']
    for label, node_id in ids.items():
        lines.append(f'    {node_id}["{label}"]')

    def connect(sources, targets):
        for s in sources:
            for t in targets:
                lines.append(f"    {ids[s]} --> {ids[t]}")

    entry, compute = layers["entry"], layers["compute"]
    backends = layers["data"] + layers["cache"] + layers["storage"]

    # User -> entry layer (or straight to compute if there is no entry layer)
    first = entry or compute or backends or layers["queue"]
    for label in first:
        lines.append(f"    user --> {ids[label]}")

    if entry and compute:
        connect(entry, compute)
    elif entry and not compute:
        connect(entry, backends + layers["queue"])

    hub = compute or entry
    if hub:
        connect(hub, backends)
        connect(hub, layers["queue"])

    if layers["queue"]:
        lines.append('    workers["Background Workers"]')
        for q in layers["queue"]:
            lines.append(f"    {ids[q]} --> workers")
        for d in layers["data"][:1]:
            lines.append(f"    workers --> {ids[d]}")

    return "\n".join(lines)