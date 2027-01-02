"""흐름 지도(flow.html): 점검부터 판결 뒤까지 한 장"""
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1d2330;--sub:#5b6475;--line:#dfe3ea;--g:#2b8a3e;--b:#1c6fd1;--r:#c2410c;--hl:#fff3bf}
@media(prefers-color-scheme:dark){:root{--bg:#14161b;--card:#1d2027;--ink:#e7e9ee;--sub:#9aa3b2;--line:#2c313b;--g:#69db7c;--b:#74b3ff;--r:#ffa26b;--hl:#4a3f12}}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.65;word-break:keep-all;overflow-wrap:anywhere}
.wrap{max-width:640px;margin:0 auto;padding:0 14px 48px}
.tp{display:flex;align-items:center;gap:10px;padding:10px 0;position:sticky;top:0;background:var(--bg);z-index:5;border-bottom:1px solid var(--line)}
.tp a{color:var(--ink);text-decoration:none;font-size:13px;border:1px solid var(--line);border-radius:14px;padding:6px 11px;background:var(--card);flex:none}
h1{font-size:19px;margin:0;flex:1}
.in{margin:14px 0 4px}
.fd{margin:16px 0 6px}.fd p{margin:0 0 8px;font-weight:700}
.ws{display:flex;flex-wrap:wrap;gap:7px}
.ws button{border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-size:14.5px;padding:6px 12px;border-radius:8px;cursor:pointer}
h2{font-size:18px;margin:28px 0 10px}h2 small{display:block;font-weight:400;font-size:14px;color:var(--sub)}
.ln{position:relative;padding-left:34px}
.ln::before{content:'';position:absolute;left:13px;top:8px;bottom:8px;width:3px;background:var(--line)}
details{position:relative;background:var(--card);border:1px solid var(--line);border-radius:10px;margin:0 0 10px;scroll-margin-top:64px}
summary{list-style:none;cursor:pointer;padding:11px 40px 11px 13px;position:relative}
summary::-webkit-details-marker{display:none}
summary::after{content:'';position:absolute;right:16px;top:20px;width:8px;height:8px;border-right:2px solid var(--sub);border-bottom:2px solid var(--sub);transform:rotate(45deg)}
details[open]>summary::after{transform:rotate(-135deg);top:24px}
summary b{display:block;font-size:17px}summary span{display:block;font-size:14.5px;color:var(--sub)}
.n{position:absolute;left:-34px;top:12px;width:29px;height:29px;border-radius:50%;background:var(--ink);color:var(--card);font-size:14px;font-weight:700;display:grid;place-items:center;font-style:normal}
.bd{padding:0 14px 13px;border-top:1px solid var(--line)}
.bd ul{margin:10px 0;padding-left:1.15em}.bd li{margin:4px 0}
.bd .q{font-size:13.5px;font-weight:700;color:var(--sub);margin:12px 0 0}
.go{display:flex;flex-wrap:wrap;gap:7px;margin-top:11px}
.go a{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-left:4px solid var(--b);border-radius:6px;padding:5px 11px;font-size:14px}.go a.i{border-left-color:var(--g)}
.fk{display:grid;gap:18px}.fk h3{font-size:16px;margin:0 0 8px;padding-left:10px;border-left:4px solid var(--c)}
.fk .ln::before{background:var(--c);opacity:.45}.fk .n{background:var(--c)}
.hit>summary{background:var(--hl);border-radius:9px}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:15px}th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{font-size:14px;color:var(--sub)}
.nt{font-size:13.5px;color:var(--sub);margin-top:18px}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid var(--b);outline-offset:2px}
html[data-m="tab"] .wrap{max-width:980px;padding:0 20px 60px}html[data-m="tab"] h1{font-size:24px}html[data-m="tab"] body{font-size:17px}
@media(min-width:740px){html[data-m="tab"] .fk{grid-template-columns:1fr 1fr;gap:22px}}
"""
# (번호, id, 제목, 한 줄, 묻는 것, [단원])
G1 = [
 ('1', 'chk', '조사', '소방서가 노래방을 점검하다가 막힌 비상구를 봤다', ['조사할 법의 근거가 있나, 아니면 스스로 협조했나', '조사 7일 전에 미리 알렸나', '조사가 위법하면 그에 따른 처분은 어떻게 되나'], ['basic-5', 'basic-12']),
 ('2', 'tell', '미리 알리고 의견 듣기', '“2주 사용금지를 하려 합니다. 의견을 내세요.”', ['불이익한 처분인가. 거부처분이라면 사전통지는 필요 없다', '청문을 해야 하는 처분인가', '급하거나 불필요해서 생략할 수 있는 경우인가'], ['intro-9', 'basic-5', 'basic-12']),
 ('3', 'doc', '처분서 쓰기', '근거와 이유를 적고 소방서장 이름으로 낸다', ['문서로 했나. 말로만 하면 원칙적으로 무효', '이유를 적었나', '고를 수 있는 처분인가(재량), 답이 정해진 처분인가(기속)', '법에 근거가 있나. 법률유보와 행정입법'], ['intro-1', 'intro-4', 'basic-1', 'basic-3', 'basic-11']),
 ('4', 'send', '보내고, 도착하고', '보내면 성립, 도착하면 효력이 생긴다', ['언제 효력이 생겼나', '주소를 모르면 공고하고 14일, 모두에게 알리는 고시는 적힌 날 또는 5일', '잘못이 있어도 취소되기 전까지 유효한가(공정력)'], ['intro-5', 'basic-11', 'basic-12']),
]
GA = [
 ('가', 'force', '안 지키면: 강제집행', '대신 하기, 돈으로 압박하기, 직접 하기, 압류하기', ['남이 대신할 수 있는 의무인가. 대집행은 이때만', '계고와 통지를 순서대로 했나', '이행강제금은 이행하면 새로 부과하지 못한다'], ['intro-7', 'basic-6', 'basic-13']),
 ('나', 'rush', '너무 급하면: 즉시강제', '명령할 시간이 없어 처분 없이 바로 한다', ['먼저 부과한 의무가 있었나. 있으면 즉시강제가 아니다', '주인을 못 만나면 나중에 고지할 수 있나'], ['intro-7', 'basic-6', 'basic-13']),
 ('다', 'pun', '이미 어긴 것은: 벌과 제재', '벌금, 과태료, 과징금, 영업정지', ['형벌인가 과태료인가', '고의나 과실이 필요한가', '5년이 지나지 않았나'], ['intro-7', 'basic-6', 'basic-13']),
]
GB = [
 ('라', 'appeal', '행정부 안에서: 이의신청·행정심판', '법원에 가기 전에 쓸 수 있는 길', ['꼭 거쳐야 하는 사건인가. 공무원 징계, 세금, 운전면허', '위법뿐 아니라 부당한 것도 다툴 수 있다', '결과를 받은 날부터 90일'], ['intro-2', 'basic-8', 'basic-15']),
 ('마', 'sue', '법원에서: 취소소송', '아래 5번부터 이어진다', ['어떤 소송을 고를까. 취소, 무효확인, 부작위위법확인, 당사자소송', '소송을 내도 처분은 저절로 멈추지 않는다'], ['intro-2', 'intro-3', 'basic-9']),
 ('바', 'pay', '돈으로: 배상과 보상', '위법하면 손해배상, 적법하면 손실보상', ['공무원의 잘못인가, 시설의 잘못인가', '법대로 했는데 생긴 희생인가'], ['intro-10', 'basic-7', 'basic-14']),
]
G2 = [
 ('5', 'gate', '문 앞 검사: 소송요건', '하나라도 빠지면 내용을 보지 않고 각하', ['처분인가(대상적격)', '나에게 법이 지켜 주는 이익이 있나(원고적격)', '처분한 행정청을 상대로 냈나(피고적격)', '이기면 얻는 것이 있나(소의 이익)', '안 날부터 90일, 있은 날부터 1년 안인가(제소기간)'], ['intro-3', 'basic-9', 'basic-15', 'basic-16']),
 ('6', 'stop', '재판 동안 멈추기: 집행정지', '처분을 잠깐 멈추려면 따로 신청한다', ['돌이키기 어려운 손해와 급한 사정이 있나', '거부처분에는 쓸 수 없다'], ['intro-3', 'basic-9']),
 ('7', 'merit', '본안: 처분이 위법한가', '주체, 절차, 형식, 내용을 하나씩 본다', ['처분 당시의 법과 사실로 판단한다', '비례, 평등, 신뢰보호 같은 원칙을 어겼나', '중대하고 명백하면 무효, 아니면 취소', '소송 중에 처분 이유를 바꿔도 되나'], ['intro-3', 'intro-5', 'intro-8', 'basic-2', 'basic-11', 'basic-16']),
 ('8', 'fin', '선고와 확정', '이겨도 확정되어야 처분이 사라진다', ['인용, 기각, 각하를 구별하나', '위법하지만 공익 때문에 기각하는 사정판결인가'], ['intro-6', 'basic-9']),
 ('9', 'power', '판결의 세 가지 힘', '사라지고, 되풀이하지 못하고, 다시 꺼내지 못한다', ['형성력: 처분이 처음부터 없던 것이 된다', '기속력: 행정청은 같은 이유로 다시 못 한다. 이긴 판결에만', '기판력: 끝난 일을 다시 다투지 못한다. 진 판결에도'], ['intro-6', 'basic-9', 'basic-16']),
]
W = [('사전통지', 'tell'), ('청문', 'tell'), ('이유제시', 'doc'), ('기속과 재량', 'doc'), ('송달', 'send'), ('공정력', 'send'), ('계고', 'force'), ('이행강제금', 'force'), ('과태료', 'pun'), ('재결', 'appeal'), ('원고적격', 'gate'), ('제소기간', 'gate'), ('신뢰보호', 'merit'), ('무효와 취소', 'merit'), ('사정판결', 'fin'), ('기속력', 'power')]
JS = """
document.querySelectorAll('.ws button').forEach(b=>b.onclick=()=>{const d=document.getElementById(b.dataset.g);document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));d.open=true;d.classList.add('hit');d.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});d.querySelector('summary').focus({preventScroll:true})});
if(location.hash){const d=document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS')d.open=true}
"""
def build(MODE, SEG, SEGCSS, OUT, names):
    def item(x):
        n, i, t, s, qs, us = x
        go = ''.join(f'<a class="{u[0]}" href="{u}.html">{names[u]}</a>' for u in us)
        return f'<details id="{i}"><summary><i class="n">{n}</i><b>{t}</b><span>{s}</span></summary><div class="bd"><p class="q">문제가 묻는 것</p><ul>' + ''.join(f'<li>{q}</li>' for q in qs) + f'</ul><div class="go">{go}</div></div></details>'
    L = lambda g: '<div class="ln">' + ''.join(item(x) for x in g) + '</div>'
    ids = {x[1] for g in (G1, GA, GB, G2) for x in g}
    assert all(w[1] in ids for w in W)
    html = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>흐름 지도 · 소방 공채 행정법총론 노트</title>
<meta name="description" content="점검부터 처분, 강제, 행정심판, 취소소송, 판결의 효력까지 행정법총론의 순서를 한 장으로 보는 지도.">
<style>{CSS}{SEGCSS}</style>
{MODE}
</head><body><div class="wrap">
<div class="tp"><a href="index.html">목차</a><h1>흐름 지도</h1>{SEG}</div>
<p class="in">막힌 비상구 사건 하나가 점검에서 판결까지 가는 길입니다. 단계를 누르면 그 단계에서 <b>문제가 묻는 것</b>과 공부할 단원이 나옵니다.</p>
<div class="fd"><p>지금 푸는 문제에 이 말이 있다면</p><div class="ws">{"".join(f'<button type="button" data-g="{g}">{w}</button>' for w, g in W)}</div></div>
<h2>처분이 나오기까지</h2>{L(G1)}
<h2>처분이 나온 뒤<small>행정청은 지키게 하려 하고, 국민은 억울하면 다툽니다. 두 길은 동시에 갑니다.</small></h2>
<div class="fk"><div style="--c:var(--r)"><h3>행정청: 지키게 한다</h3>{L(GA)}</div><div style="--c:var(--b)"><h3>국민: 다툰다</h3>{L(GB)}</div></div>
<h2>법원에 간 뒤</h2>{L(G2)}
<h2>헷갈리는 날 다섯 개</h2>
<table><tr><th>날</th><th>무슨 일</th><th>왜 중요한가</th></tr>
<tr><td><b>성립한 날</b></td><td>처분을 밖으로 보냄</td><td>이때부터 처분이 있다</td></tr>
<tr><td><b>있은 날</b></td><td>상대방에게 도착</td><td>효력이 생기고 1년을 센다</td></tr>
<tr><td><b>안 날</b></td><td>처분을 알게 됨</td><td>90일을 센다</td></tr>
<tr><td><b>선고한 날</b></td><td>법원이 판결을 알림</td><td>아직 뒤집힐 수 있다</td></tr>
<tr><td><b>확정된 날</b></td><td>더 다툴 수 없게 됨</td><td>판결의 힘이 생긴다</td></tr></table>
<p class="nt">막힌 비상구 사건은 공부를 위해 지어낸 것입니다.</p>
</div><script>{JS}</script></body></html>
'''
    (OUT/'flow.html').write_text(html)
