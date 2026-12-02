# tidy-downloads

**Your Downloads folder, sorted automatically, and one command undoes it.**

```
Downloads/                          Downloads/
├── IMG_2031.jpg                    ├── Images/IMG_2031.jpg
├── report-final.pdf       ──▶      ├── Documents/report-final.pdf
├── setup-v2.exe                    ├── Installers/setup-v2.exe
├── song.mp3                        ├── Audio/song.mp3
└── project.zip                     └── Archives/project.zip
```

- **Zero dependencies.** One Python file, standard library only. Windows, macOS, Linux.
- **Safe.** Never overwrites (`report.pdf` → `report (1).pdf`), ignores downloads still in progress (`.crdownload`, `.part`), leaves your folders alone.
- **Undo.** Every sort is logged. `python tidy.py undo` puts the files back.

## Quick start

Requires Python 3.9+.

```bash
git clone https://github.com/JcXplore/tidy-downloads
cd tidy-downloads
python tidy.py            # sort once
python tidy.py --watch    # keep sorting new downloads
python tidy.py undo       # changed your mind? put the last sort back
```

Use another folder: `python tidy.py --dir "D:\Some Folder"`

## Run it automatically at login

**Windows:** press `Win+R`, type `shell:startup`, and create a shortcut there with this target:
```
pythonw C:\path\to\tidy.py --watch
```
(`pythonw` runs it without a console window.)

**macOS / Linux:** add `python3 /path/to/tidy.py --watch &` to your login items or crontab (`@reboot`).

## Categories

Images, Videos, Audio, Documents, Spreadsheets, Presentations, Archives, Installers, Code, Fonts, and Other. To change them, edit the `CATEGORIES` dict at the top of `tidy.py`.

## Tests

```bash
python -m unittest
```

## License

MIT
