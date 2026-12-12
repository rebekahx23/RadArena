import pickle, time, sys
sys.path.insert(0, "src")
t=time.time()
from radarena.arena_v3.visibility import Readers
R = Readers(verbose=False)
print('built', time.time()-t, R.pick, R.second)
pickle.dump(R, open('runs/_scratch/adversary-vs-teacher/readers.pkl','wb'))
