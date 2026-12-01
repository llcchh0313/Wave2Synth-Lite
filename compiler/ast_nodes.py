"""Small, stable AST contract for SynthIR parser and semantic checker."""
from dataclasses import dataclass
from .lexer import Token

@dataclass(frozen=True)
class Assignment:
    name: Token
    value: Token

@dataclass(frozen=True)
class Block:
    kind: Token
    name: Token
    assignments: list[Assignment]

@dataclass(frozen=True)
class Patch:
    name: Token
    blocks: list[Block]
    assignments: list[Assignment]


def describe_ast(patch: Patch) -> str:
    lines = [f"Patch({patch.name.value!r})"]
    for block in patch.blocks:
        lines.append(f"  {block.kind.text} {block.name.text}")
        for a in block.assignments:
            lines.append(f"    {a.name.text} = {a.value.text}")
    for a in patch.assignments:
        lines.append(f"  {a.name.text} = {a.value.text}")
    return "\n".join(lines)
