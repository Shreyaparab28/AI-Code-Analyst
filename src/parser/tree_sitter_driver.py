# src/parser/tree_sitter_driver.py
from tree_sitter import Parser

def python_parser() -> Parser:
    """
    Build a Python parser using either:
    - tree_sitter_languages (prebuilt grammars), or
    - tree_sitter_python wheel fallback.

    Keeps things working on Windows without compiling .so/.dll.
    """
    p = Parser()
    # Preferred: prebuilt grammars
    try:
        from tree_sitter_languages import get_language
        p.set_language(get_language("python"))
        return p
    except Exception:
        # Fallback: wheel-supplied language object
        try:
            from tree_sitter_python import language as ts_lang
            p.set_language(ts_lang())
            return p
        except Exception as e:
            raise RuntimeError(
                "Could not initialize Python grammar. "
                "Install either 'tree_sitter_languages' or 'tree_sitter_python'."
            ) from e
