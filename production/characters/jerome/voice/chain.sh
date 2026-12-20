#!/bin/bash
# Jerome voice chain v2 (Dec 20 2026): Chatterbox source, melodic Houston delivery sheen.
# v1 Kokoro + pitch -2 = robot deep, REJECTED by owner. v2: only -1 semitone,
# formant-preserved, detuned double low, slap + reverb throws, loudnorm -14.
in=$1; out=$2
ffmpeg -y -v error -i "$in" -filter_complex "[0:a]aresample=44100,rubberband=pitch=0.9439:formant=preserved,asplit=3[lead][dbl][verb];[dbl]rubberband=pitch=1.004,adelay=14|14,volume=0.22[d];[verb]aecho=0.8:0.55:110|190:0.28|0.16,lowpass=f=4200,volume=0.45[v];[lead][d][v]amix=inputs=3:normalize=0,highpass=f=65,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=140,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" "$out"
