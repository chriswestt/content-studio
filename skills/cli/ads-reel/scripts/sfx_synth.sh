#!/bin/bash
# Synthesised stand-in sound effects for ads-reel (there is no SFX pack on this box).
#   sfx_synth.sh [out_dir]   (default: the skill's assets/sfx). Makes whoosh.wav, pop.wav, glitch.wav, burn.wav, impact.wav (48 kHz stereo).
# A real sound folder wins: put files with the same names in ~/.claude/creator-profile/sfx/ads-reel/ and mix.py uses those instead.
set -e; O=${1:-$(dirname "$0")/../assets/sfx}; mkdir -p "$O"; F="ffmpeg -v error -y"
# whoosh: pink noise through a band-pass that sweeps up, with a swell envelope
$F -f lavfi -i "anoisesrc=d=0.55:c=pink:a=0.9:r=48000" -af "highpass=f=300,lowpass=f=5200,afade=t=in:d=0.32:curve=exp,afade=t=out:st=0.32:d=0.23,volume=0.9,aformat=channel_layouts=stereo" "$O/whoosh.wav"
# pop: short pitched blip with a fast decay
$F -f lavfi -i "sine=f=880:d=0.12:r=48000" -f lavfi -i "sine=f=1320:d=0.12:r=48000" -filter_complex "[0][1]amix=inputs=2,afade=t=out:st=0.01:d=0.11:curve=exp,volume=1.6,aformat=channel_layouts=stereo" "$O/pop.wav"
# glitch: gated square-ish bursts + crushed noise
$F -f lavfi -i "anoisesrc=d=0.35:c=white:a=0.6:r=48000" -f lavfi -i "sine=f=140:d=0.35:r=48000" -filter_complex "[0]acrusher=bits=4:mode=log:aa=0,highpass=f=900[n];[1]acrusher=bits=2[s];[n][s]amix=inputs=2,volume='if(lt(mod(t,0.07),0.04),1,0.05)':eval=frame,afade=t=out:st=0.25:d=0.1,aformat=channel_layouts=stereo" "$O/glitch.wav"
# burn: soft airy swell for film-burn / light-leak transitions
$F -f lavfi -i "anoisesrc=d=0.8:c=brown:a=0.8:r=48000" -af "lowpass=f=1800,afade=t=in:d=0.4,afade=t=out:st=0.4:d=0.4,volume=0.8,aformat=channel_layouts=stereo" "$O/burn.wav"
# impact: low thump for the hook word
$F -f lavfi -i "sine=f=55:d=0.5:r=48000" -f lavfi -i "anoisesrc=d=0.08:c=pink:a=0.7:r=48000" -filter_complex "[0]afade=t=out:st=0.02:d=0.48:curve=exp,volume=2[a];[1]lowpass=f=2500,afade=t=out:d=0.08[b];[a][b]amix=inputs=2:duration=longest,aformat=channel_layouts=stereo" "$O/impact.wav"
ls "$O"
