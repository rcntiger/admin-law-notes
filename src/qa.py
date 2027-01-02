import re,glob,collections
from pathlib import Path
c=collections.Counter(); ox=collections.Counter(); bad=[]; long=0; n=0
for p in sorted(glob.glob('content/*.txt')):
    for i,l in enumerate(Path(p).read_text().split('\n'),1):
        if l.startswith('M:'):
            a=[x.strip() for x in l[2:].split('||')]
            if len(a)!=7 or a[5] not in '1234': bad.append((p,i,len(a)))
            else:
                c[a[5]]+=1; n+=1
                L=[len(x) for x in a[1:5]]
                if L[int(a[5])-1]==max(L) and L.count(max(L))==1: long+=1
                if len(set(a[1:5]))<4: bad.append((p,i,'dup'))
        elif l[:2] in('O:','X:'):
            a=l[2:].split('||'); ox[l[0]]+=1
            if len(a)!=2: bad.append((p,i,len(a)))
        elif '||' in l: bad.append((p,i,'stray'))
print(c,ox,'longest=answer',long,'/',n,bad)
