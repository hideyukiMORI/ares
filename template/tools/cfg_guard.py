"""Check reserved identifiers and external source attributes before macro expansion."""
import re

RAW = re.compile(r'(?:br|cr|r)(#*)"')
CHAR = re.compile(r"""b?'(?:[^'\\\n]|\\(?:x[0-9a-fA-F]{2}|u\{[0-9a-fA-F_]+\}|.))'""")
TOKEN = re.compile(r"(?:r#)?\w+|::|.", re.DOTALL)


def tokens(source):
    i = 0
    while i < len(source):
        if source[i].isspace():
            i += 1
        elif source.startswith("//", i):
            end = source.find("\n", i)
            i = len(source) if end < 0 else end + 1
        elif source.startswith("/*", i):
            depth = 1
            i += 2
            while depth:
                if i >= len(source):
                    raise ValueError("unterminated block comment")
                if source.startswith("/*", i):
                    depth += 1
                    i += 2
                elif source.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
        elif raw := RAW.match(source, i):
            delimiter = '"' + raw[1]
            end = source.find(delimiter, raw.end())
            if end < 0:
                raise ValueError("unterminated raw string")
            i = end + len(delimiter)
        elif source[i] == '"' or source.startswith(('b"', 'c"'), i):
            i += 1 if source[i] == '"' else 2
            while i < len(source) and source[i] != '"':
                i += 2 if source[i] == "\\" else 1
            if i >= len(source):
                raise ValueError("unterminated string")
            i += 1
        elif char := CHAR.match(source, i):
            i = char.end()
        else:
            token = TOKEN.match(source, i)
            yield token[0].removeprefix("r#"), i
            i = token.end()


def violation(source):
    """Return (rule, line) for the first forbidden token outside literals."""
    previous = before = ""
    pending = None
    groups = []
    for word, offset in tokens(source):
        if pending is not None and word != "::":
            return "reserved clippy", source.count("\n", 0, pending) + 1
        pending = offset if word == "clippy" and previous != "::" else None
        if word == "include":
            return "reserved include", source.count("\n", 0, offset) + 1
        # At the start of an attribute or an extra cfg_attr argument, path
        # selects a module source. Ordinary path bindings and cfg keys are fine.
        if word == "path" and groups and (
            (groups[-1] == "attribute" and previous == "[")
            or (groups[-1] == "cfg_attr" and previous == ",")
        ):
            return "path attribute", source.count("\n", 0, offset) + 1
        if word in ("[", "(", "{"):
            if word == "[" and (previous == "#" or (before == "#" and previous == "!")):
                groups.append("attribute")
            elif previous == "cfg_attr" and groups and groups[-1] in ("attribute", "cfg_attr"):
                groups.append("cfg_attr")
            else:
                groups.append("other")
        elif word in ("]", ")", "}") and groups:
            groups.pop()
        before, previous = previous, word
    if pending is not None:
        return "reserved clippy", source.count("\n", 0, pending) + 1
    return None
