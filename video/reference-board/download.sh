#!/bin/sh
# Download the reference reels using your own Chrome sign-in, then screenshot each second.
cd "$(dirname "$0")/.." || exit 1
export PATH="$HOME/.local/bin:$HOME/Library/Python/3.9/bin:$PATH"
mkdir -p references/videos
for p in good:DgjRByFMuaM good:DgdAd_RgiNz good:Dgd03vStXhT good:DgIPZnnCWI3 bad:DfLL9TZprgU bad:Delo1qhSE1X; do
  yt-dlp --no-warnings --cookies-from-browser chrome --sleep-requests 2 -f "bv*+ba/b" --merge-output-format mp4 \
    -o "references/videos/${p%%:*}_${p#*:}.%(ext)s" "https://www.instagram.com/reel/${p#*:}/"
done
sh reference-board/extract.sh
