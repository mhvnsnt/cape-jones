# Jerome voice render: uses in-repo Kokoro weights (no re-download).
# 1) reassemble: python3 production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/voice/reassemble_weights.py
# 2) pip install kokoro-onnx soundfile  3) python3 render_jerome.py "line" out_raw.wav  4) ./chain.sh out_raw.wav out.wav
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.int8.onnx","voices-v1.0.bin")
s,sr=k.create(sys.argv[1],voice="am_liam",speed=0.92,lang="en-us")
sf.write(sys.argv[2],s,sr)
