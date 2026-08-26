from tree_sitter import Node
from dataclasses import dataclass
from typing import Iterable

@dataclass
class SymbolDef:
    kind: str
    name: str
    signature: str
    docstring: str | None
    start_line: int
    end_line: int
    parents: list[str]

def _text(src: bytes, node: Node) -> str:
    return src[node.start_byte:node.end_byte].decode("utf-8","ignore")

def _docstring(src: bytes, node: Node) -> str | None:
    for ch in node.children:
        if ch.type == "block":
            for g in ch.children:
                if g.type == "expression_statement" and g.child_count==1 and g.children[0].type=="string":
                    return _text(src, g.children[0]).strip('\'"')
    return None

def _func_sig(src: bytes, node: Node) -> str:
    return _text(src, node).split(":\n",1)[0]

def extract_symbols(src: str, root: Node) -> Iterable[SymbolDef]:
    src_b = src.encode()
    stack = [root]
    parents: list[str] = []
    while stack:
        n = stack.pop()
        if n.type == "function_definition":
            name = None
            for ch in n.children:
                if ch.type == "identifier":
                    name = _text(src_b, ch)
                    break
            if name:
                yield SymbolDef(
                    kind="func", name=".".join([*parents, name]) if parents else name,
                    signature=_func_sig(src_b, n), docstring=_docstring(src_b, n),
                    start_line=n.start_point[0]+1, end_line=n.end_point[0]+1, parents=parents.copy()
                )
        elif n.type == "class_definition":
            name = None
            for ch in n.children:
                if ch.type == "identifier":
                    name = _text(src_b, ch)
                    break
            if name:
                yield SymbolDef(
                    kind="class", name=".".join([*parents, name]) if parents else name,
                    signature=f"class {name}", docstring=_docstring(src_b, n),
                    start_line=n.start_point[0]+1, end_line=n.end_point[0]+1, parents=parents.copy()
                )
                parents.append(name)
                for ch in reversed(n.children): stack.append(ch)
                parents.pop()
                continue
        for ch in reversed(n.children): stack.append(ch)
