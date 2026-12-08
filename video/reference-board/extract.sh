#!/bin/sh
# One screenshot per second of every video in ../references/videos (name them good_*.mp4 or bad_*.mp4).
cd "$(dirname "$0")/../references" || exit 1
FF="$HOME/.local/bin/ffmpeg"
for v in videos/*.mp4 videos/*.mov videos/*.MP4 videos/*.MOV; do
  [ -f "$v" ] || continue
  n=$(basename "$v"); n=${n%.*}
  mkdir -p "frames/$n"
  "$FF" -loglevel error -y -i "$v" -vf "fps=1,scale='min(720,iw)':-2" -q:v 3 "frames/$n/%04d.jpg"
  echo "$n: $(ls "frames/$n" | wc -l | tr -d ' ') screenshots"
done
