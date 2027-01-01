"""Read the existing site graph. All relationships come from the site data."""
import json
from pathlib import Path

_GRAPH = json.loads(Path(__file__).with_name("graph.json").read_text("utf8"))
_NODES = _GRAPH["nodes"]
_BY_PATH = {node["path"]: key for key, node in _NODES.items()}
_ADJACENT = {key: [] for key in _NODES}
for _edge in _GRAPH["edges"]:
    _ADJACENT[_edge["from"]].append(_edge)
    _ADJACENT[_edge["to"]].append(_edge)


def _keys(edge):
    return (edge["from"], edge["to"], *edge.get("sources", []))


def linked_sources(paths):
    """The selected page and its immediate neighbors, without recursively walking the site."""
    result = dict.fromkeys(paths)
    for path in paths:
        for edge in _ADJACENT.get(_BY_PATH.get(path), []):
            for key in _keys(edge):
                result[_NODES[key]["path"]] = None
    return list(result)


def related_graph(passages, focus=()):
    """Include only nodes backed by supplied passages and the links between them."""
    matches = [_BY_PATH[p["link"]] for p in passages if p["link"] in _BY_PATH]
    if not matches:
        return ""
    available = set(matches)
    seeds = dict.fromkeys([matches[0], *(_BY_PATH.get(path) for path in focus)])
    nodes, edges = {}, []
    for first in seeds:
        if first not in available:
            continue
        nodes[first] = _NODES[first]
        for edge in _ADJACENT[first]:
            keys = _keys(edge)
            if available.issuperset(keys) and edge not in edges:
                edges.append(edge)
                for key in keys:
                    nodes[key] = _NODES[key]
    return json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False, separators=(",", ":"))
