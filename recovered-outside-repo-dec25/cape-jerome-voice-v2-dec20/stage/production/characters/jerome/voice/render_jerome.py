#!/usr/bin/env python3
"""Jerome voice v2 render: Wizard Gang Chatterbox weights (ResembleAI/chatterbox, MIT),
same high-level pipe as Echo/Cipher/Static (mhvnsnt/wizard-gang-voice-pipe).
Reference = owner own voice excerpt (jerome-ref-owner.wav). Original lines,
Travis-inspired melodic delivery style only, not a clone/impersonation claim.
Local: reassemble_weights.py first, pip chatterbox-tts==0.1.7 torch CPU, then
  python3 render_jerome.py "Yeah... it's Jerome." out.wav
Or queue via wizard-gang-voice-pipe render-queue.json character=jerome (Actions runner)."""
import sys,pathlib
from unittest.mock import MagicMock
m=MagicMock(); m.apply_watermark.side_effect=lambda w,sample_rate=None,**k:w
p=MagicMock(); p.PerthImplicitWatermarker.return_value=m; sys.modules["perth"]=p
import torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
here=pathlib.Path(__file__).parent
model=ChatterboxTTS.from_local(str(here/"chatterbox-weights"),device="cuda" if torch.cuda.is_available() else "cpu")
wav=model.generate(sys.argv[1],audio_prompt_path=str(here/"jerome-ref-owner.wav"),exaggeration=0.70,cfg_weight=0.5)
ta.save(sys.argv[2],wav,model.sr,encoding="PCM_S",bits_per_sample=16)
print(sys.argv[2],wav.shape[-1]/model.sr,"s")
