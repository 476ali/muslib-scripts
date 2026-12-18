# `muslib-scripts`

A collection of scripts for creating a local metadata-rich music library à la
the 2000s. There are now currently three main scripts here.

1. `download.sh` for downloading music files with metadata, cover art, and a
   sane file-naming convention.
2. `crop.sh` for cropping the cover art to a square. This has been supplanted
   by `metacop.py` which does the same in addition to other things.
3. `metacop.py` is a script for extracting the correcting for metadata
   description tags, setting year, genere, and album artist, and also cropping
   the cover art to a square.

# Requirements

`download.sh` requires `yt-dlp` at least `2026.11.23`. The script is hard-coded
to find Homebrew’s `yt-dlp`; use Homebrew or otherwise change the path.

`metacop.py` requires dependencies listed in `requirements.txt`. Use `pip` to
set up an virtual environment and install the dependencies. To crop cover arts,
FFmpeg is needed (`crop.sh` also needs FFmpeg).
