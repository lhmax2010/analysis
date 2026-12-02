#!/bin/bash
# Run on the workstation, with FFmpeg 7.0.2 from imageio-ffmpeg 0.6.0.
set -euo pipefail
ff=$1
dest=$2
mkdir -p "$dest"
cd "$dest"
"$ff" -version > encoder.txt
"$ff" -hide_banner -nostats -n -filter_threads 1 -f lavfi -i 'testsrc2=size=3840x2160:rate=30:duration=10' -an -c:v libx264 -pix_fmt yuv420p -preset ultrafast -profile:v high -level:v 5.1 -threads:v 1 -b:v 20M -minrate 20M -maxrate 20M -bufsize 40M -g 60 -keyint_min 60 -sc_threshold 0 -x264-params 'cabac=1:8x8dct=1:nal-hrd=cbr:force-cfr=1:lookahead-threads=1:asm=0' -map_metadata -1 -fflags +bitexact motion10.mp4 2> encode.log
"$ff" -hide_banner -nostats -n -stream_loop 62 -i motion10.mp4 -f lavfi -i 'sine=frequency=1000:sample_rate=48000:duration=630' -t 630 -map 0:v -map 1:a -c:v copy -c:a aac -ac 2 -b:a 128k -threads:a 1 -flags:a +bitexact -map_metadata -1 -fflags +bitexact -movflags +faststart pm0013aj-4k.mp4 2> mux.log
"$ff" -hide_banner -ss 629 -i pm0013aj-4k.mp4 -t 1 -f null - 2> verify-end.log
sha256sum pm0013aj-4k.mp4 > clip.sha256
wc -c < pm0013aj-4k.mp4 > clip.bytes
cat clip.sha256 clip.bytes
