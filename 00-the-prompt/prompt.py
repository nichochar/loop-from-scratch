"""Level 00: a single prompt. The opposite of a loop.

Usage:
    python prompt.py "your task here"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _lib.agent import call


SYSTEM = "You are a helpful coding assistant. Be terse."


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python prompt.py 'your task'")
        return 1

    task = " ".join(sys.argv[1:])
    print(f"[user]\n{task}\n")

    reply = call(system=SYSTEM, user=task)

    print(f"[assistant]\n{reply.text}\n")
    print(f"[cost] in={reply.input_tokens} out={reply.output_tokens} ~${reply.usd:.5f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
