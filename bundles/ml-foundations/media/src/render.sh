#!/usr/bin/env bash
# Renders every clip of ml_clips.py in English and German into ../ (media/).
# ./render.sh [Scene ...] renders only the named scenes.
# Needs manim 0.22 (pip install manim), a LaTeX with dvisvgm, and ffmpeg.
set -euo pipefail
cd "$(dirname "$0")"
declare -A CLIPS=([GradientStep]=gradient-step [LearningRateOvershoot]=learning-rate-overshoot [LossSquares]=loss-squares [SigmoidSquash]=sigmoid-squash [ReluBump]=relu-bump [BackpropChain]=backprop-chain [EarlyStopping]=early-stopping [RocSweep]=roc-sweep [CosineAngle]=cosine-angle)
work=$(mktemp -d)
scenes=("$@"); [ ${#scenes[@]} -eq 0 ] && scenes=("${!CLIPS[@]}")
for scene in "${scenes[@]}"; do
  for lang in en de; do
    id=${CLIPS[$scene]}; [ "$lang" = en ] && name=$id || name=$id.$lang
    PTF_LANG=$lang PTF_VTT=../$name.vtt manim -qm --fps 30 --disable_caching --media_dir "$work" -o "$name" ml_clips.py "$scene"
    # moov atom first so phones start playing before the whole file is loaded; no encoder tags.
    ffmpeg -v error -y -i "$(find "$work" -name "$name.mp4" | head -1)" -c copy -movflags +faststart -map_metadata -1 -fflags +bitexact ../$name.mp4
  done
done
rm -rf "${work:?}" __pycache__
