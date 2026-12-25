#!/bin/bash
cd ~/workspace/cape-jerome-voice-v2-dec20/weights
for f in t3_cfg.pt s3gen.pt ve.pt tokenizer.json conds.pt; do
 curl -sL -C - -o $f https://huggingface.co/ResembleAI/chatterbox/resolve/main/$f &
done
wait
ls -lh; sha256sum *
