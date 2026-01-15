def generate_mermaid_diagram(architecture: dict) -> str:
    components = architecture.get("components", {})

    lb = components.get("load_balancer", "LoadBalancer")
    app = components.get("application_server", "AppService")
    db = components.get("database", "Database")
    cache = components.get("cache", "Cache")
    queue = components.get("queue", "Queue")
    storage = components.get("storage", "Storage")

    diagram = f"""
graph TD
    User --> {lb}
    {lb} --> {app}
    {app} --> {db}
    {app} --> {cache}
    {app} --> {queue}
    {queue} --> Worker
    {app} --> {storage}
    """

    return diagram.strip()
