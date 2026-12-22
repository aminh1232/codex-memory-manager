"""Command line interface."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .project import run


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cmm", description="Manage local project memory")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project directory")
    commands = parser.add_subparsers(dest="topic", required=True)
    for topic, verb, description in [
        ("agents", "set", "Update the managed block in AGENTS.md"),
        ("memory", "add", "Append a project note"),
        ("log", "add", "Append a change to the journal"),
        ("state", "save", "Replace the latest work handover"),
    ]:
        command = commands.add_parser(topic, help=description)
        actions = command.add_subparsers(dest="action", required=True)
        actions.add_parser("show", help="Read existing text")
        edit = actions.add_parser(verb, help=description)
        edit.add_argument("text", help="Text to save or - for standard input")
    args = parser.parse_args(argv)
    try:
        text = getattr(args, "text", None)
        if text == "-":
            text = sys.stdin.read()
        print(run(args.root.resolve(), args.topic, args.action, text))
    except (ValueError, OSError) as error:
        print(f"cmm: {error}", file=sys.stderr)
        return 1
    return 0
