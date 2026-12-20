#!/bin/bash
# Jerome voice chain v3 (Dec 20 2026): fix British/enunciated v2 read.
# Source: Chatterbox Wizard Gang weights, ref = steady melodic rap segment of
# owner vocal (14-26s), exaggeration 0.80, cfg 0.35 (laid-back pacing),
# lines written in Houston melodic cadence with ad-libs, original lines only.
# Chain: tempo 0.96 laid-back, -1 semitone formant-preserved, autotune sheen
# (detuned double + chorus), slap delay throws, reverb, soft saturation,
# loudnorm -14 LUFS. Original character voice, no artist clone claim.
in=$1; out=$2
ffmpeg -y -v error -i "$in" -filter_complex "[0:a]aresample=44100,atempo=0.96,rubberband=pitch=0.9439:formant=preserved,asplit=4[lead][dbl][slap][verb];[dbl]rubberband=pitch=1.006,adelay=13|13,volume=0.30[d];[slap]aecho=0.7:0.5:140|280:0.30|0.18,lowpass=f=3800,volume=0.5[s];[verb]aecho=0.8:0.55:110|190|310:0.25|0.15|0.08,lowpass=f=4200,volume=0.45[v];[lead][d][s][v]amix=inputs=4:normalize=0,highpass=f=60,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1:g=2.5,asoftclip=type=tanh:threshold=0.85,acompressor=threshold=-18dB:ratio=3:attack=4:release=130,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" "$out"
