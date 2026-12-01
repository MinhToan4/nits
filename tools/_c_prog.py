import glob,os,time
f=sorted(glob.glob("/content/runs/own/results.csv"))
print(f)
if f:
    L=open(f[0]).read().splitlines(); print("epochs done:",len(L)-1); print(L[-1][:200])
