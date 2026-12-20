#!/usr/bin/env bash
# The model is common to the two delivery clocks. Keep their caches separate.
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
mode="${1:-help}"
fps="${2:-60}"
case "$mode" in
  model) exec bash "$root/tools/build_scene.sh" ;;
  preview|render|check|prepare|assemble) ;;
  *) echo 'Usage: bash run.sh model | {prepare|preview|render|assemble|check} [60|24]'
     [[ "$mode" == help || "$mode" == --help ]] && exit 0
     exit 2 ;;
esac
case "$fps" in
  60) width=2560; samples=1; cuts=(0 270 675 885 1185 1335 1530 2280 2520)
      picks=(44 198 361 557 764 966 1104 1250 1251 1421 1422 1905 2350 2351) ;;
  24) width=1920; samples=2; cuts=(0 108 270 354 474 534 612 912 1008)
      picks=(18 79 144 223 306 386 442 501 502 566 567 762 944 945) ;;
  *) echo 'Choose 60 or 24 fps.' >&2;exit 2 ;;
esac
parts=(opening elevations panes cornice pool bronze orbit stars)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS="${THREADS:-6}" PYTHONDONTWRITEBYTECODE=1
unset ROUGH
mkdir -p "${BUILD_DIR:-$root/build}"
export BUILD_DIR="$(cd "${BUILD_DIR:-$root/build}" && pwd)"
src="$root/film/fps$fps"
target="$BUILD_DIR/render$fps"
mkdir -p "$target"/{movie,preview,cache}
cd "$target"
out="$target/Haiyantang-${fps}fps.mp4"
verify_movie() {
  python3 "$root/tests/movie.py" "$out" "$fps" "$root/assets/audio/master.m4a"
}
if [[ "$mode" == check ]]; then verify_movie; exit; fi
if [[ "$mode" != assemble ]]; then
  bash "$root/tools/build_scene.sh"
  python3 "$root/tests/cameras.py"
  python3 "$src/direct.py"
  for key in 03 10 11; do
    ffmpeg -nostdin -v error -y -i "$root/assets/frames/$key.png" -f rawvideo -pix_fmt rgb24 "cache/$key.rgb"
    [[ $(wc -c < "cache/$key.rgb") == 7962624 ]]
  done
  for exe in bake hero tour float panes; do
    file="$src/$exe.cpp"
    if [[ "$exe" == bake ]];then file="$root/film/bake.cpp";fi
    "${CXX:-g++}" -std=c++17 -march=native -ffast-math -fopenmp -O3 -I"$src" -o "cache/$exe" "$file" -l:libembree4.so.4
  done
  # Cache only completed exports. Any scene or export code change invalidates AO.
  sig=$(sha256sum "$BUILD_DIR/Haiyantang_Final.blend" "$root/film/export.py" "$root/film/bake.cpp" "$src/geo.h" | sha256sum)
  if [[ ! -s cache/world.bin || ! -s cache/water || ! -s cache/ao.bin || ! -f cache/ready || "$(cat cache/ready)" != "$sig" ]];then
    rm -f cache/ready
    "${BLENDER:-blender}" -b "$BUILD_DIR/Haiyantang_Final.blend" -t "$OMP_NUM_THREADS" --python-exit-code 1 -P "$root/film/export.py" >cache/export.log
    cache/bake
    echo "$sig" >cache/ready
  fi
  if [[ "$mode" == prepare ]]; then echo "Ready $target"; exit; fi
fi
stream_frames() {
  local name=$1 first=$2 stop=$3
  case "$name" in
    opening|bronze|stars) cache/hero "$width" "$first" "$stop" ;;
    panes) cache/tour "$width" "$samples" "$first" "$stop" | OMP_NUM_THREADS=3 cache/panes "$first" "$stop" "$width" ;;
    cornice) cache/tour "$width" "$samples" "$first" "$stop" ;;
    *) cache/tour "$width" "$samples" "$first" "$stop" | OMP_NUM_THREADS=1 cache/float "$width" "$first" "$stop" ;;
  esac
}
if [[ "$mode" == preview ]];then
  width="${PREVIEW_WIDTH:-960}"
  [[ "$width" =~ ^[1-9][0-9]{2,3}$ ]] && ((width >= 480 && width <= 2560 && width % 4 == 0)) || { echo "Use a multiple of 4 from 480 to 2560." >&2; exit 2; }
fi
input=(-nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s:v "${width}x$((width/2))" -r "$fps" -i -)
if [[ "$mode" == preview ]];then
  for f in "${picks[@]}";do
    i=0
    while (( f >= cuts[i+1] ));do ((i+=1));done
    printf -v path 'preview/%04d-%s.png' "$f" "${parts[i]}"
    stream_frames "${parts[i]}" "$f" "$((f+1))" | ffmpeg "${input[@]}" -frames:v 1 -update 1 "$path"
    [[ -s "$path" ]]
  done
  echo "Ready $target/preview"
  exit
fi
: >cache/sequence.txt
for i in "${!parts[@]}";do
  name=${parts[i]};first=${cuts[i]};stop=${cuts[i+1]}
  part="movie/$name.mp4"
  if [[ "$mode" == render && ( "${RESUME:-0}" != 1 || ! -s "$part" ) ]];then
    crf=11;rate=90M;buffer=108M
    case "$name" in panes|cornice|orbit) rate=86M;buffer=88M;; esac
    if [[ "$fps" == 24 ]];then crf=14; fi
    stream_frames "$name" "$first" "$stop" | ffmpeg "${input[@]}" \
      -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p' \
      -filter_threads 2 -colorspace bt709 -color_trc bt709 -color_primaries bt709 \
      -threads 4 -c:v libx264 -profile:v high -level:v 5.1 -g "$((fps*2))" -preset fast \
      -crf "$crf" -maxrate "$rate" -bufsize "$buffer" -video_track_timescale 60000 -movflags +faststart -an "movie/$name-temp.mp4"
    part="movie/$name-temp.mp4"
  fi
  n=$(ffprobe -v error -of csv=p=0 -select_streams v:0 -show_entries stream=nb_frames "$part")
  [[ "$n" == "$((stop-first))" ]] || { echo "Bad frame count for $name ($n)" >&2; exit 9; }
  if [[ "$part" != "movie/$name.mp4" ]];then mv "$part" "movie/$name.mp4";fi
  printf "file '../movie/%s.mp4'\n" "$name" >>cache/sequence.txt
  echo "$name $n"
done
ffmpeg -nostdin -v error -y -f concat -safe 0 -i cache/sequence.txt -i "$root/assets/audio/master.m4a" \
  -map 0:v:0 -map 1:a:0 -c copy -video_track_timescale 60000 -movflags +faststart -map_metadata 1 \
  -metadata title='海晏堂 · 四面观  ｜  定稿' -metadata comment='海晏堂三维艺术复原，三面总景与环园，喷泉动态定稿' -metadata:s:v:0 language=und "$target/assembled.mp4"
out="$target/assembled.mp4"
verify_movie
mv "$out" "$target/Haiyantang-${fps}fps.mp4"
echo "Ready $target/Haiyantang-${fps}fps.mp4"
