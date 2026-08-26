# src/mini/step1_parse.py
# top of src/mini/step1_parse.py
import warnings; warnings.filterwarnings("ignore", category=FutureWarning, module="tree_sitter")

from tree_sitter import Parser
from pathlib import Path
from typing import List, Dict

def _python_language():
    from tree_sitter_languages import get_language
    return get_language("python")

def _parser() -> Parser:
    p = Parser()
    p.set_language(_python_language())
    return p

def _node_text(src: bytes, node) -> str:
    return src[node.start_byte:node.end_byte].decode("utf-8", "ignore")

def _find_docstring(src: bytes, node) -> str | None:
    for ch in node.children:
        if ch.type == "block":
            for gc in ch.children:
                if gc.type == "expression_statement" and gc.child_count == 1 and gc.children[0].type == "string":
                    t = _node_text(src, gc.children[0])
                    return t.strip('\'"')
    return None

def _signature_for_function(src: bytes, node) -> str:
    text = _node_text(src, node)
    return text.split()[0]

def parse_python_file(path: str) -> List[Dict]:
    src_b = Path(path).read_bytes()
    parser = _parser()
    tree = parser.parse(src_b)
    root = tree.root_node

    results: List[Dict] = []
    stack = [root]
    parents: list[str] = []
    while stack:
        n = stack.pop()
        if n.type == "function_definition":
            name = None
            for ch in n.children:
                if ch.type == "identifier":
                    name = _node_text(src_b, ch); break
            if name:
                results.append({
                    "kind": "func",
                    "name": ".".join([*parents, name]) if parents else name,
                    "signature": _signature_for_function(src_b, n),
                    "start_line": n.start_point[0]+1,
                    "end_line": n.end_point[0]+1,
                    "docstring": _find_docstring(src_b, n),
                    "parents": parents.copy()
                })
        elif n.type == "class_definition":
            name = None
            for ch in n.children:
                if ch.type == "identifier":
                    name = _node_text(src_b, ch); break
            if name:
                results.append({
                    "kind": "class",
                    "name": ".".join([*parents, name]) if parents else name,
                    "signature": f"class {name}",
                    "start_line": n.start_point[0]+1,
                    "end_line": n.end_point[0]+1,
                    "docstring": _find_docstring(src_b, n),
                    "parents": parents.copy()
                })
                parents.append(name)
                for ch in reversed(n.children): stack.append(ch)
                parents.pop()
                continue
        for ch in reversed(n.children): stack.append(ch)
    return results

if __name__ == "__main__":
    import sys, json
    if len(sys.argv) < 2:
        print("Usage: python -m src.mini.step1_parse path\\to\\file.py"); sys.exit(1)
    print(json.dumps(parse_python_file(sys.argv[1]), indent=2))
