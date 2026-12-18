#! /bin/zsh

# This is a shorthand script to download a YouTube Music URL
# at highest audio quality, video stripped out, and with
# thumbnail and metadata embedded.

# Record the links downloaded to a file so that they can be
# downloaded if we lose our collection.

LINKS_ONE="$HOME/.collections-links.txt"
LINKS_TWO="links.txt"

/opt/homebrew/bin/yt-dlp \
  --cookies-from-browser safari \
  --remote-components ejs:github \
  -f "ba" -x --audio-format aac \
  --embed-thumbnail --embed-metadata \
  --parse-metadata "%(playlist_index)s:%(track_number)s" \
  -o "%(artist)s - %(album)s - %(track_number)s %(track)s.%(ext)s" \
  "$1"

echo "$1" >> $LINKS_ONE
echo "$1" >> $LINKS_TWO
