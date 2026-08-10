"""MiniMax quota plugin; UI backend lives in dashboard/plugin_api.py."""


def register(ctx):
    """No agent tools or hooks; this plugin only exposes a desktop REST backend."""
    return None
