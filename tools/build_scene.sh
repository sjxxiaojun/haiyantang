#!/usr/bin/env bash
# A clean, self-contained rebuild. Intermediate .blends stay outside the sources.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
target="${BUILD_DIR:-$root/build}"
mkdir -p "$target"
target="$(cd "$target" && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
unset ROUGH
export OMP_NUM_THREADS="${THREADS:-6}"
bc="${BLENDER:-blender}"
tmp="$(mktemp -d "$target/scene.XXXXXXXX")"
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
mkdir -p parts projects cache movie
run_blender() {
  "$bc" -b --factory-startup -t "$OMP_NUM_THREADS" --python-exit-code 1 "$@"
}
if [[ -f "$target/Haiyantang_Final.blend" && "${REBUILD:-0}" != 1 ]];then
  echo "Using $target/Haiyantang_Final.blend. Set REBUILD=1 to regenerate it."
  exit 0
fi
ffmpeg -nostdin -v error -i "$root/assets/audio/mix.flac" -c:a pcm_s16le movie/mix.wav
echo '[1/6] Architecture, pools and planting'
run_blender -P "$root/model/architecture/create.py"
echo '[2/6] Glass, castings and cloth'
run_blender base.blend -P "$root/model/surfaces/start.py" -- glass glass.blend
run_blender glass.blend -P "$root/model/surfaces/start.py" -- sculpt bronze.blend
rm base.blend glass.blend
echo '[3/6] Morning, sunset and starlight'
for key in 03 10 11; do
  run_blender bronze.blend -P "$root/model/surfaces/start.py" -- "$key" SAVE "parts/$key.blend"
done
run_blender parts/11.blend -P "$root/model/surfaces/join.py" -- parts lights.blend
rm bronze.blend parts/{03,10,11}.blend
echo '[4/6] Measure nozzles and assemble the initial animation'
run_blender lights.blend -P "$root/film/export.py"
run_blender lights.blend -P "$root/model/initial/animate.py"
rm cache/world.bin lights.blend
echo '[5/6] Align the panes and attach the moving spray'
run_blender projects/Haiyantang_40s.blend -P "$root/model/rig/flat.py"
run_blender projects/Flat.blend -P "$root/model/rig/recut.py"
echo '[6/6] Check all strips, camera cuts and airborne drops'
run_blender projects/Haiyantang_Final.blend -P "$root/film/verify_flow.py" -P "$root/film/validate.py"
mv projects/Haiyantang_Final.blend "$target/Haiyantang_Final.blend"
printf 'Ready %s\n' "$target/Haiyantang_Final.blend"
