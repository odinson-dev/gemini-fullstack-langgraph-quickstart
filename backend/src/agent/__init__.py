# Lazy import to avoid requiring API keys during import
def get_graph():
    """Get the compiled LangGraph agent."""
    from .graph import graph
    return graph

# Export key components
__all__ = ["get_graph"]
