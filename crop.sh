#! /bin/zsh

# This is a script to crop 16:9 thumbnails downloaded from YouTube Music
# already embedded into the file. It takes a filename, takes its
# embedded thumbnail, crops it, and then embeds it back. If --all is
# provided, it does the same for the all m4a files in the current directory.
#
# This script is superseded by METACOP 17-12-2026.

if [[ "$1" = "--all" ]]; then
  for i in *.m4a; do
    ffmpeg -i "$i" -i "$i" \
      -map 0:v:0 -map 1:a:0 \
      -vf "crop='min(iw,ih):min(iw,ih)'" \
      -c:a copy -c:v mjpeg \
      -disposition:v:0 attached_pic -movflags +faststart output.m4a
    mv output.m4a "$i"
  done
elif [[ "$@" != "" ]]; then
  for i in "$@"; do
    ffmpeg -i "$i" -i "$i" \
      -map 0:v:0 -map 1:a:0 \
      -vf "crop='min(iw,ih):min(iw,ih)'" \
      -c:a copy -c:v mjpeg \
      -disposition:v:0 attached_pic -movflags +faststart output.m4a
    mv output.m4a "$i"
  done
else
  echo "No actions specified."
fi
