"""용어 사전(terms.html) 생성"""
import json
CATS = ['기본', '작용', '절차', '강제', '배상', '쟁송', '판결']
NAMES = {'기본': '기본 개념', '작용': '행정작용', '절차': '절차·정보', '강제': '강제·제재', '배상': '배상·보상', '쟁송': '심판·소송', '판결': '판결'}
PAIRS = [('작위', '부작위'), ('법률우위', '법률유보'), ('기속행위', '재량행위'), ('허가', '특허', '인가'), ('무효', '취소', '철회'), ('불가쟁력', '불가변력'), ('의제', '추정'), ('직접강제', '즉시강제'), ('과징금', '과태료', '벌금'), ('손해배상', '손실보상'), ('경업자', '경원자'), ('각하', '기각', '인용'), ('기판력', '기속력')]
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1d2330;--sub:#5b6475;--line:#dfe3ea;--acc2:#1c6fd1;--hl:#fff3bf}
@media(prefers-color-scheme:dark){:root{--bg:#14161b;--card:#1d2027;--ink:#e7e9ee;--sub:#9aa3b2;--line:#2c313b;--acc2:#5aa9ff;--hl:#4a3f12}}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.6;word-break:keep-all;overflow-wrap:anywhere}
.wrap{max-width:640px;margin:0 auto;padding:0 14px}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 0 8px}
.tp{display:flex;align-items:center;gap:10px}.tp a{color:var(--ink);text-decoration:none;font-size:13px;border:1px solid var(--line);border-radius:14px;padding:6px 11px;background:var(--card);flex:none}
h1{font-size:19px;margin:0;flex:1}
input{width:100%;margin:10px 0 8px;font:inherit;font-size:17px;padding:11px 14px;border:2px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink)}
input:focus{outline:0;border-color:var(--acc2)}
.cs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}.cs::-webkit-scrollbar{display:none}
.cs button{flex:none;border:1px solid var(--line);background:var(--card);color:var(--sub);border-radius:16px;font:inherit;font-size:14px;padding:5px 12px;cursor:pointer}
.cs button[aria-pressed="true"]{background:var(--ink);color:var(--card);border-color:var(--ink);font-weight:700}
h2{font-size:17px;margin:20px 0 8px}
.cnt{font-size:13.5px;color:var(--sub);margin:12px 0 4px}
.pr{display:grid;gap:8px}
.pr div{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;border:1px solid var(--line);border-radius:12px;background:var(--card);overflow:hidden}
.pr button{border:0;border-left:1px solid var(--line);background:none;color:var(--ink);font:inherit;text-align:left;padding:10px 12px;cursor:pointer;display:flex;flex-direction:column;justify-content:flex-start}.pr button:first-child{border-left:0}
.pr b{display:block;font-size:16px}.pr span{display:block;font-size:13.5px;line-height:1.5;color:var(--sub)}
.pr button:hover b{text-decoration:underline;text-underline-offset:4px}
dl{margin:0}
.t{border-top:1px solid var(--line);padding:13px 4px;scroll-margin-top:150px}
.t.hit{background:var(--hl);border-radius:10px;padding-left:12px;padding-right:12px}
dt{font-size:18px;font-weight:700}dt small{font-weight:400;font-size:13.5px;color:var(--sub);margin-left:7px}
dd{margin:3px 0 0}dd.e{color:var(--sub);font-size:15px}
dd.l{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;margin-top:5px}dd.l a,dd.l button{color:var(--acc2);background:none;border:0;padding:2px 0;font:inherit;cursor:pointer;text-decoration:underline;text-underline-offset:4px}
mark{background:var(--hl);color:inherit}
.no{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.no a,.ft a{color:var(--acc2)}.ft{font-size:13.5px;color:var(--sub);padding:16px 0 40px}
button:focus-visible,a:focus-visible{outline:2px solid var(--acc2);outline-offset:2px}
html[data-m="tab"] .wrap{max-width:1180px;padding:0 20px}html[data-m="tab"] h1{font-size:24px}
@media(min-width:740px){html[data-m="tab"] .pr{grid-template-columns:1fr 1fr;gap:12px}html[data-m="tab"] dl{columns:2;column-gap:36px}html[data-m="tab"] .t{break-inside:avoid}html[data-m="tab"] .pr div:last-child:nth-child(odd){grid-column:1/-1}}
"""
JS = r"""
const q=document.getElementById('q'),L=document.getElementById('L'),P=document.getElementById('P'),C=document.getElementById('C'),cs=[...document.querySelectorAll('.cs button')];
const CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
const cho=s=>[...s].map(c=>{const n=c.charCodeAt(0)-44032;return n>=0&&n<11172?CHO[Math.floor(n/588)]:c}).join('').replace(/[\s·]/g,'');
const norm=s=>s.replace(/[\s·]/g,'').toLowerCase();
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
T.sort((a,b)=>a[0].localeCompare(b[0],'ko'));let cat='';
function mk(s,k){s=esc(s);if(!k)return s;const i=s.indexOf(k);return i<0?s:s.slice(0,i)+'<mark>'+s.slice(i,i+k.length)+'</mark>'+s.slice(i+k.length)}
function draw(){
  const raw=q.value.trim(),k=norm(raw),isC=k&&/^[ㄱ-ㅎ]+$/.test(k);
  let r=T.filter(t=>!cat||t[2]===cat);
  if(k)r=r.map(t=>{const n=norm(t[0]);let s=0;if(isC)s=cho(t[0]).startsWith(k)?5:cho(t[0]).includes(k)?3:0;else s=n===k?9:n.startsWith(k)?7:n.includes(k)?5:t[1].includes(raw)?4:norm(t[3]).includes(k)?2:norm(t[4]).includes(k)?1:0;return[s,t]}).filter(x=>x[0]).sort((a,b)=>b[0]-a[0]).map(x=>x[1]);
  P.hidden=!!(k||cat);C.textContent=k||cat?(r.length+'개'):('전체 '+r.length+'개, 가나다순');
  L.innerHTML=r.map(t=>'<div class="t" id="'+esc(t[0])+'"><dt>'+mk(t[0],isC?'':raw)+(t[1]?'<small>'+t[1]+'</small>':'')+'</dt><dd>'+mk(t[3],isC?'':raw)+'</dd>'+(t[4]?'<dd class="e">'+mk(t[4],isC?'':raw)+'</dd>':'')+'<dd class="l">'+(t[5]?'<button type="button" data-go="'+esc(t[5])+'">함께 볼 말: '+esc(t[5])+'</button>':'')+'<a href="'+t[6]+'.html">'+t[7]+'</a></dd></div>').join('')||'<div class="no">찾는 용어가 없습니다. 다른 말로 검색하거나 <a href="https://www.law.go.kr" target="_blank" rel="noopener">국가법령정보센터</a>의 \'법령용어\'에서 찾아보세요.</div>';
}
function goTo(n){q.value='';cat='';cs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===''));draw();const e=document.getElementById(n);if(!e)return;document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));e.classList.add('hit');e.scrollIntoView({block:'start'});try{history.replaceState(null,'','#'+encodeURIComponent(n))}catch(x){}}
q.addEventListener('input',draw);
cs.forEach(b=>b.onclick=()=>{cat=b.dataset.c;cs.forEach(x=>x.setAttribute('aria-pressed',x===b));draw();scrollTo(0,0)});
document.addEventListener('click',e=>{const g=e.target.closest('[data-go]');if(g)goTo(g.dataset.go)});
function fromHash(){let h='';try{h=decodeURIComponent(location.hash.slice(1))}catch(e){}if(h)requestAnimationFrame(()=>goTo(h))}
draw();fromHash();addEventListener('hashchange',fromHash);
"""
def build(T, MODE, SEG, SEGCSS, out, names):
    D = {t[0]: t for t in T}
    rows = [[t[0], t[1], t[2], t[3], t[4], t[5], t[6], names[t[6]]] for t in T]
    pr = ''.join('<div>' + ''.join(f'<button type="button" data-go="{k}"><b>{k}</b><span>{D[k][3]}</span></button>' for k in p) + '</div>' for p in PAIRS)
    chips = '<button type="button" data-c="" aria-pressed="true">전체</button>' + ''.join(f'<button type="button" data-c="{c}" aria-pressed="false">{NAMES[c]}</button>' for c in CATS)
    (out/'terms.html').write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>행정법 용어 사전</title>
<meta name="claude:search" content="소방 공채 행정법총론에 나오는 법률용어 {len(T)}개를 쉬운 말로 풀이한 사전. 작위, 부작위, 각하, 기각, 인용, 기속력, 기판력 등을 이름, 초성, 뜻으로 검색한다.">
<style>{CSS}{SEGCSS}</style>
{MODE}</head><body>
<header><div class="wrap"><div class="tp"><a href="index.html">목차</a><h1>행정법 용어 사전</h1>{SEG}</div>
<input id="q" type="search" autocomplete="off" aria-label="용어 검색" placeholder="부작위, 초성 ㅂㅈㅇ, 뜻으로 검색">
<div class="cs" role="group" aria-label="묶음">{chips}</div></div></header>
<main class="wrap">
<section id="P"><h2>헷갈리는 말끼리 보기</h2><div class="pr">{pr}</div><h2>모든 용어</h2></section>
<p class="cnt" id="C" aria-live="polite"></p>
<dl id="L"></dl>
<p class="ft">시험 공부에 맞춰 쉬운 말로 풀었습니다. 법령에 적힌 정확한 정의는 <a href="https://www.law.go.kr" target="_blank" rel="noopener">국가법령정보센터</a>의 '법령용어'에서 확인하세요.</p>
</main>
<script>const T={json.dumps(rows, ensure_ascii=False, separators=(",", ":"))};
{JS}</script></body></html>''')
