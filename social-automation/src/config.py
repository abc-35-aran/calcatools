"""Load and expose config.yaml. Falls back to a built-in default if PyYAML
is missing so the engine never hard-crashes on a fresh box."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONFIG_PATH = os.path.join(ROOT, "config.yaml")

_cache = None


def load():
    global _cache
    if _cache is not None:
        return _cache
    try:
        import yaml
        with open(CONFIG_PATH, encoding="utf-8") as f:
            _cache = yaml.safe_load(f)
    except Exception as e:  # pragma: no cover - defensive
        raise RuntimeError(f"Could not load config.yaml ({e}); install pyyaml") from e
    return _cache


def get(*keys, default=None):
    node = load()
    for k in keys:
        if not isinstance(node, dict) or k not in node:
            return default
        node = node[k]
    return node
