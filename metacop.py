#! /usr/bin/env python

import os
import re
import subprocess
import shutil

from sys import argv
from optparse import OptionParser
from PIL import Image
from io import BytesIO

from mutagen import File
from mutagen.mp4 import MP4


# Last updated 

DATE = "17-12-2026"


# ANSI SGR codes

EFFECT = "\033[97;105m"
RESET = "\033[0m"

# Matches "Released on: 2018-05-14", "℗ 2018", or "© 2018"

YEAR_REGEX_0 = re.compile(r'(?:Released on:\s*)(\d{4})', re.IGNORECASE)
YEAR_REGEX_1 = re.compile(r'(?:[℗©]\s*)(\d{4})', re.IGNORECASE)


def extract_year(text: string):
  """
  Extract year and return the year that is the earliest amongst all found.
  """

  if not text:
    return None

  match = YEAR_REGEX_0.search(text)
  if not match:
    match = YEAR_REGEX_1.search(text)

  return None if not match else match.group(1)



def fix_release_year(filepath: string):
  """
  Get description tag, extract year using `extract_year` and then replace the
  embedded year with the extracted year.
  """

  audio = File(filepath)
  if audio is None:
    print(f"{filepath} not found.")
    return

  extracted_year = None
  embedded_year = None
  raw_text_blocks = []

  if isinstance(audio, MP4):
    embedded_year = audio['\xa9day'][0]

    for key in ['\xa9cmt', 'desc', 'ldes']:
      if key in audio:
        raw_text_blocks.extend(audio[key])

    for block in raw_text_blocks:
      extracted_year = extract_year(str(block))

      if extracted_year:
        audio['\xa9day'] = [extracted_year]
        audio.save()
        break
  else:
    print("--> not MP4/M4A")
    return

  if extracted_year:
    print(f"Year: {embedded_year} => {extracted_year}")
  else:
    print(f"--> regex failed")


def set_year(filepath: string, year: string):
  """
  Set the year of the music file.
  """

  audio = File(filepath)
  if audio is None:
    print(f"{filepath} not found.")
    return

  if isinstance(audio, MP4):
    old_year = audio["\xa9day"][0]
    audio["\xa9day"] = [year]
    audio.save()
  else:
    print("--> not MP4/M4A")
    return

  print(f"Genre: {old_year} => {year}")


def set_genre(filepath: string, genre: string):
  """
  Set the genre of the music file.
  """

  audio = File(filepath)
  if audio is None:
    print(f"{filepath} not found.")
    return

  if isinstance(audio, MP4):
    old_genre = audio["\xa9gen"][0]
    audio["\xa9gen"] = [genre]
    audio.save()
  else:
    print("--> not MP4/M4A")
    return

  print(f"Genre: {old_genre} => {genre}")


def set_albumartist(filepath: string, artist: string):
  """
  Set the genre of the music file.
  """

  audio = File(filepath)
  if audio is None:
    print(f"{filepath} not found.")
    return


  if isinstance(audio, MP4):
    old_artist: string | None = None
    if "aART" in audio:
      old_artist = audio["aART"][0]

    audio["aART"] = [artist]
    audio.save()
  else:
    print("--> not MP4/M4A")
    return

  print(f"Album artist: {old_artist} => {artist}")


def crop_cover(filepath: string):
  """
  Crop the cover art from w×h to y×y where y = min(w, h).
  """

  audio = File(filepath)
  if audio is None:
    print(f"{filepath} not found.")
    return

  old_imgsize: tuple[int, int] | None = None
  new_imgsize: tuple[int, int] | None = None

  if audio["covr"]:
    img_data = bytes(audio["covr"][0])
  else:
    print("--> doesn’t have a covert art")
    return

  with Image.open(BytesIO(img_data)) as img:
    old_imgsize = img.size

  temp_output_path = "00-output.m4a"
  cmd = [
    "ffmpeg",
    "-i", filepath,
    "-i", filepath,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-vf", "crop='min(iw,ih):min(iw,ih)'",
    "-c:a", "copy",
    "-c:v", "mjpeg",
    "-disposition:v:0", "attached_pic",
    "-movflags", "+faststart",
    temp_output_path
  ]

  result = subprocess.run(
    cmd,
    stdin=subprocess.DEVNULL,
    capture_output=True,
    text=True
  )

  if result.returncode != 0:
    print(f"FFmpeg is throwing an error: {result.stderr}")

  shutil.move(temp_output_path, filepath)

  audio = File(filepath)
  img_data = bytes(audio["covr"][0])
  with Image.open(BytesIO(img_data)) as img:
    new_imgsize = img.size

  print(f"Crop: {old_imgsize[0]}×{old_imgsize[1]} => {new_imgsize[0]}×{new_imgsize[1]}")


if __name__ == "__main__":
  print(f"{EFFECT}METACOP{RESET}", end=" ")
  print("for Music Metadata")
  print(f"dated {DATE}")

  parser = OptionParser()

  parser.add_option(
    "-x", "--extract-year",
    action="store_true",
    dest="extractyear",
    help="read description metadata and extract the correct year given by ©/℗"
  )

  parser.add_option(
    "-y", "--set-year",
    action="store",
    dest="year",
    help="set the year of the file as YEAR",
    metavar="YEAR"
  )

  parser.add_option(
    "-g", "--set-genre",
    action="store",
    dest="genre",
    help="set the genre of the file as GENRE",
    metavar="GENRE"
  )

  parser.add_option(
    "-b", "--set-albumartist",
    action="store",
    dest="albumartist",
    help="set the album artist of the file as ARTIST",
    metavar="ARTIST"
  )

  parser.add_option(
    "-c", "--crop",
    action="store_true",
    dest="crop",
    help="crop the cover art to a square"
  )

  (opts, args) = parser.parse_args()

  if len(argv) < 2:
    parser.print_help()
    exit(0)


  for file in args:
    print(f"\n--> {file}")

    if opts.year and opts.extractyear:
      parser.error("-x and -y are mutually exclusive.")
    elif opts.year:
      set_year(file, opts.year)
    elif opts.extractyear:
      fix_release_year(file)

    if opts.genre:
      set_genre(file, opts.genre)

    if opts.albumartist:
      set_albumartist(file, opts.albumartist)

    if opts.crop:
      crop_cover(file)
