import importlib

RANKERS = ["bm25", "graph", "nrag", "llm_tree"]


def load(name):
    """Import rankers.<name>. Return None, with a warning, if it is missing or broken."""
    try:
        return importlib.import_module(f"rankers.{name}")
    except Exception as exc:
        print(f"warning: skipping ranker '{name}': {type(exc).__name__}: {exc}")
        return None
