import re,glob,random
from pathlib import Path
p=Path('content/adv-4.txt'); s=p.read_text()
old='폐기물처리업자 갑은 2020년 1월에 끝난 위반행위로 2026년 3월 영업정지를 갈음하는 과징금을 부과받았다. 다른 법률에 특별한 규정은 없다.'
assert old in s
s=s.replace(old,'폐기물처리업자 갑은 위반행위가 끝난 날부터 5년 6개월이 지나 영업정지를 갈음하는 과징금을 부과받았다. 행정기본법 제23조가 적용되는 위반행위이고 다른 법률에 특별한 규정은 없다.')
p.write_text(s)
p=Path('content/basic-6.txt'); s=p.read_text()
a="! '정지를 **갈음하지 않는**' 단순 과징금은 제23조의 제척기간 대상 제재처분이 아닙니다."
assert a in s
s=s.replace(a,a+"\n- 제23조는 **2023.3.24. 이후**에 발생한 위반행위부터 적용됩니다(부칙 제3조).")
p.write_text(s)
rnd=random.Random(20270306)
files=sorted(glob.glob('content/*.txt')); items=[]
for f in files:
    L=Path(f).read_text().split('\n')
    for i,l in enumerate(L):
        if l.startswith('M:'):
            a=[x.strip() for x in l[2:].split('||')]
            ref=re.search(r'[①②③④]|[1-4]번',a[6]); combo=all(re.match(r'^[ㄱ-ㅎ](, [ㄱ-ㅎ])*$',x) for x in a[1:5])
            if ref: print('REF',f,i+1,a[6])
            items.append((f,i,a,bool(ref) or combo))
fixed=[int(x[2][5]) for x in items if x[3]]
n=len(items); pool=[1+k%4 for k in range(n)]
for v in fixed: pool.remove(v)
rnd.shuffle(pool)
# 같은 번호가 세 번 연속되지 않게
def ok(q): return all(not(q[k]==q[k+1]==q[k+2]) for k in range(len(q)-2))
while not ok(pool): rnd.shuffle(pool)
it=iter(pool); byf={}
for f,i,a,fx in items:
    if not fx:
        t=next(it); ans=a[int(a[5])]; oth=[x for k,x in enumerate(a[1:5],1) if k!=int(a[5])]
        oth.insert(t-1,ans); a=[a[0]]+oth+[str(t),a[6]]
    byf.setdefault(f,{})[i]='M: '+' || '.join(a)
for f,d in byf.items():
    L=Path(f).read_text().split('\n')
    for i,v in d.items(): L[i]=v
    Path(f).write_text('\n'.join(L))
