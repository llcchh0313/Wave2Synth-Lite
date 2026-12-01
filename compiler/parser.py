"""Recursive-descent parser for nested SynthIR patch/blocks/assignments."""
from .lexer import Token
from .ast_nodes import Assignment, Block, Patch
from .errors import CompileError

class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def accept(self, kind: str) -> Token | None:
        if self.peek().kind == kind:
            result = self.peek()
            self.pos += 1
            return result
        return None

    def expect(self, kind: str) -> Token:
        tok = self.accept(kind)
        if tok is None:
            actual = self.peek()
            raise CompileError("SYN001", f"expected {kind}, got {actual.kind} {actual.text!r}", actual.line, actual.column)
        return tok

    def assignment(self) -> Assignment:
        name = self.expect("IDENT")
        self.expect("ASSIGN")
        t = self.peek()
        if t.kind not in {"IDENT", "STRING", "NUMBER", "NUMBER_UNIT"}:
            raise CompileError("SYN001", f"expected a value, got {t.kind}", t.line, t.column)
        self.pos += 1
        self.expect("SEMICOLON")
        return Assignment(name, t)

    def block(self) -> Block:
        kind = self.peek()
        self.pos += 1
        name = self.expect("IDENT")
        self.expect("LBRACE")
        properties: list[Assignment] = []
        while self.peek().kind not in {"RBRACE", "EOF"}:
            properties.append(self.assignment())
        self.expect("RBRACE")
        return Block(kind, name, properties)

    def parse(self) -> Patch:
        self.expect("PATCH")
        name = self.expect("STRING")
        self.expect("LBRACE")
        blocks: list[Block] = []
        properties: list[Assignment] = []
        while self.peek().kind not in {"RBRACE", "EOF"}:
            kind = self.peek().kind
            if kind in {"OSCILLATOR", "ENVELOPE"}:
                blocks.append(self.block())
            elif kind == "IDENT":
                properties.append(self.assignment())
            else:
                t = self.peek()
                raise CompileError("SYN001", f"unexpected {t.kind} inside patch", t.line, t.column)
        self.expect("RBRACE")
        self.expect("EOF")
        return Patch(name, blocks, properties)


def parse(tokens: list[Token]) -> Patch:
    return Parser(tokens).parse()
