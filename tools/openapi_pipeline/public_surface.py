"""Compare generated Python contracts before replacing the installed public surface."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path

from .errors import PipelineError

Function = ast.FunctionDef | ast.AsyncFunctionDef


@dataclass
class Signature:
    positional: tuple[str, ...]
    named: set[str]
    required: set[str]
    defaults: dict[str, str]
    inputs: dict[str, set[str]]
    output: set[str]
    vararg: bool
    kwarg: bool
    asynchronous: bool

    @classmethod
    def read(cls, node: Function) -> Signature:
        args = node.args
        pos = tuple(a.arg for a in [*args.posonlyargs, *args.args])
        optional = {
            name: ast.unparse(value)
            for name, value in zip(reversed(pos), reversed(args.defaults), strict=False)
        }
        kwonly = {a.arg for a in args.kwonlyargs}
        optional.update(
            {
                a.arg: ast.unparse(v)
                for a, v in zip(args.kwonlyargs, args.kw_defaults, strict=True)
                if v is not None
            }
        )
        return cls(
            pos,
            {a.arg for a in args.args} | kwonly,
            (set(pos) | kwonly) - optional.keys(),
            optional,
            {
                a.arg: _types(a.annotation)
                for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]
            },
            _types(node.returns),
            args.vararg is not None,
            args.kwarg is not None,
            isinstance(node, ast.AsyncFunctionDef),
        )

    def accepts(self, old: Signature) -> bool:
        return (
            self.positional[: len(old.positional)] == old.positional
            and old.named <= self.named
            and self.required <= old.required
            and old.defaults.items() <= self.defaults.items()
            and all(
                "Any" in self.inputs.get(n, set()) or t <= self.inputs.get(n, set())
                for n, t in old.inputs.items()
            )
            and ("Any" in old.output or "Any" in self.output or old.output <= self.output)
            and (not old.vararg or self.vararg)
            and (not old.kwarg or self.kwarg)
            and self.asynchronous == old.asynchronous
        )


def _types(node: ast.expr | None) -> set[str]:
    if node is None:
        return {"Any"}
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return _types(node.left) | _types(node.right)
    if isinstance(node, ast.Subscript):
        kind = ast.unparse(node.value)
        children = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
        if kind == "Annotated":
            return _types(children[0])
        if kind == "Optional":
            return {"None"} | _types(children[0])
        if kind == "Union":
            return set().union(*(_types(arg) for arg in children))
    return {ast.unparse(node)}


@dataclass
class ModelField:
    alias: str
    required: bool
    types: set[str]


@dataclass
class PublicClass:
    methods: dict[str, Signature] = field(default_factory=dict)
    fields: dict[str, ModelField] = field(default_factory=dict)
    enum: dict[str, str] = field(default_factory=dict)

    @classmethod
    def read(cls, node: ast.ClassDef) -> PublicClass:
        public = cls()
        is_enum = any(ast.unparse(base) == "Enum" for base in node.bases)
        for member in node.body:
            if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if member.name == "__init__" or not member.name.startswith("_"):
                    public.methods[member.name] = Signature.read(member)
            elif isinstance(member, ast.AnnAssign) and isinstance(member.target, ast.Name):
                name = member.target.id
                if name.startswith("_") or ast.unparse(member.annotation).startswith("ClassVar["):
                    continue
                alias = name
                value = member.value
                required = value is None
                if isinstance(value, ast.Call) and ast.unparse(value.func) == "Field":
                    keywords = {kw.arg: kw.value for kw in value.keywords}
                    default = value.args[0] if value.args else keywords.get("default")
                    required = "default_factory" not in keywords and (
                        default is None
                        or (isinstance(default, ast.Constant) and default.value is Ellipsis)
                    )
                    wire_name = keywords.get("alias")
                    if isinstance(wire_name, ast.Constant) and isinstance(wire_name.value, str):
                        alias = wire_name.value
                public.fields[name] = ModelField(alias, required, _types(member.annotation))
            elif is_enum and isinstance(member, ast.Assign):
                for target in member.targets:
                    if isinstance(target, ast.Name) and not target.id.startswith("_"):
                        public.enum[target.id] = ast.unparse(member.value)
        return public

    def losses(self, new: PublicClass) -> list[str]:
        lost = []
        for name, method in self.methods.items():
            if name not in new.methods or not new.methods[name].accepts(method):
                lost.append(f"{name} (call signature)")
        for name, value in self.fields.items():
            other = new.fields.get(name)
            if other is None or other.alias != value.alias or not value.types <= other.types:
                lost.append(f"{name} (model field, input types or JSON alias)")
        for name, value in new.fields.items():
            if value.required and (name not in self.fields or not self.fields[name].required):
                lost.append(f"{name} (new required field)")
        for name, literal in self.enum.items():
            if new.enum.get(name) != literal:
                lost.append(f"{name} (enum value)")
        return lost


class _Package:
    """Resolve inherited generated members without importing a package under construction."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.modules: dict[Path, ast.Module] = {}
        self.classes: dict[tuple[Path, str], PublicClass] = {}

    def module(self, path: Path) -> ast.Module:
        if path not in self.modules:
            self.modules[path] = ast.parse(path.read_bytes())
        return self.modules[path]

    def public_class(self, path: Path, node: ast.ClassDef) -> PublicClass:
        key = (path, node.name)
        if key in self.classes:
            return self.classes[key]
        result = self.classes[key] = PublicClass()
        body = self.module(path).body
        local = {member.name: member for member in body if isinstance(member, ast.ClassDef)}
        imports = {
            alias.asname or alias.name: (
                self.root.joinpath(*imp.module.split(".")[1:]).with_suffix(".py"),
                alias.name,
            )
            for imp in body
            if isinstance(imp, ast.ImportFrom)
            and imp.module
            and imp.module.startswith("iikocloud_client.")
            for alias in imp.names
        }
        members = []
        for base in reversed(node.bases):
            if not isinstance(base, ast.Name):
                continue
            if base.id in local:
                members.append(self.public_class(path, local[base.id]))
            elif base.id in imports:
                source, name = imports[base.id]
                if source.is_file():
                    for parent in self.module(source).body:
                        if isinstance(parent, ast.ClassDef) and parent.name == name:
                            members.append(self.public_class(source, parent))
                            break
        members.append(PublicClass.read(node))
        for cls in members:
            result.fields.update(cls.fields)
            result.methods.update(cls.methods)
            result.enum.update(cls.enum)
        return result


def _exports(module: ast.Module) -> set[str]:
    result: set[str] = set()
    for node in module.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets
        ):
            return set(ast.literal_eval(node.value))
        if (
            isinstance(node, ast.ImportFrom)
            and node.module
            and node.module.startswith("iikocloud_client.")
        ):
            result.update(name.asname or name.name for name in node.names)
    return result


def compare_public_surface(previous_package: Path, candidate_package: Path) -> None:
    """Reject loss of previously importable modules, models, exports or call conventions."""
    previous, proposed = _Package(previous_package), _Package(candidate_package)
    problems = []
    for directory in (Path("."), Path("api"), Path("models")):
        for path in sorted((previous_package / directory).glob("*.py")):
            relative = path.relative_to(previous_package)
            candidate = candidate_package / relative
            if not candidate.is_file():
                problems.append(f"{relative} (module removed)")
                continue
            old_bytes, new_bytes = path.read_bytes(), candidate.read_bytes()
            if old_bytes == new_bytes:
                continue
            old, new = previous.module(path), proposed.module(candidate)
            if path.name == "__init__.py":
                problems.extend(
                    f"{relative}: missing export {name}"
                    for name in sorted(_exports(old) - _exports(new))
                )
            new_classes = {node.name: node for node in new.body if isinstance(node, ast.ClassDef)}
            for node in old.body:
                if not isinstance(node, ast.ClassDef) or node.name.startswith("_"):
                    continue
                if node.name not in new_classes:
                    problems.append(f"{relative}: {node.name} (class removed)")
                    continue
                lost = previous.public_class(path, node).losses(
                    proposed.public_class(candidate, new_classes[node.name])
                )
                problems.extend(f"{relative}: {node.name}.{member}" for member in lost)
    if problems:
        raise PipelineError("Incompatible generated Python API:\n" + "\n".join(problems))
