"""CLI entry point matching EC3204 demo requirements."""
from pathlib import Path
import argparse
import json
import sys
from compiler.errors import CompileError
from compiler.lexer import tokenize
from compiler.parser import parse
from compiler.ast_nodes import describe_ast
from compiler.semantic import validate, describe_semantic
from compiler.ir import generate_ir

ROOT = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser(description="Wave2Synth Lite SynthIR compiler")
    ap.add_argument("--phase", required=True, choices=("lex", "parse", "sema", "ir"))
    ap.add_argument("source_file")
    args = ap.parse_args()
    filename = args.source_file
    try:
        text = Path(filename).read_text(encoding="utf-8")
        tokens = tokenize(text)
        if args.phase == "lex":
            for t in tokens:
                print(f"{t.kind:<13} {t.text!r:<23} line={t.line} col={t.column}")
            return 0
        tree = parse(tokens)
        if args.phase == "parse":
            print(describe_ast(tree))
            return 0
        validated = validate(tree, ROOT)
        if args.phase == "sema":
            print(describe_semantic(validated))
            return 0
        print(json.dumps(generate_ir(validated), ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError) as e:
        print(CompileError("IO001", f"cannot read input file: {e}").format(filename), file=sys.stderr)
        return 2
    except CompileError as e:
        print(e.format(filename), file=sys.stderr)
        return 2
    except Exception as e:
        print(f"internal compiler error: {type(e).__name__}: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
