"""Command-line entry point for rendering IR JSON."""
import argparse
import json
from pathlib import Path

from . import AudioGenerationError, generate_audio


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ir_file", type=Path)
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()
    try:
        ir = json.loads(args.ir_file.read_text(encoding="utf-8-sig"))
        if not isinstance(ir, dict):
            raise AudioGenerationError("IR JSON must contain an object")
        result = generate_audio(ir, args.project_root, args.output_dir)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Audio generation failed: {exc}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
