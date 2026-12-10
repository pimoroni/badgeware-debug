#!/usr/bin/env python3
import argparse
import ast
import builtins
import json
import keyword
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "drive" / "boards"
BOARDS = {"tufty": "Tufty 2350", "badger": "Badger 2350", "blinky": "Blinky 2350"}
BADGEWARE_MODULES = ("easing", "fetch", "wifi", "pimoroni", "board")
MICROPYTHON_MODULES = {"math", "time", "random", "os", "sys", "gc", "json", "machine", "struct", "re", "io", "network", "uasyncio", "requests", "urllib"}
PYTHON_BUILTINS = set(dir(builtins))
PLACEHOLDER = re.compile(r"\$\{\d+:([^}]*)\}")
CONTAINERS = ("Class", "Module")
OPERATORS = {
    "vec2": ("__add__", "__sub__", "__mul__", "__truediv__"),
    "mat3": ("__mul__",),
    "color": ("__add__", "__sub__", "__mul__"),
}
BUFFERS = {"image"}
MICROPYTHON_BUILTINS = """
micropython: Any
ptr8: Any
ptr16: Any
ptr32: Any

def const(value: Any) -> Any: ...
"""

DUMP = """
import { completionsFor } from %s;
const boards = %s;
console.log(JSON.stringify(Object.fromEntries(boards.map((board) => [board, completionsFor(board)]))));
"""


def load_completions(ide):
    module = (ide / "simulator" / "completions.js").resolve().as_uri()
    script = DUMP % (json.dumps(module), json.dumps(list(BOARDS)))
    result = subprocess.run(["node", "--input-type=module", "-e", script], check=True, capture_output=True, text=True)
    commit = subprocess.run(["git", "-C", str(ide), "rev-parse", "--short", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    return json.loads(result.stdout), commit


def is_name(text):
    return isinstance(text, str) and text.isidentifier() and not keyword.iskeyword(text)


def is_builtin(entry, members):
    label = entry["label"]
    if not is_name(label) or label in PYTHON_BUILTINS or label in BADGEWARE_MODULES or label in MICROPYTHON_MODULES:
        return False
    return entry["kind"] != "Module" or label in members


def group(members, owner, label):
    nested = members.get(f"{owner}.{label}")
    if nested is not None:
        return nested
    return members.get(label, []) if label != owner else []


def docstring(text, indent):
    text = (text or "").replace("\\", "\\\\").replace('"""', '\\"\\"\\"').strip()
    return f'{indent}"""{text}"""\n' if text else ""


def signature_parameters(label):
    try:
        function = ast.parse(f"def {label}: pass").body[0]
    except SyntaxError:
        return None
    arguments = function.args
    positional = arguments.posonlyargs + arguments.args
    defaults = [None] * (len(positional) - len(arguments.defaults)) + list(arguments.defaults)
    parts = [f"{argument.arg}: Any" + (" = ..." if default is not None else "") for argument, default in zip(positional, defaults, strict=True)]
    parts.append(f"*{arguments.vararg.arg if arguments.vararg else 'args'}: Any")
    parts += [f"{argument.arg}: Any" + (" = ..." if default is not None else "") for argument, default in zip(arguments.kwonlyargs, arguments.kw_defaults, strict=True)]
    parts.append(f"**{arguments.kwarg.arg if arguments.kwarg else 'kwargs'}: Any")
    return parts


def snippet_parameters(insert_text):
    names = []
    for index, placeholder in enumerate(PLACEHOLDER.findall(insert_text or "")):
        names.append(placeholder if is_name(placeholder) and placeholder not in names else f"arg{index + 1}")
    return [f"{name}: Any = ..." for name in names] + ["*args: Any", "**kwargs: Any"]


def parameter_lists(entry):
    signature = entry.get("signature")
    signatures = signature if isinstance(signature, list) else [signature] if signature else []
    lists = [parameters for parameters in (signature_parameters(item["label"]) for item in signatures) if parameters is not None]
    return lists or [snippet_parameters(entry.get("insertText"))]


def is_constructor(entry):
    return bool(entry.get("signature")) or (entry.get("insertText") or "").startswith(entry["label"] + "(")


def callable_label(entry):
    signature = entry.get("signature")
    if isinstance(signature, list):
        return " / ".join(item["label"] for item in signature)
    if signature:
        return signature["label"]
    return PLACEHOLDER.sub(lambda match: match.group(1), entry.get("insertText") or entry["label"])


def function_stub(entry, indent, static=False, name=None, method=False, returns="Any", doc=True):
    options = parameter_lists(entry)
    lines = []
    for parameters in options:
        if len(options) > 1:
            lines.append(f"{indent}@overload\n")
        if static:
            lines.append(f"{indent}@staticmethod\n")
        parameters = (["self"] if method else []) + parameters
        lines.append(f"{indent}def {name or entry['label']}({', '.join(parameters)}) -> {returns}:\n")
        lines.append((doc and docstring(entry.get("doc"), indent + "    ")) or f"{indent}    ...\n")
    return "".join(lines)


def attribute_stub(entry, indent):
    return f"{indent}{entry['label']}: Any\n" + docstring(entry.get("doc"), indent)


def class_stub(name, entries, members, indent="", constructor=None, seen=()):
    lines = [f"{indent}class {name}:\n"]
    if constructor is not None:
        lines.append(docstring(constructor.get("doc"), indent + "    "))
        if is_constructor(constructor):
            lines.append(function_stub(constructor, indent + "    ", name="__init__", method=True, returns="None", doc=False))
    if not indent:
        lines += [f"    def {operator}(self, other: Any) -> Any: ...\n" for operator in OPERATORS.get(name, ())]
        if name in BUFFERS:
            lines.append("    def __buffer__(self, flags: int, /) -> memoryview: ...\n")
    for entry in entries:
        if is_name(entry["label"]):
            lines.append(member_stub(entry, members, indent + "    ", name, static=True, seen=seen + (name,)))
    if len(lines) == 1 or lines[1:] == [""]:
        lines.append(f"{indent}    ...\n")
    return "".join(lines)


def member_stub(entry, members, indent, owner, static, seen=()):
    kind = entry["kind"]
    if kind in ("Method", "Function"):
        return function_stub(entry, indent, static=static)
    if kind in CONTAINERS and entry["label"] not in seen:
        return class_stub(entry["label"], group(members, owner, entry["label"]), members, indent, constructor=entry, seen=seen)
    return attribute_stub(entry, indent)


def header(text):
    return f'"""{text}"""\n\nfrom typing import Any, overload\n'


def detail_type(entry):
    return (entry.get("detail") or "").split("|")[0].strip()


def instance_groups(data):
    classes = {entry["label"] for entry in data["globals"] if entry["kind"] == "Class"}
    return {detail_type(entry)[1:]: entry["label"] for entry in data["globals"] if entry["kind"] == "Variable" and detail_type(entry)[1:] in classes}


def builtins_stub(data, board, commit):
    instances = instance_groups(data)
    members = dict(data["members"], **{name: data["members"].get(variable, []) for name, variable in instances.items() if name not in data["members"]})
    names = {entry["label"] for entry in data["globals"]}
    lines = [header(f"Badgeware globals for the {BOARDS[board]}, from badgeware-ide {commit} simulator/completions.js."), MICROPYTHON_BUILTINS]
    for entry in data["globals"]:
        if not is_builtin(entry, members):
            continue
        label = entry["label"]
        lines.append("\n")
        if entry["kind"] == "Variable":
            type_name = detail_type(entry) if is_name(detail_type(entry)) else f"_{label}"
            type_name = type_name[1:] if instances.get(type_name[1:]) == label else type_name
            if type_name not in names:
                lines.append(class_stub(type_name, members.get(label, []), members) + "\n")
            lines.append(f"{label}: {type_name}\n" + docstring(entry.get("doc"), ""))
        elif entry["kind"] in CONTAINERS:
            lines.append(class_stub(label, members.get(label, []), members, constructor=entry))
        elif entry["kind"] == "Function":
            lines.append(function_stub(entry, ""))
        else:
            lines.append(attribute_stub(entry, ""))
    return "".join(lines)


def module_stub(name, data, commit):
    members = data["members"]
    lines = [header(f"Badgeware {name} module, from badgeware-ide {commit} simulator/completions.js.")]
    for entry in members.get(name, []):
        if is_name(entry["label"]):
            lines.append("\n" + member_stub(entry, members, "", name, static=False))
    return "".join(lines)


def bullet(text, doc, detail=""):
    return f"- `{text}`{detail}" + (f": {doc}" if doc else "") + "\n"


def markdown_members(entries, members, owner, depth, seen=()):
    lines = []
    for entry in entries:
        label = entry["label"]
        nested = group(members, owner, label) if entry["kind"] in CONTAINERS and label not in seen else []
        if nested:
            lines.append(f"\n{'#' * depth} {owner}.{label}\n\n")
            if is_constructor(entry):
                lines.append(f"`{callable_label(entry)}`\n\n")
            lines.append(f"{entry.get('doc', '')}\n\n")
            lines += markdown_members(nested, members, label, min(depth + 1, 6), seen + (owner,))
            lines.append("\n")
        else:
            text = callable_label(entry) if entry["kind"] in ("Method", "Function") or entry["kind"] in CONTAINERS and is_constructor(entry) else label
            lines.append(bullet(text, entry.get("doc")))
    return lines


def api_markdown(data, board, commit):
    members = data["members"]
    globals_ = [entry for entry in data["globals"] if is_builtin(entry, members)]
    lines = [
        f"# Badgeware API: {BOARDS[board]}\n\n",
        f"Generated from the Badgeware IDE's completions (badgeware-ide {commit}). ",
        "Everything under Built in is available in every app without an import.\n\n",
        "## Built in\n\n",
    ]
    for entry in globals_:
        if entry["kind"] not in (*CONTAINERS, "Variable"):
            text = callable_label(entry) if entry["kind"] == "Function" else entry["label"]
            detail = f" ({entry['detail']})" if entry["kind"] == "Constant" and entry.get("detail") else ""
            lines.append(bullet(text, entry.get("doc"), detail))
    for entry in globals_:
        if entry["kind"] in (*CONTAINERS, "Variable"):
            detail = f" ({entry['detail']})" if entry["kind"] == "Variable" and entry.get("detail") else ""
            lines.append(f"\n### {entry['label']}{detail}\n\n")
            if entry["kind"] == "Class" and is_constructor(entry):
                lines.append(f"`{callable_label(entry)}`\n\n")
            if entry.get("doc"):
                lines.append(f"{entry['doc']}\n\n")
            lines += markdown_members(members.get(entry["label"], []), members, entry["label"], 4)
    lines.append("\n## Badgeware modules\n\nImport these, for example `import fetch`.\n")
    for name in BADGEWARE_MODULES:
        if name in members:
            lines.append(f"\n### {name}\n\n")
            lines += markdown_members(members[name], members, name, 4)
    lines.append("\n## MicroPython modules\n\nThe parts of MicroPython's own modules that the IDE completes. Import them as usual.\n")
    for entry in data["globals"]:
        if entry["label"] in MICROPYTHON_MODULES and entry["label"] in members:
            lines.append(f"\n### {entry['label']}\n\n")
            lines += markdown_members(members[entry["label"]], members, entry["label"], 4)
    return re.sub(r"\n{3,}", "\n\n", "".join(lines))


def generate(completions, commit, output):
    for board in BOARDS:
        data = completions[board]
        stubs = output / board / "stubs"
        stubs.mkdir(parents=True, exist_ok=True)
        (stubs / "__builtins__.pyi").write_text(builtins_stub(data, board, commit))
        for name in BADGEWARE_MODULES:
            if name in data["members"]:
                (stubs / f"{name}.pyi").write_text(module_stub(name, data, commit))
        (output / board / "api.md").write_text(api_markdown(data, board, commit))


def main():
    parser = argparse.ArgumentParser(description="Generate type stubs and an API reference for each badge from the Badgeware IDE's completions")
    parser.add_argument("ide", type=pathlib.Path, help="badgeware-ide checkout")
    parser.add_argument("--output", type=pathlib.Path, default=OUTPUT)
    args = parser.parse_args()
    completions, commit = load_completions(args.ide)
    generate(completions, commit, args.output)
    print(f"stubs: wrote {', '.join(BOARDS)} from badgeware-ide {commit}")


if __name__ == "__main__":
    main()
