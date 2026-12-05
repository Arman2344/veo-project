#!/usr/bin/env bash
# Cleans/masters the Charon narration and mixes it over soundtrack.wav.
#   narration_raw.wav -> narration_master.wav (voice only, -16 LUFS)
#   + soundtrack.wav  -> final_mix.wav (music ducked under voice, -14 LUFS, -1 dBTP)
set -euo pipefail
cd "$(dirname "$0")"

VOICE_CHAIN="aresample=48000:resampler=soxr,highpass=f=70:poles=2,\
afftdn=nr=8:nf=-50:tn=1,\
bass=g=2:f=110:w=0.7,\
equalizer=f=320:t=q:w=1.2:g=-2.5,\
equalizer=f=3200:t=q:w=1.4:g=2.5,\
treble=g=2:f=9000:w=0.6,\
deesser=i=0.35:m=0.5:f=0.5,\
acompressor=threshold=-22dB:ratio=3:attack=8:release=140:knee=4:makeup=2,\
alimiter=limit=0.89:attack=3:release=60:level=disabled"

# pass 1: measure, pass 2: linear loudness normalisation to -16 LUFS
M=$(ffmpeg -hide_banner -i narration_raw.wav -af "$VOICE_CHAIN,loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -hide_banner -loglevel error -y -i narration_raw.wav -af "$VOICE_CHAIN,\
loudnorm=I=-16:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,\
aresample=48000,pan=stereo|c0=c0|c1=c0" -c:a pcm_s24le narration_master.wav

# mix: music side-chain ducked by the voice, then master to -14 LUFS
MIX="[1:a]aresample=48000,volume=1.0[mus];[0:a]apad=whole_dur=$(python3 -c "import json;print(json.load(open('timing.json'))['TOTAL'])"),asplit=2[v1][vsc];\
[mus][vsc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=450:knee=3[duck];\
[v1][duck]amix=inputs=2:duration=longest:normalize=0"
M=$(ffmpeg -hide_banner -i narration_master.wav -i soundtrack.wav -filter_complex "$MIX,loudnorm=I=-14:TP=-1:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
ffmpeg -hide_banner -loglevel error -y -i narration_master.wav -i soundtrack.wav -filter_complex "$MIX,\
loudnorm=I=-14:TP=-1:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" \
  -c:a pcm_s24le final_mix.wav
echo "done: narration_master.wav final_mix.wav"
