import base64,hashlib,pathlib
here=pathlib.Path(__file__).parent
data=b''.join(base64.b64decode(p.read_bytes()) for p in sorted((here/'cape-jones-spawn-walkmasc-capecloth-frontfix.glb.chunks').glob('part*.b64')))
out=here/'cape-jones-spawn-walkmasc-capecloth-frontfix.glb';out.write_bytes(data);print(len(data),hashlib.sha256(data).hexdigest())
