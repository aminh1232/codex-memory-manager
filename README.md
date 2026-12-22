# Codex Memory Manager

A small CLI for keeping project instructions, notes, change history, and the
latest work handover in plain text. Runs locally with Python 3.11+ and the
standard library. No installation or API key is required.

## Quick start

Run these commands from the repository directory. Replace `python` with
`py -3` on Windows if needed.

```sh
python -m codex_memory --help
python -m codex_memory agents set "Run the CLI tests before committing."
python -m codex_memory agents show
python -m codex_memory memory add "The CLI uses only the Python standard library."
python -m codex_memory memory show
python -m codex_memory log add "Added work state commands."
python -m codex_memory log show
python -m codex_memory state save "Next step: review the CLI documentation."
python -m codex_memory state show
```

Commands target the current directory by default. To work on another existing
project, put `--root` before the command. Use `-` to read multiline text from
standard input.

```sh
python -m codex_memory --root ../my-project state save - < handover.txt
python -m codex_memory --root ../my-project state show
```

The redirection example uses a POSIX shell. In PowerShell, pipe
`Get-Content -Raw handover.txt` into the save command instead.

## Storage and privacy

| Command | File | Write behavior |
| --- | --- | --- |
| agents set | AGENTS.md | Updates only the block between `<!-- cmm:begin -->` and `<!-- cmm:end -->`. Creates it if missing. |
| memory add | .cmm/memory.md | Appends a UTC timestamp and note. |
| log add | .cmm/log.md | Appends a UTC timestamp and change. |
| state save | .cmm/state.md | Replaces the previous handover. |

Each command group supports `show`. Missing files produce empty output.
Use UTF-8 files and one writer at a time. Invalid instruction markers stop
the update without changing the file.

Review AGENTS.md before committing it. The CLI creates a local Git ignore
file inside .cmm. Files are unencrypted, and Git ignores do not protect
already tracked files. Keep credentials and private data out of all inputs.

## Tests

```sh
python -S -m unittest discover -s tests -v
```

Tests run the CLI in separate Python processes against temporary directories.

## License

[MIT](LICENSE)
