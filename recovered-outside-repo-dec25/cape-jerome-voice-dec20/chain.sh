#!/bin/bash
# Jerome voice chain v1: laid-back melodic rap delivery, original inspired style
# pitch -2 semitones, detuned double (autotune sheen), slap delay + reverb throws, warmth, comp, loudnorm
in=$1; out=$2
ffmpeg -y -v error -i "$in" -filter_complex "\
[0:a]aresample=44100,rubberband=pitch=0.8909,asplit=3[lead][dbl][verb];\
[dbl]rubberband=pitch=1.006,adelay=18|18,volume=0.35[d];\
[verb]aecho=0.8:0.6:90|160:0.35|0.22,lowpass=f=3800,volume=0.5[v];\
[lead][d][v]amix=inputs=3:normalize=0,highpass=f=70,lowpass=f=12000,\
equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1:g=1.5,\
acompressor=threshold=-18dB:ratio=3:attack=5:release=120,\
loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" "$out"
