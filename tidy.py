"""tidy-downloads: keep your Downloads folder clean, with one-command undo.

Usage:
  python tidy.py              sort once
  python tidy.py --watch      keep sorting new downloads (checks every 5 s)
  python tidy.py undo         put back everything the last sort moved
  python tidy.py --dir PATH   use another folder instead of ~/Downloads
"""
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".heic", ".ico", ".tiff"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm", ".wmv", ".flv"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".md", ".epub"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp", ".key"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm", ".appimage", ".apk"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yml", ".yaml", ".sh", ".ps1", ".ipynb"},
    "Fonts": {".ttf", ".otf", ".woff", ".woff2"},
}
EXT_TO_FOLDER = {ext: folder for folder, exts in CATEGORIES.items() for ext in exts}
PARTIAL = {".crdownload", ".part", ".partial", ".download", ".tmp", ".opdownload"}
LOG_NAME = ".tidy-log.json"
SETTLE_SECONDS = 3  # a file changed this recently may still be downloading


def free_name(target: Path) -> Path:
    """report.pdf -> report (1).pdf if taken, so nothing is ever overwritten."""
    n = 1
    candidate = target
    while candidate.exists():
        candidate = target.with_name(f"{target.stem} ({n}){target.suffix}")
        n += 1
    return candidate


def sort_folder(folder: Path) -> list[dict]:
    moves = []
    now = time.time()
    for f in folder.iterdir():
        # ~$ = Office lock files; moving them confuses Word/Excel
        if not f.is_file() or f.name.startswith((".", "~$")) or f.name.lower() == "desktop.ini":
            continue
        ext = f.suffix.lower()
        if ext in PARTIAL:
            continue
        try:
            if now - f.stat().st_mtime < SETTLE_SECONDS:
                continue
            dest = free_name(folder / EXT_TO_FOLDER.get(ext, "Other") / f.name)
            dest.parent.mkdir(exist_ok=True)
            f.rename(dest)  # rename, not shutil.move: on a locked file move copies then fails to delete, leaving a duplicate
        except OSError as e:  # file locked by the browser/another app: try again next time
            print(f"skipped {f.name}: {e}", file=sys.stderr)
            continue
        moves.append({"from": str(f), "to": str(dest)})
        print(f"{f.name} -> {dest.parent.name}/{dest.name}")
    if moves:
        log = folder / LOG_NAME
        history = json.loads(log.read_text()) if log.exists() else []
        history.append({"time": datetime.now().isoformat(timespec="seconds"), "moves": moves})
        log.write_text(json.dumps(history[-50:], indent=1))  # keep the last 50 runs
    return moves


def undo(folder: Path) -> int:
    log = folder / LOG_NAME
    history = json.loads(log.read_text()) if log.exists() else []
    if not history:
        print("Nothing to undo.")
        return 0
    batch = history.pop()
    restored = 0
    for m in reversed(batch["moves"]):
        src, dst = Path(m["to"]), Path(m["from"])
        if not src.exists():
            print(f"gone, skipping: {src}", file=sys.stderr)
            continue
        dst = free_name(dst)
        src.rename(dst)
        restored += 1
        try:
            src.parent.rmdir()  # remove the category folder only if now empty
        except OSError:
            pass
    log.write_text(json.dumps(history, indent=1))
    print(f"Restored {restored} file(s) from the sort at {batch['time']}.")
    return restored


def main():
    p = argparse.ArgumentParser(description="Keep your Downloads folder tidy.")
    p.add_argument("command", nargs="?", choices=["sort", "undo"], default="sort")
    p.add_argument("--dir", type=Path, default=Path.home() / "Downloads")
    p.add_argument("--watch", action="store_true", help="keep running and sort new files")
    a = p.parse_args()
    if not a.dir.is_dir():
        sys.exit(f"Folder not found: {a.dir}")
    if a.command == "undo":
        undo(a.dir)
    elif a.watch:
        print(f"Watching {a.dir} (Ctrl+C to stop)")
        try:
            while True:
                sort_folder(a.dir)
                time.sleep(5)  # shortcut: polling, not OS file events; fine for one folder
        except KeyboardInterrupt:
            pass
    else:
        if not sort_folder(a.dir):
            print("Already tidy.")


if __name__ == "__main__":
    main()
