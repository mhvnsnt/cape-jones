import multiprocessing as mp, pathlib
from build_dance import frame, ROOT, FPS
def job(f):
    frame(f/FPS).save(ROOT/"frames"/f"f{f:04d}.png"); return f
if __name__=="__main__":
    (ROOT/"frames").mkdir(exist_ok=True)
    with mp.Pool(6) as pool:
        print(pool.map(job, range(FPS*6))[-1])
