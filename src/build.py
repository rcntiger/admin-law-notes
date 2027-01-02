"""행정법총론 노트 생성기: content/*.txt → ../admin-law-notes/*.html"""
import re, json, html, pathlib, sys
B = pathlib.Path(__file__).parent
OUT = B.parent if B.name == 'src' else B.parent / 'admin-law-notes'  # 저장소 안 src/에서 실행하면 저장소 맨 위에 만든다
CSS = (B/'base.css').read_text()
JS = (B/'base.js').read_text()
LV = {'intro': ('입문', '#2f9e44', '#51cf66'), 'basic': ('기본', '#1c6fd1', '#5aa9ff'), 'adv': ('심화', '#c2255c', '#ff7aa8')}

def inl(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'!!(.+?)!!', r'<b class="k">\1</b>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'==(.+?)==', r'<mark>\1</mark>', s)
    return re.sub(r'(?<![\d가-힣])(\d{2,4}(?:헌[가나마바라]|카합|구합|다카|[누두다도추무마그])\d{1,6})(?!\d)', r'<span class="cn">\1</span>', s)

def parse(path):
    meta, secs, cur, buf = {}, [], None, None
    def flush():
        nonlocal buf
        if not buf: return
        kind, rows = buf
        if kind == 'vo': cur['h'].append('<dl class="vo">' + ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % tuple(inl(x.strip()) for x in r.split('|', 1)) for r in rows) + '</dl>')
        elif kind == 'ul': cur['h'].append('<ul>' + ''.join(f'<li>{inl(r)}</li>' for r in rows) + '</ul>')
        else:
            out = []
            assert len({len(r.strip()[1:-1].split('|')) for r in rows}) == 1, (path.name, rows)
            for i, r in enumerate(rows):
                cells = [c.strip() for c in r.strip()[1:-1].split('|')]
                tag = 'th' if i == 0 else 'td'
                out.append('<tr>' + ''.join(f'<{tag}>{inl(c)}</{tag}>' for c in cells) + '</tr>')
            cur['h'].append('<div class="tw"><table>' + ''.join(out) + '</table></div>')
        buf = None
    for n, line in enumerate(path.read_text().split('\n'), 1):
        s = line.strip()
        if not s: flush(); continue
        if cur is None and re.match(r'^\w+: ', s) and not s.startswith('## '):
            k, v = s.split(': ', 1); meta[k] = v; continue
        k = s.split(' ', 1)
        rest = k[1] if len(k) > 1 else ''
        if s.startswith('- '):
            if not buf or buf[0] != 'ul': flush(); buf = ('ul', [])
            buf[1].append(rest); continue
        if s.startswith('? '):
            assert ' | ' in rest, f'{path.name}:{n}'
            if not buf or buf[0] != 'vo': flush(); buf = ('vo', [])
            buf[1].append(rest); continue
        if s.startswith('|'):
            if not buf or buf[0] != 'tb': flush(); buf = ('tb', [])
            buf[1].append(s); continue
        flush()
        if k[0] == '##':
            nav, title = rest.split('|', 1)
            mm = re.search(r' \{(x\d)\}$', title.strip()); title = title.strip()[:mm.start()] if mm else title
            cur = dict(sid=mm and mm.group(1), nav=nav.strip(), title=title.strip(), h=[], q=[], final=nav.strip().startswith('최종')); secs.append(cur)
        elif k[0] == '§': cur['h'].append(f'<div class="law">{inl(rest)}</div>')
        elif k[0] == '###': cur['h'].append(f'<h3>{inl(rest)}</h3>')
        elif k[0] == '>':
            a, _, b = rest.partition(' | ')
            cur['h'].append(f'<div class="mn"><div class="t">{inl(a)}</div>' + (f'<div class="s">{inl(b)}</div>' if b else '') + '</div>')
        elif k[0] == '@': cur['h'].append(f'<div class="st">{inl(rest)}</div>')
        elif k[0] == '!': cur['h'].append(f'<div class="trap">{inl(rest)}</div>')
        elif k[0] == '~': cur['h'].append(f'<div class="upd">{inl(rest)}</div>')
        elif k[0] == '=': cur['sum'] = inl(rest)
        elif k[0] in ('O:', 'X:'):
            q, _, e = rest.rpartition(' || ')
            assert q, f'{path.name}:{n}'
            cur['q'].append([inl(q), ['O', 'X'], 0 if k[0] == 'O:' else 1, inl(e)])
        elif k[0] == 'M:':
            p = [x.strip() for x in rest.split('||')]
            assert len(p) == 7, f'{path.name}:{n} {len(p)}'
            cur['q'].append([inl(p[0]), p[1:5], int(p[5]) - 1, inl(p[6])])
        else: cur['h'].append(f'<p>{inl(s)}</p>')
    flush()
    return meta, secs

import random
def exam(stem):
    """exam/<stem>.txt → 기출유형 문제 섹션. Q: 주제표시 || 질문 / + 보기글 / * 정답 || 해설 / - 오답 || 해설"""
    f = B/'exam'/f'{stem}.txt'
    if not f.exists(): return None
    qs, cur = [], None
    for n, l in enumerate(f.read_text().split('\n'), 1):
        l = l.strip()
        if not l: continue
        a, _, b = l[2:].strip().partition('||'); a, b = a.strip(), b.strip()
        if l.startswith('Q:'):
            assert a == '' or re.fullmatch(r'2[4-6]-([1-9]|1\d|2[0-5])', a), (stem, n, a)
            cur = {'tag': a, 'q': b, 'st': [], 'op': []}; qs.append(cur)
        elif l[0] == '+': cur['st'].append((a, b))
        elif l[0] in '*-': cur['op'].append((l[0] == '*', a, b))
        else: raise ValueError((stem, n, l))
    rnd = random.Random('adm-' + stem)
    free = [q for q in qs if all(o[2] for o in q['op'])]
    pos = [i % 4 for i in range(len(free))]; rnd.shuffle(pos)
    out = []
    for q in qs:
        assert len(q['op']) == 4 and sum(o[0] for o in q['op']) == 1 and len({o[1] for o in q['op']}) == 4, (stem, q['q'])
        op = q['op']
        if q in free and '마지막 날' not in q['q']:
            good = [o for o in op if o[0]]; bad = [o for o in op if not o[0]]; rnd.shuffle(bad)
            k = pos.pop(); op = bad[:k] + good + bad[k:]
        ans = [o[0] for o in op].index(True)
        tag = f'<span class="tg">20{q["tag"][:2]} 소방 {q["tag"][3:]}번 주제</span><br>' if q['tag'] else ''
        case = len(q['st']) == 1
        st = f'<span class="sts case">{inl(q["st"][0][0])}</span>' if case else '<span class="sts">' + ''.join(f'<span>{inl(a)}</span>' for a, _ in q['st']) + '</span>' if q['st'] else ''
        if q['st'] and not case: ex = ''.join(f'<span class="el"><b>{a[0]}</b> {inl(b)}</span>' for a, b in q['st'])
        else:
            t = 1 if '옳은 것은' in q['q'] else -1 if '옳지 않은 것은' in q['q'] else 0
            mk = lambda ok: '' if not t or '계산 방법' in q['q'] else ('○ ' if (t == 1) == ok else '✕ ')
            ex = ''.join(f'<span class="el{" ok" if o[0] else ""}"><b>{"①②③④"[i]}</b> {mk(o[0])}{inl(o[2])}</span>' for i, o in enumerate(op))
        out.append([tag + inl(q['q']) + st, [o[1] for o in op], ans, ex])
    return {'nav': '기출유형', 'title': '기출유형 문제', 'final': True, 'gi': True, 'h': ['<p class="law gin">새로 만든 문제입니다. 문항 옆 표시는 같은 주제가 나온 실제 소방 공채 문항입니다.</p>'], 'q': out}

EXTRA = """
.tg{display:inline-block;vertical-align:1px;font-size:12px;font-weight:600;color:var(--acc);border:1px solid var(--acc);border-radius:5px;padding:0 6px;margin:0 0 4px}
.sts{display:block;font-weight:400;border:1px solid var(--line);border-radius:8px;padding:7px 10px;margin:7px 0 2px}.sts span{display:block;padding:2px 0 2px 1.35em;text-indent:-1.35em}
.sts.case{line-height:1.65;padding:9px 12px}
.el{display:block;padding:3px 0 0 1.45em;text-indent:-1.45em}.el.ok{font-weight:600}
section.gi.gi.gi.gi.gi.gi.gi.gi.gi>.quiz,section.gi.gi.gi.gi.gi.gi.gi.gi.gi>.gin{display:block!important}section.gi .quiz *{color:inherit}
section.gi :is(.q p,.opt,.sts span){color:var(--ink)}section.gi .opt.right,section.gi .opt.wrong{color:inherit}
section.gi .tg{color:var(--acc)}section.gi .fmsg{display:none!important}.gin{font-size:14px;color:var(--sub)!important;margin:2px 0 6px}

.upd{background:rgba(28,126,214,.09);border-left:4px solid var(--acc2);border-radius:8px;padding:8px 10px;margin:8px 0;font-size:14.5px}
.upd:before{content:"🔄 업데이트 ";font-weight:700;color:var(--acc2)}
.ox{display:flex;gap:8px}.ox .opt{flex:1;text-align:center;font-weight:700;font-size:16px;padding:9px 0}
.lv{font-size:11.5px;font-weight:700;color:#fff;background:var(--acc);border-radius:6px;padding:1px 7px;flex:none}
.r1{display:none;font-size:12.5px;color:var(--sub);margin:2px 0 8px}body[data-r="1"] .r1{display:block!important}
body[data-r="2"] section .upd,body[data-r="3"] section .upd{display:none!important}
.home,.vbtn{padding:5px 10px!important}.top h1{word-break:keep-all}
/* 화면 모드: 모바일(1단) / 태블릿(내용+문제 2단) */
.top{max-width:1240px;margin:0 auto}
html[data-m="mob"] main,html[data-m="mob"] .pn{max-width:640px}
html[data-m="mob"] .prog{display:none}
html[data-m="mob"] .top h1{font-size:13.5px;line-height:1.25;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
section{scroll-margin-top:140px}
html[data-m="tab"] body{font-size:17px}
html[data-m="tab"] main,html[data-m="tab"] .pn{max-width:1240px;padding-left:18px;padding-right:18px}
html[data-m="tab"] .top h1{font-size:18px}
html[data-m="tab"] nav,html[data-m="tab"] .rd{justify-content:center}
html[data-m="tab"] nav a{font-size:14.5px;padding:6px 14px;border-radius:18px}
html[data-m="tab"] .rd button{width:36px;height:30px;border-radius:15px;font-size:14px}
html[data-m="tab"] .rd .h{font-size:13.5px}
html[data-m="tab"] h2{font-size:21px}html[data-m="tab"] h3{font-size:17px}
html[data-m="tab"] section{padding:18px 22px}
html[data-m="tab"] table{font-size:15px}html[data-m="tab"] th,html[data-m="tab"] td{padding:7px 9px}
html[data-m="tab"] .opt{font-size:15.5px;padding:9px 12px}
html[data-m="tab"] .cbar{justify-content:center}html[data-m="tab"] .cbar .ci{max-width:420px}html[data-m="tab"] .cbar .ci b{font-size:15px}
html[data-m="tab"] body:is([data-r="1"],[data-r="2"],[data-r="3"],[data-r="6"]) main{max-width:900px}
html[data-m="tab"] body[data-r="4"] section .quiz:not(.final){display:block!important}
@media(min-width:740px){
html[data-m="tab"] body:is([data-r="4"],[data-r="5"],[data-r="7"]) section:not(.fin){display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);grid-template-rows:repeat(58,auto) 1fr;column-gap:28px;align-items:start}
html[data-m="tab"] body.one section:not(.cur),html[data-m="tab"] body.card section:not(.cur){display:none!important}
html[data-m="tab"] section:not(.fin)>*{grid-column:1}
html[data-m="tab"] section:not(.fin)>h2{grid-column:1/-1}
html[data-m="tab"] section:not(.fin)>.quiz{grid-column:2;grid-row:2/span 58;margin-top:6px;border-top:0;border-left:2px solid var(--line);padding:0 0 0 22px}
html[data-m="tab"] .quiz.final,html[data-m="tab"] section.gi.gi.gi.gi.gi.gi.gi.gi.gi>.quiz{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:28px;align-items:start}
html[data-m="tab"] .quiz.final>.qh{grid-column:1/-1}
}
"""
MODE = """<script>
/* 화면 모드: 저장된 선택이 없으면 기기 크기로 정함 */
(function(){var d=document.documentElement,K='adm_mode',m;try{m=localStorage.getItem(K)}catch(e){}
var small=Math.min(screen.width,screen.height)<600;if(m!=='mob'&&m!=='tab')m=small?'mob':'tab';
function vp(){var v=document.querySelector('meta[name=viewport]');if(v)v.content=(small&&d.dataset.m==='tab')?'width=1024':'width=device-width, initial-scale=1'}
d.dataset.m=m;vp();
window.setMode=function(x){d.dataset.m=x;try{localStorage.setItem(K,x)}catch(e){}vp();document.querySelectorAll('[data-mode]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.mode===x)});if(window.repage)window.repage()};
document.addEventListener('click',function(e){var b=e.target.closest('[data-mode]');if(b)setMode(b.dataset.mode)});
document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('[data-mode]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.mode===d.dataset.m)})});
})();
</script>"""
SEG = '<span class="seg" role="group" aria-label="화면 모드"><button type="button" data-mode="mob">모바일</button><button type="button" data-mode="tab">태블릿</button></span>'
SEGCSS = """.seg{display:inline-flex;flex:none;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.seg button{border:0;background:var(--card);color:var(--sub);font:inherit;font-size:12px;padding:6px 9px;cursor:pointer;white-space:nowrap}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--card);font-weight:700}
.seg button:focus-visible,.opt:focus-visible{outline:2px solid var(--acc2);outline-offset:-2px}
"""
TERMS = [l.split('|') for l in (B/'terms.txt').read_text().split('\n') if l.strip() and l[0] != '#']
LINKED = {t[0][1:]: i for i, t in enumerate(TERMS) if t[0][0] == '*'}
for t in TERMS: t[0] = t[0].lstrip('*')
NOT = {'부담': '[하합한할했되됩금스]', '실효': '성', '재심': '[사의]', '법규': '명령'}
TRE = re.compile('(?<![가-힣])(' + '|'.join(re.escape(k) + (f'(?!{NOT[k]})' if k in NOT else '') for k in sorted(LINKED, key=len, reverse=True)) + ')')
def gloss(h, found):
    """본문에 처음 나오는 용어를 눌러 볼 수 있게 표시(단원마다 한 번)"""
    seen, out, skip = set(), [], 0
    for tok in re.split(r'(<[^>]+>)', h):
        if tok.startswith('<'):
            if re.match(r'<h3', tok): skip = 1
            elif tok == '</h3>': skip = 0
        elif not skip:
            def f(m):
                k = m.group(1)
                if k in seen: return k
                seen.add(k); found.add(k)
                return f'<span class="gt" role="button" tabindex="0" data-t="{k}">{k}</span>'
            tok = TRE.sub(f, tok)
        out.append(tok)
    return ''.join(out)
GCSS = """
.gt{border-bottom:1.5px dotted var(--acc2);cursor:pointer}.gt:focus-visible{outline:2px solid var(--acc2);outline-offset:2px;border-radius:2px}
body[data-r="6"] .gt{border-bottom:0;cursor:inherit}
.gs{position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--card);color:var(--ink);border-top:3px solid var(--acc2);box-shadow:0 -6px 24px rgba(0,0,0,.2);padding:14px 18px max(16px,env(safe-area-inset-bottom));max-width:720px;margin:0 auto;border-radius:14px 14px 0 0;font-size:16px;line-height:1.6}
.gs b{font-size:19px}.gs small{color:var(--sub);margin-left:6px}.gs p{margin:6px 0 0}.gs p+p{color:var(--sub);font-size:15px}
.gs a{display:inline-block;margin-top:10px;color:var(--ink);font-size:14.5px;text-underline-offset:4px}
.gs button{position:absolute;right:10px;top:10px;border:1px solid var(--line);background:none;color:var(--ink);border-radius:8px;font:inherit;font-size:14px;padding:5px 12px;cursor:pointer}
"""
BOXCSS = """.cn{white-space:nowrap;font-size:.84em;color:var(--sub);font-weight:400}
.st{background:var(--bg);border-radius:12px;padding:12px 14px;margin:10px 0;line-height:1.75}
.st::before{content:'이야기';display:block;font-size:12.5px;font-weight:700;color:var(--acc,#2f9e44);margin-bottom:3px}
.vo{margin:12px 0;border:1.5px solid var(--line);border-radius:12px;padding:10px 14px}
.vo::before{content:'새로 나온 말';display:block;font-size:12.5px;font-weight:700;color:var(--dim);margin-bottom:4px}
.vo div{padding:5px 0}.vo div+div{border-top:1px dashed var(--line)}
.vo dt{display:inline;font-weight:700;margin-right:8px}.vo dd{display:inline;margin:0;line-height:1.7}
th,td:first-child{word-break:keep-all;overflow-wrap:break-word}
@media(max-width:389px){th,td,td:first-child{word-break:normal}}
body[data-r="2"] .vo dd,body[data-r="3"] .vo dd,body[data-r="2"] .st,body[data-r="3"] .st{color:var(--dim)}
"""
STEPCSS = """
/* 입문 4단계 */
.rd{flex-wrap:wrap;gap:6px;overflow:visible;max-width:640px;margin:0 auto}
.rd button,html[data-m="tab"] .rd button{flex:1;width:auto;height:34px;border-radius:9px;font-size:14px;font-weight:600;white-space:nowrap}
.rd button i{font-style:normal;font-size:12px;opacity:.75;margin-right:4px}
.rd .h{flex:1 0 100%;margin:0;font-size:12.5px;text-align:center}
.chk7 button{width:auto;padding:0 12px;font-size:13.5px}
section{scroll-margin-top:170px}
body[data-r="4"] section .trap{display:block!important}
th,td{word-break:keep-all;overflow-wrap:break-word}
"""
GJS = """
(function(){let box=null,from=null;
function close(){if(box){box.remove();box=null;if(from)from.focus({preventScroll:true})}}
function open(el){const g=GL[el.dataset.t];if(!g)return;close();from=el;box=document.createElement('div');box.className='gs';box.setAttribute('role','dialog');box.setAttribute('aria-label',el.dataset.t+' 뜻');
  box.innerHTML='<button type="button">닫기</button><b>'+el.dataset.t+'</b>'+(g[0]?'<small>'+g[0]+'</small>':'')+'<p>'+g[1]+'</p>'+(g[2]?'<p>'+g[2]+'</p>':'')+'<a href="terms.html#'+encodeURIComponent(el.dataset.t)+'">용어 사전에서 보기</a>';
  box.querySelector('button').onclick=close;document.body.appendChild(box);box.querySelector('button').focus({preventScroll:true})}
document.addEventListener('click',e=>{const t=e.target.closest('.gt');if(t){if(document.body.dataset.r==='6')return;open(t);return}if(box&&!e.target.closest('.gs'))close()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')close();if((e.key==='Enter'||e.key===' ')&&e.target.classList&&e.target.classList.contains('gt')){e.preventDefault();open(e.target)}});
})();
"""
def page(key, lv, no, meta, secs, prev, nxt):
    name, a, b = LV[lv]
    css = CSS.replace('#d9480f', a).replace('#ff8a4c', b).replace(':not(.fmsg){display:none', ':not(.fmsg):not(.r1){display:none', 1) + EXTRA + SEGCSS + GCSS + BOXCSS + (STEPCSS if lv == 'intro' else '')
    S, body, nav, found = {}, [], [], set()
    k = 0  # 나중에 넣은 절은 x1, x2: 기존 절의 번호(저장된 진도·틀린 문제)가 밀리지 않게
    for i, s in enumerate(secs, 1):
        if s.get('sid'): sid = s['sid']
        else: k += 1; sid = f's{k}'
        nav.append(f'<a href="#{sid}">{s["nav"]}</a>')
        S[sid] = s['q']
        h = ''.join(s['h'])
        if not s['final']: h = gloss(h, found)
        sm = f'<div class="sum">{s["sum"]}</div>' if 'sum' in s else ''
        r1 = '' if s['final'] or lv == 'intro' else '<p class="r1">지금은 1회독(제목·요약 훑기)입니다. 본문은 위 회독 버튼 <b>4</b>번에서 모두 보입니다.</p>'
        qz = f'<div class="quiz{" final" if s["final"] else ""}" data-set="{sid}"' + (f' data-title="{s["title"]}"' if s['final'] else ' data-title="단원 문제"') + '></div>' if s['q'] else ''
        n = '기출' if s.get('gi') else '✔' if s['final'] else str(i)
        body.append(f'<!-- {sid} -->\n<section id="{sid}"{(' class="fin gi"' if s.get("gi") else ' class="fin"') if s["final"] else ""} data-nav="{s["nav"]}">\n<h2><span class="n">{n}</span>{inl(s["title"])}</h2>{r1}\n{h}\n{sm}\n{qz}\n<label class="chk"><input type="checkbox" data-k="{sid}">{"기출유형 완료" if s.get("gi") else "최종 점검 완료" if s["final"] else "이 단원 암기 완료"}</label>\n</section>')
    js = JS.replace("const KEY='s5_p1';", f"const KEY='adm_{key}';").replace('sn_round', 'adm_round')
    js = js.replace("q[1].forEach((o,j)=>{const b=document.createElement('button');b.className='opt';b.textContent='①②③④'[j]+' '+o;",
                    "const ox=q[1].length===2,box2=ox?document.createElement('div'):d;if(ox){box2.className='ox';d.appendChild(box2)}\n    q[1].forEach((o,j)=>{const b=document.createElement('button');b.type='button';b.className='opt';b.textContent=ox?o:'①②③④'[j]+' '+o;")
    js = js.replace("d.appendChild(b)});\n    const e=", "box2.appendChild(b)});\n    const e=")
    js = js.replace("'<b>정답 '+'①②③④'[q[2]]+'</b> '", "'<b>정답 '+(ox?q[1][q[2]]:'①②③④'[q[2]])+'</b> '").replace("▶ <b>정답 '+'①②③④'[q[2]]+'</b> '", "▶ <b>정답 '+(ox?q[1][q[2]]:'①②③④'[q[2]])+'</b> '")
    js = js.replace("const qOn=R===5||R===7", "if(document.documentElement.dataset.m==='tab')return[{els:kids,t:'📖 내용 + 📝 문제'}];\n    const qOn=R===5||R===7")
    js = js.replace('📝 단원 기출', '📝 단원 문제').replace('함정 확인 + 단원 기출', '함정 확인 + 단원 문제').replace("show(i0,0,false);", "show(i0,0,false);if(view!=='all')requestAnimationFrame(()=>window.scrollTo(0,0));if(view!=='all')addEventListener('load',()=>setTimeout(()=>window.scrollTo(0,0),0),{once:true});")
    js = js.replace("card:'🃏 카드',one:'📄 단원',all:'📜 전체'", "card:'카드',one:'단원',all:'전체'")
    js = js.replace("const qOn=R===5||R===7", "const qOn=R===5||R===7||sec.classList.contains('gi')").replace("d.parentElement.querySelector('.quiz.final')", "d.parentElement.querySelector('.quiz.final')&&!d.parentElement.classList.contains('gi')")
    mock = key in ('adv4', 'adv5')
    def rep(x, y):
        nonlocal js
        assert js.count(x) == 1, x
        js = js.replace(x, y)
    if mock:  # 모의고사: 회독과 상관없이 문제 표시, 문항 번호는 1~25 그대로, 총점 표시
        rep("document.body.dataset.r=R;", "document.body.dataset.r=R===7?7:5;")
        rep("const qOn=R===5||R===7||sec.classList.contains('gi')", "const qOn=true")
        rep("'<p>'+(i+1)+'. '+q[0]+'</p>'", "'<p>'+q[0]+'</p>'")
        rep("if(d.parentElement&&d.parentElement.querySelector('.quiz.final')&&!d.parentElement.classList.contains('gi'))", "if(false)")
        rep("""'<span class="h">'+HINT[R]+'</span>'""", """'<span class="h">'+(R===7?'틀린 문제만 다시 풀기':'몇 번째 풀이인지 표시')+'</span>'""")
        rep("sc.textContent=done+'/'+qs.length+' · 정답 '+ok}", "sc.textContent=done+'/'+qs.length+' · 정답 '+ok;TT[box.dataset.set]=[done,ok];let a=0,b=0;for(const k in TT){a+=TT[k][0];b+=TT[k][1]}const t=document.getElementById('tot');if(t)t.textContent='푼 문제 '+a+'/25 · 정답 '+b+(a===25?' · '+b*4+'점':'')}")
        js = "const TT={};\n" + js
        nav = [n.replace('>최종 ', '>') for n in nav]
        body = [b.replace('data-nav="최종 ', 'data-nav="').replace('</span>제1회 ', '</span>') for b in body]
    if lv == 'intro':
        rep("const HINT=['','제목·소제목·요약만 훑기','흐름 읽기 · 굵은 글씨만 진하게','핵심 키워드 잡기','본문 정독 + 연상 암기','함정 확인 + 단원 문제','빈칸 떠올리기 · 탭하면 보임','요약·연상 → 최종 점검 · 틀린 문제'];",
            "const M=[0,4,5,6,7],NM=['','읽기','문제','빈칸','복습'],HINT=['','본문을 읽습니다. 모르는 말은 점선을 누르세요','읽은 날 바로 풉니다. 틀려도 해설까지 보세요','다음 날, 가린 말을 떠올립니다. 누르면 보입니다','3~4일 뒤, 틀린 문제만 다시 풉니다'];")
        js = "try{const k='adm_%s';if(!localStorage.getItem(k+'_v2')){localStorage.removeItem(k+'_wrong');localStorage.setItem(k+'_v2','1')}}catch(e){}\n" % key + js
        js = js.replace("main section .mn .s').forEach", "main section .mn .s,main section .vo dt').forEach"); assert '.vo dt' in js
        rep("RK=KEY+'_round';", "RK=KEY+'_step';")
        rep("R=+localStorage.getItem(RK)||+localStorage.getItem('adm_round')||1}", "const o=+localStorage.getItem(KEY+'_round')||0;R=+localStorage.getItem(RK)||(o?Math.max(1,o-3):0)||+localStorage.getItem('adm_step')||1;if(!M[R])R=1}")
        rep("st._r=st._r||{};", "st._r=st._r||{};st._s=st._s||{};")
        rep("if(!st._r[k])st._r[k]=st[k]===true?'1000000':'0000000';", "if(!st._s[k])st._s[k]=(st._r[k]||'0000000').slice(3);")  # 예전 4~7회독 체크를 1~4단계로 이어받음(원래 기록은 지우지 않음)
        js = js.replace("[1,2,3,4,5,6,7].map(n=>'<button type=\"button\" data-n=\"'+n+'\">'+n+'</button>')", "[1,2,3,4].map(n=>'<button type=\"button\" data-n=\"'+n+'\">'+NM[n]+'</button>')")
        rep("<span>회독 체크</span>", "<span>마친 단계</span>")
        rep("const a=st._r[k].split('');a[n-1]=a[n-1]==='1'?'0':'1';st._r[k]=a.join('');st[k]=st._r[k]==='1111111';", "const a=st._s[k].split('');a[n-1]=a[n-1]==='1'?'0':'1';st._s[k]=a.join('');st[k]=st._s[k]==='1111';")
        rep("C7.every(c=>st._r[c.dataset.k][R-1]==='1')", "C7.every(c=>st._s[c.dataset.k][R-1]==='1')")
        rep("최종 점검 문제는 5회독·7회독에서 풉니다.", "최종 점검 문제는 <b>문제</b>와 <b>복습</b> 단계에서 풉니다.")
        rep("m.textContent='📝", "m.innerHTML='📝")
        rep("C7.filter(c=>st._r[c.dataset.k][r-1]==='1')", "C7.filter(c=>st._s[c.dataset.k][r-1]==='1')")
        rep("document.body.dataset.r=R;", "document.body.dataset.r=M[R];")
        rep("const s=st._r[c.dataset.k];", "const s=st._s[c.dataset.k];")
        rep("textContent=R+'회독 '+n", "textContent=NM[R]+' '+n")
        rep("""'<small>회독</small>'+[1,2,3,4,5,6,7].map(""", """[1,2,3,4].map(""")
        rep("""(doneIn(r)===C7.length?'dn':'')+'">'+r+'</button>'""", """(doneIn(r)===C7.length?'dn':'')+'"><i>'+r+'</i>'+NM[r]+'</button>'""")
        rep("document.getElementById('rd').addEventListener('click',e=>{const r=+e.target.dataset.r;if(r)setRound(r)});", "document.getElementById('rd').addEventListener('click',e=>{const b=e.target.closest('button');if(b)setRound(+b.dataset.r)});")
        rep("localStorage.setItem('adm_round',r)", "localStorage.setItem('adm_step',r)")
        rep("""'<span>✅ '+r+'회독 완료!</span>'+(r<7?'<button type="button">'+(r+1)+'회독 시작</button>':'')""", """'<span>'+['','읽기 완료! 이어서 바로 문제를 풀어 보세요','문제 완료! 빈칸은 내일 하면 더 오래 남습니다','빈칸 완료! 복습은 3~4일 뒤에 하세요','이 단원은 끝났습니다'][r]+'</span>'+(r<4?'<button type="button">'+NM[r+1]+' 시작</button>':'')""")
        rep("document.addEventListener('click',e=>{if(R!==6)return;", "document.addEventListener('click',e=>{if(M[R]!==6)return;")
        rep("const qOn=R===5||R===7||", "const qOn=M[R]===5||M[R]===7||")
        rep("    if(!quiz.els.length)return[body];", "    if(!quiz.els.length)return[body];\n    if(M[R]===5){quiz.els=body.els.filter(x=>x.tagName==='H2').concat(quiz.els);return[quiz]}\n    if(M[R]===7)return[{els:kids,t:'📖 요약 + 📝 틀린 문제',quiz:1}];")  # 문제 단계는 바로 문제부터, 복습은 요약과 틀린 문제를 한 장에
        assert "R===5" not in js.replace("M[R]===5", "") and "회독" not in re.sub(r'/\*.*?\*/', '', js, flags=re.S), '회독 표현이 남음'
    if found: js += 'const GL=' + json.dumps({k: [TERMS[LINKED[k]][1], TERMS[LINKED[k]][3], TERMS[LINKED[k]][4]] for k in sorted(found)}, ensure_ascii=False, separators=(',', ':')) + ';' + GJS
    pv = f'<a href="{prev[0]}"><small>← 이전</small>{prev[1]}</a>' if prev else '<a href="index.html"><small>←</small>목차</a>'
    nx = f'<a class="nx" href="{nxt[0]}"><small>다음 →</small>{nxt[1]}</a>' if nxt else '<a class="nx" href="index.html"><small>완주!</small>목차로</a>'
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta["title"]} · 행정법총론 {name}</title>
<meta name="claude:search" content="소방 공채 행정법총론 {name} 단계 학습노트. {meta["title"]} 단원의 핵심 정리, 연상 암기, 함정 포인트와 해설이 있는 문제를 {'4단계(읽기·문제·빈칸·복습)로' if lv == 'intro' else '7회독 구조로'} 공부한다.">
<style>
{css}</style>
{MODE}
</head>
<body>
<header>
  <div class="top"><a class="home" href="index.html">목차</a><span class="lv">{name}</span><h1>{no}. {meta["title"]}</h1>{SEG}<button class="vbtn" id="vbtn" type="button">카드</button><span class="prog" id="prog">0</span></div>
  <div class="bar"><i id="bar"></i></div>
  <nav id="nav">{"".join(nav)}</nav>
  <div class="rd" id="rd"></div>
</header>
<main>
<div class="part">{meta["sub"]}{"<br><b id=tot></b>" if mock else ""}</div>

{chr(10).join(body)}
<p class="note">※ 문제는 출제 유형을 바탕으로 직접 만든 것이며 실제 기출 지문이 아닙니다. 법령은 2027.1.1. 기준으로 확인했습니다. 시험 전 국가법령정보센터에서 최신 내용을 다시 확인하세요. 모르는 말은 <a href="terms.html">용어 사전</a>에서 찾을 수 있습니다.</p>
</main>
<div class="pn">{pv}{nx}</div>
<div class="cbar" id="cbar"><button type="button" id="cpv">◀ 이전</button><div class="ci" id="ci"></div><button type="button" class="nx" id="cnx">다음 ▶</button></div>
<script>
const S={json.dumps(S, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace('],"s', '],\n"s').replace('"],', '"],\n')};
{js}</script>
</body>
</html>
'''

def main():
    pages = []
    for lv in LV:
        for p in sorted((B/'content').glob(f'{lv}-*.txt'), key=lambda x: 0 if x.stem == 'intro-11' else int(x.stem.split('-')[1])):
            m, s = parse(p); g = exam(p.stem)
            if p.stem == 'adv-5':
                for i, q in enumerate(g['q'], 1): q[0] = f'{i}. ' + q[0]
                s += [{'nav': f'최종 {t}', 'title': t, 'final': True, 'h': [], 'q': g['q'][a:b]} for t, a, b in (('1~8번', 0, 8), ('9~16번', 8, 16), ('17~25번', 16, 25))]
            elif g: s.append(g)
            pages.append((p.stem, lv, 0 if p.stem == 'intro-11' else int(p.stem.split('-')[1]), m, s))
    OUT.mkdir(exist_ok=True)
    for i, (k, lv, no, m, s) in enumerate(pages):
        f = lambda j: (pages[j][0] + '.html', f'{LV[pages[j][1]][0]} {pages[j][2]}. {pages[j][3]["title"]}')
        (OUT/f'{k}.html').write_text(page(k.replace('-', ''), lv, no, m, s, (f'{lv}-0.html', f'{LV[lv][0]} 한눈에 보기') if no == (lv != 'intro') else f(i-1), None if i+1 == len(pages) else f(i+1) if pages[i+1][1] == lv else (f'{pages[i+1][1]}-0.html', f'{LV[pages[i+1][1]][0]} 한눈에 보기')))
    tot = sum(len(x['q']) for *_, s in pages for x in s)
    import terms; terms.build(TERMS, MODE, SEG, SEGCSS, OUT, {k: f'{LV[lv][0]} {no}단원' for k, lv, no, *_ in pages})
    import flow; flow.build(MODE, SEG, SEGCSS, OUT, {k: f'{LV[lv][0]} {no}단원' if no else '입문 첫걸음' for k, lv, no, *_ in pages})
    import news, decks; nc = {k: news.build(d, MODE, SEG, SEGCSS, OUT) for k, d in (('intro', news.INTRO), ('basic', decks.BASIC), ('adv', decks.ADV))}
    groups = ''
    DESC = {'intro': '법을 처음 배우는 사람용 · 이야기와 낱말 풀이로 전체 그림 잡기', 'basic': '시험범위 전체 · 1~9 뼈대, 10~16 빈틈 채우기', 'adv': '비교·함정·숫자 · 실전 모의고사'}
    for lv, (name, a, b) in LV.items():
        cards = ''
        for k, l, no, m, s in pages:
            if l != lv: continue
            key = 'adm_' + k.replace('-', '')
            nq = sum(len(x['q']) for x in s); gq = sum(len(x['q']) for x in s if x.get('gi')); gx = f' (기출유형 {gq})' if gq else ''
            cards += f'<a class="card" href="{k}.html" data-key="{key}" data-n="{len(s)}"><div class="ct"><b><span class="no">{no}</span>{m["title"]}</b><span class="pg"></span></div><p>{m["sub"]} · 문제 {nq}{gx}</p><div class="mb"><i></i></div></a>'
        NT = {'intro': '막힌 비상구 사건 하나로 미리 훑기', 'basic': '법정까지 간 실제 사건으로 훑는 1~9단원', 'adv': '답이 반대인 짝과 숫자만 모아 훑기'}
        cards = f'<a class="news" href="{lv}-0.html"><b>{name} 한눈에 보기</b><span>{NT[lv]}, 그림 카드 {nc[lv]}장</span></a>' + cards
        groups += f'<section class="g {lv}"><h2>{name}<small>{DESC[lv]}</small></h2><div class="grid">{cards}</div></section>'
    (OUT/'index.html').write_text((B/'index.tpl').read_text().replace('%%GROUPS%%', groups).replace('%%MODE%%', MODE).replace('%%SEG%%', SEG).replace('%%SEGCSS%%', SEGCSS).replace('%%T%%', str(len(TERMS))).replace('%%N%%', str(len(pages))).replace('%%Q%%', str(tot)))
    print(len(pages), 'pages', tot, 'questions')
    for k, *_, s in pages: print(k, [len(x['q']) for x in s])
main()
