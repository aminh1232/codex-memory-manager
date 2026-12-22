"""Local project files. No network calls or background processes."""

import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

START = "<!-- cmm:begin -->"
END = "<!-- cmm:end -->"


def replace(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(data)
    try:
        if path.exists():
            tmp.chmod(path.stat().st_mode & 0o777)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def set_agents(old, text):
    if START in text or END in text:
        raise ValueError("Reserved instruction marker")
    newline = "\r\n" if b"\r\n" in old else "\n"
    block = newline.join([START, *text.splitlines(), END]).encode()
    begin, end = START.encode(), END.encode()
    if begin not in old and end not in old:
        return old + (newline.encode() * 2 if old else b"") + block + newline.encode()
    if old.count(begin) != 1 or old.count(end) != 1 or old.index(begin) > old.index(end):
        raise ValueError("Ambiguous AGENTS.md markers; file unchanged")
    return old[:old.index(begin)] + block + old[old.index(end) + len(end):]


def run(root, topic, action, value=None):
    if not root.is_dir():
        raise ValueError("Project directory does not exist")
    folder = root if topic == "agents" else root / ".cmm"
    name = "AGENTS.md" if topic == "agents" else topic + ".md"
    path = folder / name
    for part in (folder, path):
        if part.is_symlink() or (part.exists() and
                                 getattr(part.lstat(), "st_file_attributes", 0) & 1024):
            raise ValueError("Linked paths are not supported")
    old = path.read_bytes() if path.exists() else b""
    if action == "show":
        return old.decode("utf-8-sig").rstrip("\r\n")
    if not value or not value.strip():
        raise ValueError("Text cannot be empty")
    text = value.strip()
    if topic == "agents":
        data = set_agents(old, text)
    elif action == "add":
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        data = old + (b"\n" if old and not old.endswith(b"\n") else b"")
        data += f"- {stamp} {text}\n".encode()
    else:
        data = (text + "\n").encode()
    if folder != root:
        folder.mkdir(mode=0o700, exist_ok=True)
        ignore = folder / ".gitignore"
        if not os.path.lexists(ignore):
            with ignore.open("x", encoding="utf-8") as stream:
                stream.write("*\n")
    replace(path, data)
    return f"Saved {path.relative_to(root)}"
