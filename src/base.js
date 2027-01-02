const KEY='s5_p1';
let W={};try{W=JSON.parse(localStorage.getItem(KEY+'_wrong'))||{}}catch(e){}
function saveW(){try{localStorage.setItem(KEY+'_wrong',JSON.stringify(W))}catch(e){}}
function applyWrong(box){const L=W[box.dataset.set]||[],wn=box.querySelector('.wn');
  box.querySelectorAll(':scope>.q').forEach((q,i)=>q.classList.toggle('okd',L.length>0&&!L.includes(i)));
  if(wn)wn.textContent=L.length?'틀린 문제 '+L.length+'개만 표시':'틀린 문제 없음 · 전체 표시'}
function mount(box){
  const qs=S[box.dataset.set];let ok=0,done=0;
  box.innerHTML='<div class="qh"><b>📝 '+(box.dataset.title||'단원 기출')+' ('+qs.length+')</b><span class="score"></span><span class="wn"></span><button class="rs">다시 풀기</button></div>';
  const sc=box.querySelector('.score'),upd=()=>{sc.textContent=done+'/'+qs.length+' · 정답 '+ok};
  box.querySelector('.rs').onclick=()=>mount(box);
  qs.forEach((q,i)=>{
    const d=document.createElement('div');d.className='q';
    d.innerHTML='<p>'+(i+1)+'. '+q[0]+'</p>';
    q[1].forEach((o,j)=>{const b=document.createElement('button');b.className='opt';b.textContent='①②③④'[j]+' '+o;
      b.onclick=()=>{if(d.classList.contains('show'))return;d.classList.add('show');done++;
        const bs=d.querySelectorAll('.opt');bs[q[2]].classList.add('right');const L=W[box.dataset.set]=W[box.dataset.set]||[],x=L.indexOf(i);
        if(j!==q[2]){b.classList.add('wrong');if(x<0)L.push(i)}else{ok++;if(x>=0)L.splice(x,1)}saveW();upd()};
      d.appendChild(b)});
    const e=document.createElement('div');e.className='exp';e.innerHTML='▶ <b>정답 '+'①②③④'[q[2]]+'</b> '+q[3];d.appendChild(e);
    box.appendChild(d)});
  upd();applyWrong(box);box.dispatchEvent(new Event('mounted'));
}
document.querySelectorAll('.quiz').forEach(mount);
let st={};try{st=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
const links=document.querySelectorAll('#nav a'),RK=KEY+'_round';
const HINT=['','제목·소제목·요약만 훑기','흐름 읽기 · 굵은 글씨만 진하게','핵심 키워드 잡기','본문 정독 + 연상 암기','함정 확인 + 단원 기출','빈칸 떠올리기 · 탭하면 보임','요약·연상 → 최종 점검 · 틀린 문제'];
let R=1;try{R=+localStorage.getItem(RK)||+localStorage.getItem('sn_round')||1}catch(e){}
st._r=st._r||{};
const C7=[...document.querySelectorAll('.chk')].map(lb=>{
  const k=lb.querySelector('input').dataset.k;
  if(!st._r[k])st._r[k]=st[k]===true?'1000000':'0000000';
  const d=document.createElement('div');d.className='chk chk7';d.dataset.k=k;
  d.innerHTML='<span>회독 체크</span>'+[1,2,3,4,5,6,7].map(n=>'<button type="button" data-n="'+n+'">'+n+'</button>').join('');
  lb.replaceWith(d);
  d.addEventListener('click',e=>{const n=+e.target.dataset.n;if(!n)return;
    const a=st._r[k].split('');a[n-1]=a[n-1]==='1'?'0':'1';st._r[k]=a.join('');st[k]=st._r[k]==='1111111';save();paintR();
    if(a[n-1]==='1'&&n===R&&C7.every(c=>st._r[c.dataset.k][R-1]==='1'))toast(R);});
  /* 최종 점검 단원은 5·7회독에서만 문제 표시 */
  if(d.parentElement&&d.parentElement.querySelector('.quiz.final')){const m=document.createElement('p');m.className='fmsg';m.textContent='📝 최종 점검 문제는 5회독·7회독에서 풉니다.';d.before(m)}
  return d});
function save(){st._n=C7.length;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
function doneIn(r){return C7.filter(c=>st._r[c.dataset.k][r-1]==='1').length}
function paintR(){
  document.body.dataset.r=R;
  C7.forEach((c,i)=>{const s=st._r[c.dataset.k];c.querySelectorAll('button').forEach((b,j)=>{b.classList.toggle('on',s[j]==='1');b.classList.toggle('cur',j===R-1)});
    if(links[i])links[i].classList.toggle('done',s[R-1]==='1')});
  const n=doneIn(R);
  document.getElementById('prog').textContent=R+'회독 '+n+'/'+C7.length;document.getElementById('bar').style.width=(n/C7.length*100)+'%';
  document.getElementById('rd').innerHTML='<small>회독</small>'+[1,2,3,4,5,6,7].map(r=>'<button type="button" data-r="'+r+'" class="'+(r===R?'on ':'')+(doneIn(r)===C7.length?'dn':'')+'">'+r+'</button>').join('')+'<span class="h">'+HINT[R]+'</span>';
}
function setRound(r){R=r;try{localStorage.setItem(RK,r);localStorage.setItem('sn_round',r)}catch(e){}
  document.querySelectorAll('.bl.open').forEach(x=>x.classList.remove('open'));
  document.querySelectorAll('.quiz').forEach(applyWrong);paintR();if(window.repage)window.repage()}
document.getElementById('rd').addEventListener('click',e=>{const r=+e.target.dataset.r;if(r)setRound(r)});
function toast(r){const old=document.querySelector('.toast');if(old)old.remove();
  const t=document.createElement('div');t.className='toast';
  t.innerHTML='<span>✅ '+r+'회독 완료!</span>'+(r<7?'<button type="button">'+(r+1)+'회독 시작</button>':'')+'<button type="button" class="x">✕</button>';
  t.addEventListener('click',e=>{if(e.target.tagName!=='BUTTON')return;if(!e.target.classList.contains('x'))setRound(r+1);t.remove()});
  document.body.appendChild(t);setTimeout(()=>t.remove(),8000)}
/* 6회독 빈칸: 핵심어·수치·연상 풀이 */
document.querySelectorAll('main section b.k,main section mark,main section td b,main section li b,main section .mn .s').forEach(el=>{if(!el.closest('.quiz,.sum,h2,h3')&&!el.parentElement.closest('.bl'))el.classList.add('bl')});
document.addEventListener('click',e=>{if(R!==6)return;const b=e.target.closest('.bl');if(b)b.classList.toggle('open')});
save();paintR();
/* 보기 방식: card(카드 넘기기) / one(한 단원씩) / all(전체) */
(function(){
  const secs=[...document.querySelectorAll('main>section')], VK=KEY+'_view';
  if(!secs.length)return;
  const vb=document.getElementById('vbtn'),ci=document.getElementById('ci'),cpv=document.getElementById('cpv'),cnx=document.getElementById('cnx');
  const LBL={card:'🃏 카드',one:'📄 단원',all:'📜 전체'},ORD=['card','one','all'];
  let view='card';try{const v=localStorage.getItem(VK);if(ORD.includes(v))view=v}catch(e){}
  let cur=0,pg=0;
  secs.forEach((sec,i)=>{
    const d=document.createElement('div');d.className='snav';
    d.innerHTML='<button type="button" data-go="-1">◀ 이전 단원</button><button type="button" data-go="1">다음 단원 ▶</button>';
    if(i===0)d.children[0].disabled=true; if(i===secs.length-1)d.children[1].disabled=true;
    d.addEventListener('click',e=>{const g=e.target.dataset.go;if(g)show(i+ +g,0,true)});
    sec.appendChild(d);
  });
  /* 단원을 카드로 나누기: h3마다 한 장, 기출은 한 문제씩 */
  function pagesOf(sec){
    /* 단원 = 내용 1장 + 기출 1장(5·7회독만) */
    const kids=[...sec.children].filter(c=>!c.classList.contains('snav'));
    const qOn=R===5||R===7,body={els:[],t:'📖 내용'},quiz={els:[],t:'📝 단원 기출',quiz:1};
    let inQ=false;
    kids.forEach(c=>{if(c.classList.contains('quiz'))inQ=true;(inQ&&qOn?quiz:body).els.push(c)});
    if(!quiz.els.length)return[body];
    if(!body.els.some(x=>x.tagName!=='H2'&&!x.classList.contains('law'))){quiz.els=body.els.concat(quiz.els);return[quiz]}
    return[body,quiz];
  }
  let PG=pagesOf(secs[0]);
  function paint(dx){
    const sec=secs[cur],kids=[...sec.children];
    if(view!=='card'){kids.forEach(c=>c.classList.remove('pg-x'));sec.querySelectorAll('.quiz .q').forEach(q=>q.classList.remove('pg-x'));document.body.classList.remove('end');return}
    const P=PG[pg],show=new Set(P.els);
    kids.forEach(c=>c.classList.toggle('pg-x',!show.has(c)&&!c.classList.contains('snav')));
    sec.querySelectorAll('.quiz').forEach(qz=>{const on=show.has(qz);qz.classList.toggle('pg-x',!on);qz.querySelectorAll(':scope>.q').forEach(q=>q.classList.remove('pg-x'))});
    const last=cur===secs.length-1&&pg===PG.length-1;
    document.body.classList.toggle('end',last);
    cpv.disabled=cur===0&&pg===0;
    cnx.textContent=pg===PG.length-1?(last?'끝 ✔':'다음 단원 ▶'):'다음 ▶';cnx.disabled=last;
    const n=PG.length,dots=n<=14?'<div class="cdots">'+Array.from({length:n},(_,k)=>'<i'+(k===pg?' class="on"':'')+'></i>').join('')+'</div>':'';
    ci.innerHTML='<b>'+(secs[cur].dataset.nav||'')+' · '+(pg+1)+'/'+n+'</b>'+(P.t||'')+dots;
    sec.style.setProperty('--dx',dx||'0px');sec.style.animation='none';sec.offsetWidth;sec.style.animation='';
  }
  function partFor(sec){let p=sec.previousElementSibling;while(p){if(p.classList.contains('part'))return p;p=p.previousElementSibling}return null}
  function show(i,p,top,dx){
    i=Math.max(0,Math.min(secs.length-1,i));
    const t=secs[i];if(i!==cur||!PG.length)PG=pagesOf(t);cur=i;
    pg=p<0?PG.length-1:Math.min(p,PG.length-1);
    secs.forEach(s=>s.classList.toggle('cur',s===t));
    document.querySelectorAll('main>.part').forEach(x=>x.classList.remove('cur'));
    const pp=partFor(t);if(pp)pp.classList.add('cur');
    links.forEach(a=>a.classList.toggle('cur',a.getAttribute('href')==='#'+t.id));
    const ca=document.querySelector('#nav a.cur');if(ca)ca.scrollIntoView({block:'nearest',inline:'center'});
    try{history.replaceState(null,'','#'+t.id)}catch(e){}
    try{localStorage.setItem(KEY+'_last',t.id)}catch(e){}
    paint(dx);
    if(top){if(view==='all')t.scrollIntoView();else window.scrollTo(0,0)}
  }
  function step(d){
    if(view!=='card')return;
    if(d>0){if(pg<PG.length-1)show(cur,pg+1,true,'40px');else if(cur<secs.length-1)show(cur+1,0,true,'40px')}
    else{if(pg>0)show(cur,pg-1,true,'-40px');else if(cur>0)show(cur-1,-1,true,'-40px')}
  }
  window.repage=()=>{PG=pagesOf(secs[cur]);show(cur,0,true)};
  cpv.onclick=()=>step(-1);cnx.onclick=()=>step(1);
  function mode(v){view=v;document.body.classList.toggle('one',v==='one');document.body.classList.toggle('card',v==='card');
    vb.textContent=LBL[v];try{localStorage.setItem(VK,v)}catch(e){}}
  vb.addEventListener('click',()=>{mode(ORD[(ORD.indexOf(view)+1)%3]);show(cur,view==='card'?0:pg,true)});
  links.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(secs.findIndex(s=>'#'+s.id===a.getAttribute('href')),0,true)}));
  /* 다시 풀기 → 문항이 새로 그려지므로 카드 재구성 */
  document.querySelectorAll('.quiz').forEach(b=>b.addEventListener('mounted',()=>{if(b.closest('section')===secs[cur]){PG=pagesOf(secs[cur]);const f=PG.findIndex(x=>x.quiz);show(cur,f<0?0:f,true)}}));
  /* 스와이프 · 방향키 */
  let sx=0,sy=0,st0=0;
  document.addEventListener('touchstart',e=>{if(e.touches.length!==1)return;sx=e.touches[0].clientX;sy=e.touches[0].clientY;st0=Date.now()},{passive:true});
  document.addEventListener('touchend',e=>{if(view!=='card'||!sx)return;const t=e.changedTouches[0],dx=t.clientX-sx,dy=t.clientY-sy;sx=0;
    if(e.target.closest('.tw,nav'))return;
    if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.5&&Date.now()-st0<700)step(dx<0?1:-1)},{passive:true});
  document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')step(1);if(e.key==='ArrowLeft')step(-1)});
  let s0=location.hash.slice(1);
  if(!document.getElementById(s0)){try{s0=localStorage.getItem(KEY+'_last')}catch(e){s0=null}}
  let i0=secs.findIndex(s=>s.id===s0);if(i0<0)i0=0;
  mode(view);PG=pagesOf(secs[i0]);show(i0,0,false);
  if(view==='all'&&location.hash){const t=document.getElementById(location.hash.slice(1));if(t)t.scrollIntoView()}
})();
