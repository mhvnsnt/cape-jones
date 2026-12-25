import build_angles as b
b.build_pieces()
print('gate', b.sheets_and_gate()['pass'], flush=True)
b.video()
print('done', flush=True)
