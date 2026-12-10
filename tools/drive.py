#!/usr/bin/env python3
import argparse
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

BOARDS = {
    "tufty": {"model": "tufty2350", "name": "Tufty 2350", "shop": "https://shop.pimoroni.com/products/tufty-2350"},
    "badger": {"model": "badger2350", "name": "Badger 2350", "shop": "https://shop.pimoroni.com/products/badger-2350"},
    "blinky": {"model": "blinky2350", "name": "Blinky 2350", "shop": "https://shop.pimoroni.com/products/blinky-2350"},
}

TEMPLATE_SUFFIXES = {".html", ".md", ".txt", ".json", ".py"}
SKIP_NAMES = {"__pycache__", ".DS_Store"}


class ManifestError(Exception):
    pass


def tokens(board, version):
    info = BOARDS[board]
    return {
        "BOARD": board,
        "MODEL": info["model"],
        "NAME": info["name"],
        "SHOP": info["shop"],
        "VOLUME": board.upper(),
        "VERSION": version,
    }


def parse_manifest(path, board):
    entries = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.replace("$(BOARD)", board).split()
        if len(parts) != 2:
            raise ManifestError(f"{path}:{number}: expected a destination and a source")
        destination, source = parts
        if destination.startswith("/") or ".." in destination.split("/"):
            raise ManifestError(f"{path}:{number}: destination must be relative to the drive root")
        if destination.endswith("/") != source.endswith("/"):
            raise ManifestError(f"{path}:{number}: a directory maps to a directory, both ending in /")
        entries.append((destination, (path.parent / source).resolve(), f"{path}:{number}"))
    return entries


def expand(entries):
    files = {}
    for destination, source, where in entries:
        if destination.endswith("/"):
            if not source.is_dir():
                raise ManifestError(f"{where}: {source} is not a directory")
            for path in sorted(source.rglob("*")):
                relative = path.relative_to(source)
                if path.is_file() and not SKIP_NAMES.intersection(relative.parts):
                    files[destination + relative.as_posix()] = path
        else:
            if not source.is_file():
                raise ManifestError(f"{where}: {source} is not a file")
            files[destination] = source
    return files


def render(source, values):
    data = source.read_bytes()
    if source.suffix not in TEMPLATE_SUFFIXES:
        return data
    text = data.decode("utf-8")
    for name, value in values.items():
        text = text.replace(f"@{name}@", value)
    return text.encode("utf-8")


def stage(files, values, output):
    if output.exists():
        shutil.rmtree(output)
    for destination, source in sorted(files.items()):
        target = output / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(render(source, values))


def depfile_path(path):
    return str(path).replace("\\", "/").replace(" ", "\\ ")


def write_depfile(path, target, inputs):
    dependencies = " \\\n  ".join(depfile_path(item) for item in sorted(set(inputs)))
    path.write_text(f"{depfile_path(target)}: \\\n  {dependencies}\n")


def main():
    parser = argparse.ArgumentParser(description="Stage the files listed in drive manifests for the badge's read-only USB drive")
    parser.add_argument("board", choices=sorted(BOARDS))
    parser.add_argument("manifests", nargs="+", type=pathlib.Path)
    parser.add_argument("--version", default="unknown", help="firmware version shown on the drive")
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--depfile", type=pathlib.Path, help="write a Makefile depfile for --target")
    parser.add_argument("--target", type=pathlib.Path, help="the file the depfile describes")
    args = parser.parse_args()

    try:
        entries = [entry for manifest in args.manifests for entry in parse_manifest(manifest.resolve(), args.board)]
        files = expand(entries)
    except ManifestError as e:
        sys.exit(f"drive: {e}")
    stage(files, tokens(args.board, args.version), args.output)
    if args.depfile:
        directories = [source for destination, source, _ in entries if destination.endswith("/")]
        inputs = [*files.values(), *directories, *(manifest.resolve() for manifest in args.manifests), pathlib.Path(__file__).resolve()]
        write_depfile(args.depfile, args.target or args.output, inputs)
    print(f"drive: staged {len(files)} files in {args.output}")


if __name__ == "__main__":
    main()
