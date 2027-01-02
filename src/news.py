"""입문 한눈에 보기(intro-0.html) 생성: 막힌 비상구 사건 하나로 입문 1~7단원을 훑는다."""
import base64, glob, re, subprocess, sys
from pathlib import Path

CH = ['', '법치행정', '다투는 방법', '취소소송의 흐름', '처분의 개념과 종류', '무효와 취소', '판결의 효력', '의무를 안 지킬 때', '일반원칙과 부관', '행정절차와 정보공개', '국가배상과 손실보상']

def T(x, y, s, z=20, a='middle', f='currentColor', c='d', extra=''):
    return f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}" fill="{f}" class="{c}" {extra}>{s}</text>'
def R(x, y, w, h, f='currentColor', r=4, s='none', sw=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {extra}/>'
def P(d, f='none', s='currentColor', sw=6, extra=''):
    return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def C(x, y, r, f='currentColor', s='none', sw=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
def man(x, y, k=1, f='currentColor'):
    return f'<g transform="translate({x} {y}) scale({k})" fill="{f}"><circle cx="0" cy="-34" r="11"/><path d="M-17 20v-24a13 13 0 0 1 13-13h8a13 13 0 0 1 13 13v24z"/></g>'
def svg(body, h=190): return f'<svg viewBox="0 0 320 {h}" aria-hidden="true">{body}</svg>'
def no(x, y, r): return C(x, y, r, 'none', 'currentColor', 9) + P(f'M{x-r*.7} {y-r*.7}L{x+r*.7} {y+r*.7}', sw=9)
BG = 'var(--v)'

V = {
'cover': svg(R(70,8,180,206,'none',6,'currentColor',8) + R(86,24,148,190,'#0b2f1c',2) +
   '<path d="M86 24l52 22v168H86z" fill="currentColor" opacity=".28"/>' +
   P('M176 92h34M196 76l16 16-16 16', sw=8) +
   R(96,158,62,56,'#ffc20e',3) + R(162,172,58,42,'#ffc20e',3) + R(118,112,60,46,'#ffc20e',3) +
   P('M96 176h62M162 186h58M118 126h60', s='#8a6500', sw=3) + P('M30 214h260', sw=8), 222),
'flow': svg(P('M30 92L66 62l36 30z','currentColor',sw=4) + R(34,98,10,34) + R(61,98,10,34) + R(88,98,10,34) + R(26,136,80,10) + T(66,174,'국회') +
   P('M116 112h22M130 102l10 10-10 10', sw=5) + R(150,62,50,84,'currentColor',4) + P('M160 62v84', s=BG, sw=3) + T(180,111,'법',26,f=BG) + T(175,174,'법률') +
   P('M210 112h22M224 102l10 10-10 10', sw=5) + man(268,126,1.15) + P('M246 84h44', sw=7) + P('M254 82a14 14 0 0 1 28 0z','currentColor',sw=3) + T(268,174,'소방서장')),
'twolaw': svg(R(22,30,124,22) + T(84,47,'법',18,f=BG) + R(44,84,80,54,'none',4,'currentColor',5) + T(84,119,'행정',24) + P('M84 78V60M75 68l9-9 9 9', sw=4) + P('M74 55l20 0', s='none') + T(84,176,'법률우위') +
   P('M160 24v146', sw=2, extra='opacity=".5"') +
   R(174,122,124,22) + T(236,139,'법',18,f=BG) + R(196,62,80,54,'none',4,'currentColor',5) + T(236,97,'행정',24) + T(236,176,'법률유보')),
'fence': svg(R(18,34,142,112,'none',6,'currentColor',6) + R(36,98,106,32,'none',16,'currentColor',3) + T(89,121,'행정규칙',19) +
   R(36,54,206,32,'currentColor',16) + T(139,77,'법규명령',19,f=BG) + P('M244 70h18M256 58l12 12-12 12', sw=6) +
   man(284,98,.72) + man(262,132,.72) + man(300,140,.72) + T(89,174,'기관 안') + T(272,174,'국민')),
'doors': svg(R(34,28,104,122,'none',4,'currentColor',6) + C(122,92,5) + T(86,84,'위원회',24) + T(86,178,'행정심판') +
   R(182,28,104,122,'currentColor',4) + C(270,92,5,BG) + T(234,84,'법원',26,f=BG) + T(234,178,'항고소송')),
'updown': svg(R(44,26,76,40) + T(82,53,'행정청',19,f=BG) + P('M82 76v28M70 94l12 12 12-12', sw=6) + man(82,140,.8) + T(82,178,'항고소송') +
   P('M160 24v146', sw=2, extra='opacity=".5"') + man(200,116,1) + man(276,116,1) + P('M222 98h32M228 90l-8 8 8 8M248 90l8 8-8 8', sw=4) + T(238,178,'당사자소송')),
'money': svg(R(24,34,124,58,'currentColor',4) + T(86,72,'위법',28,f=BG) + P('M86 100v20M76 112l10 10 10-10', sw=5) + T(86,152,'손해배상',25) +
   R(172,34,124,58,'none',4,'currentColor',6) + T(234,72,'적법',28) + P('M234 100v20M224 112l10 10 10-10', sw=5) + T(234,152,'손실보상',25)),
'gates': svg(''.join(f'<path d="M{22+i*70} 142V74a29 29 0 0 1 58 0v68" fill="none" stroke="currentColor" stroke-width="7"/>' + T(51+i*70,112,t,30) for i,t in enumerate('대원소제')) + P('M12 160h290M290 148l14 12-14 12', sw=6)),
'cal': svg(''.join(R(x,34,124,112,'currentColor',8) + R(x,34,124,28,'var(--ink2)',8) + R(x+28,24,8,20,'var(--ink2)',4) + R(x+88,24,8,20,'var(--ink2)',4) + T(x+62,118,t,44,f=BG) + T(x+62,176,b,20) for x,t,b in ((26,'90일','안 날부터'),(170,'1년','있은 날부터')))),
'tag': svg(P('M58 96C30 70 24 40 50 28s46 16 38 40', sw=5) + '<path d="M84 58l34-24h168a8 8 0 0 1 8 8v92a8 8 0 0 1-8 8H118L84 118z" fill="currentColor"/>' + C(106,88,9,BG) + T(206,84,'1차 위반',34,f=BG) + T(206,116,'다음엔 더 무겁게',18,f=BG) + T(160,178,'처분은 끝나도 꼬리표는 남는다',18)),
'quad': svg(''.join(R(x,y,134,66,f,4,'currentColor',5) + T(x+67,y+44,t,28,f=g) for x,y,t,f,g in ((22,20,'주체','none','currentColor'),(164,20,'절차','currentColor',BG),(22,96,'형식','currentColor',BG),(164,96,'내용','none','currentColor')))),
'stop': svg('<path d="M196 22h56l40 40v56l-40 40h-56l-40-40V62z" fill="currentColor"/>' + T(224,84,'집행',30,f=BG) + T(224,118,'정지',30,f=BG) + P('M22 116h104M112 102l16 14-16 14', sw=8) + R(30,58,62,36,'none',4,'currentColor',5) + T(61,83,'소송',20) + T(75,160,'처분은 계속',18)),
'four': svg(''.join(R(20+i*72,34,64,64,'currentColor' if i%2==0 else 'none',4,'currentColor',5) + T(52+i*72,79,t,36,f=BG if i%2==0 else 'currentColor') for i,t in enumerate('청구법공')) + P('M52 106v14h216v-14M160 120v12', sw=4) + T(160,168,'처분',32)),
'fork': svg(P('M84 150V46M68 62l16-18 16 18', sw=9) + T(84,182,'기속') + P('M236 150v-36M236 114L190 58M236 114V46M236 114l46-56M186 76l2-20 20 4M224 60l12-14 12 14M264 60l20-4 2 20', sw=7) + T(236,182,'재량') + P('M160 24v146', sw=2, extra='opacity=".5"')),
'three': svg(C(44,62,20,'none','currentColor',9) + P('M58 76l38 38M80 98l-12 12M92 110l-10 10', sw=9) + T(62,166,'허가',26) +
   R(124,70,72,54,'currentColor',3) + R(118,52,84,20,'currentColor',3) + P('M160 52v72', s=BG, sw=7) + P('M160 50c-24-4-28-28-12-28 10 0 12 14 12 28 0-14 2-28 12-28 16 0 12 24-12 28', sw=5) + T(160,166,'특허',26) +
   R(226,34,72,90,'none',3,'currentColor',6) + P('M240 56h44M240 72h44M240 88h16', sw=5) + C(280,106,17,'currentColor') + T(280,113,'인',18,f=BG) + T(262,166,'인가',26)),
'paper': svg('<path d="M40 30l62-4 28 26-6 92-70 6-26-30z" fill="none" stroke="currentColor" stroke-width="6" stroke-linejoin="round"/>' + P('M52 52l52 20-40 28 50 24M44 104l34-34', sw=4) + T(84,178,'무효') +
   R(190,26,88,120,'currentColor',3) + P('M204 50h60M204 66h60M204 82h34', s=BG, sw=5) + '<g transform="rotate(-14 250 116)">' + C(250,116,25,'currentColor',BG,5) + T(250,123,'취소',19,f=BG) + '</g>' + T(234,178,'취소')),
'venn': svg('<circle cx="122" cy="86" r="66" fill="currentColor" opacity=".3"/><circle cx="198" cy="86" r="66" fill="currentColor" opacity=".3"/>' + C(122,86,66,'none','currentColor',5) + C(198,86,66,'none','currentColor',5) + '<path d="M160 32a66 66 0 0 1 0 108a66 66 0 0 1 0-108z" fill="currentColor"/>' + T(92,94,'중대',26) + T(228,94,'명백',26) + T(160,94,'무효',22,f=BG) + T(160,180,'둘 다 해당해야 무효',18)),
'speech': svg('<path d="M34 28h150a10 10 0 0 1 10 10v68a10 10 0 0 1-10 10H92l-26 28v-28H34a10 10 0 0 1-10-10V38a10 10 0 0 1 10-10z" fill="currentColor"/>' + T(109,68,'비상구',25,f=BG) + T(109,98,'고치세요!',25,f=BG) + R(222,46,70,88,'none',3,'currentColor',6) + P('M236 68h42M236 84h42M236 100h26', sw=5) + T(257,166,'문서',22) + T(109,174,'말로만',22)),
'scale': svg(P('M160 28v112M118 146h84M62 54l196-10', sw=7) + P('M62 54L32 108h60zM258 44l-30 54h60z', sw=4) + '<path d="M28 108h68a34 22 0 0 1-68 0z" fill="currentColor"/><path d="M224 98h68a34 22 0 0 1-68 0z" fill="currentColor"/>' + T(62,158,'공익') + T(258,148,'사익') + C(160,28,8)),
'erase': svg(P('M30 104h206', sw=6, extra='stroke-dasharray="3 14"') + C(36,104,12,'none','currentColor',5) + C(286,104,12) + T(36,146,'처분한 날',17,'start',extra='dx="-14"') + T(302,146,'판결 확정',17,'end') + '<g transform="rotate(-20 190 74)">' + R(150,50,92,42,'currentColor',6) + R(150,50,30,42,'var(--ink2)',6) + '</g>' + P('M232 40H84M100 26L82 40l18 14', sw=6)),
'repeat': svg(R(26,36,84,104,'currentColor',3) + T(68,82,'비상구',20,f=BG) + T(68,108,'폐쇄',20,f=BG) + P('M122 88h22M136 78l10 10-10 10', sw=5) + '<g opacity=".55">' + R(160,36,84,104,'currentColor',3) + T(202,82,'비상구',20,f=BG) + T(202,108,'폐쇄',20,f=BG) + '</g>' + no(238,88,48) + T(160,176,'같은 사건, 같은 이유는 안 된다',18)),
'lock': svg(P('M124 80V58a36 36 0 0 1 72 0v22', sw=11) + R(100,80,120,78,'currentColor',8) + T(160,130,'확정',36,f=BG) + P('M28 120h46M58 106l16 14-16 14M292 120h-46M262 106l-16 14 16 14', sw=7)),
'apt': svg(R(30,62,54,92) + R(94,34,60,120) + R(164,50,54,104) + ''.join(R(x,y,10,12,BG,1) for x0,y0,n in ((40,74,5),(106,46,6),(174,62,5)) for j in range(n) for x in (x0,x0+22) for y in (y0+j*17,)) + P('M18 156h284', sw=6) + '<g transform="rotate(-10 258 78)">' + R(222,48,74,58,'none',5,'currentColor',6) + T(259,88,'위법',30) + '</g>'),
'time': svg(P('M150 88H34M52 70L32 88l20 18M170 88h116M268 70l20 18-20 18', sw=8) + R(152,48,16,80,'currentColor',3) + T(92,56,'벌',34) + T(232,56,'강제',34) + T(84,142,'지난 위반') + T(236,142,'앞으로 이행') + T(160,172,'지금',18)),
'table': svg(''.join(T(x,58,t,24) + (C(x,110,28,'none','currentColor',9) if ok else P(f'M{x-24} 86l48 48M{x+24} 86l-48 48', sw=10)) + T(x,172,b,16) for x,t,ok,b in ((58,'철거',1,'남이 대신 가능'),(162,'퇴거',0,'본인만 가능'),(266,'영업정지',0,'안 하는 의무')))),
'truck': svg('<path d="M20 58h120v72H20zM146 74h34l22 28v28h-56z" fill="currentColor"/>' + R(154,82,20,18,BG,2) + P('M32 50h104M44 42v16M68 42v16M92 42v16M116 42v16', sw=4) + T(80,104,'119',32,f=BG) + C(52,136,15,'currentColor',BG,5) + C(160,136,15,'currentColor',BG,5) + P('M212 92l10 0M210 78l10-6M210 108l10 6', sw=4) +
   '<g transform="rotate(9 264 122)"><path d="M228 126v-18l16-4 12-18h26l12 18 12 6v16z" fill="#ffc20e"/>' + C(246,128,10,'#1b1b1b') + C(290,128,10,'#1b1b1b') + '</g>' + P('M14 156h292', sw=5)),
'ticket': svg(''.join('<path d="M%d 40h124v32a12 12 0 0 0 0 24v32H%dV96a12 12 0 0 0 0-24z" fill="%s" stroke="currentColor" stroke-width="5"/>' % (x,x,f) + T(x+62,94,t,34,f=g) + T(x+62,168,b,20) for x,t,b,f,g in ((22,'벌금','전과 남음','currentColor',BG),(174,'과태료','전과 없음','none','currentColor')))),
'trust': svg(''.join(R(14+i*76,54,64,64,'currentColor' if i%2==0 else 'none',4,'currentColor',5) + T(46+i*76,96,t,25,f=BG if i%2==0 else 'currentColor') for i,t in enumerate(('말','믿음','행동','배신'))) + ''.join(P(f'M{80+i*76} 86h8', sw=5) for i in range(3)) + T(160,154,'네 칸이 이어져야 보호',19)),
'attach': svg(R(24,30,118,112,'currentColor',4) + T(83,62,'허가',26,f=BG) + ''.join(T(83,86+i*21,t,17,f=BG) for i,t in enumerate(('조건','기한','철회권'))) + P('M150 86h40', sw=5, extra='stroke-dasharray="8 8"') + R(198,54,98,64,'none',4,'currentColor',6) + T(247,95,'부담',28) + T(83,172,'한 몸',19) + T(247,172,'따로 다툰다',19)),
'steps4': svg(''.join(R(18+i*72,118-i*26,68,40+i*26,'currentColor' if i<2 else 'none',3,'currentColor',5) + T(52+i*72,144-i*26,t,21,f=BG if i<2 else 'currentColor') for i,t in enumerate(('통지','의견','이유','문서'))) + T(88,182,'불이익할 때',17) + T(232,182,'언제나',17)),
'info': svg(man(58,112,1.35) + T(58,172,'모든 국민',19) + P('M104 92h42M132 78l16 14-16 14', sw=7) + '<path d="M172 48h46l12 14h66v84H172z" fill="currentColor"/>' + T(228,102,'점검 기록',21,f=BG) + T(228,128,'10일 안에',18,f=BG) + T(228,172,'공공기관',19)),
'twofault': svg(man(82,92,1.45) + T(82,148,'사람',26) + T(82,176,'과실 필요',17) + P('M160 24v146', sw=2, extra='opacity=".5"') + R(214,22,48,86,'currentColor',10) + C(238,42,10,BG) + C(238,65,10,BG) + C(238,88,10,BG) + R(234,108,8,14) + T(238,148,'시설',26) + T(238,176,'과실 안 따짐',17)),
'paylist': svg(''.join(T(x,58,t,20) + (C(x,106,28,'none','currentColor',9) if ok else P(f'M{x-24} 82l48 48M{x+24} 82l-48 48', sw=10)) + T(x,168,b,16) for x,t,ok,b in ((56,'다른 건물',1,'급히 부숨'),(162,'도운 시민',1,'명령 따르다 다침'),(266,'불법주차',0,'출동 방해')))),
}

# (장, 색, 그림, 제목, 본문[], 주의)
CARDS = [
(0,'g','cover','막힌 비상구,<br>2주 사용금지',['소방서장이 비상구를 막아 둔 노래방에 2주 사용금지 처분을 했습니다. 업주는 억울하다고 합니다.','이 가상 사건을 따라가며 입문을 훑습니다. <b>첫걸음</b>을 먼저 읽으면 더 쉽습니다.'],None),
(1,'g','flow','소방서장 마음대로<br>문을 닫게 할 수 없다',['국민에게 영향을 주는 일은 국회가 만든 <b>법률</b>에 따라야 합니다. 이 원칙이 <b>법치행정</b>입니다.'],None),
(1,'b','twolaw','우위는 천장,<br>유보는 받침대',['<b>법률우위</b>: 법을 어기지 마라. 모든 행정에 적용됩니다.','<b>법률유보</b>: 법에 근거가 있어야 한다. 권리를 제한하거나 의무를 지우는 일, 국민생활에 중요한 일에 적용됩니다.'],None),
(1,'g','fence','국민까지 묶는 법,<br>안에서만 쓰는 법',['<b>법규명령</b>(시행령·시행규칙)은 국민과 법원도 지켜야 합니다. 보통 법률이 맡겨야(위임) 만들 수 있습니다.','<b>행정규칙</b>(훈령·지침)은 기관 안에서만 통합니다.'],'이름이 비슷한 ‘시행규칙’은 법규명령입니다.'),
(2,'g','doors','업주가 두드릴<br>두 개의 문',['<b>행정심판</b>은 위원회가 봅니다. 법을 어겼는지(위법)뿐 아니라 알맞은지(부당)도 봅니다.','<b>항고소송</b>은 법원이 법을 어겼는지만 봅니다. 보통은 심판을 거치지 않고 바로 소송해도 됩니다.'],'“허가를 해 줘라”라고 명령하는 것은 행정심판에서만 됩니다.'),
(2,'b','updown','찍어 누르면 항고,<br>마주 앉으면 당사자',['사용금지 같은 <b>처분</b>은 위에서 내려오니 항고소송으로 다툽니다.','소방관이 <b>초과근무수당</b>을 달라고 할 때는 나라와 대등한 관계라 당사자소송입니다.'],None),
(2,'g','money','위법하면 손해배상,<br>적법하면 손실보상',['공무원의 잘못으로 손해를 입었다면 <b>국가배상</b>입니다.','적법하게 불을 끄다 옆 건물을 부쉈다면 <b>손실보상</b>입니다.'],None),
(3,'b','gates','법원 앞 네 관문,<br>대·원·소·제',['<b>대상</b>: 다툴 만한 처분인가','<b>원고</b>: 소송할 자격이 있는 사람인가','<b>소의 이익</b>: 이기면 얻는 것이 있는가','<b>제소기간</b>: 늦지 않게 냈는가'],'하나라도 빠지면 내용을 보지 않고 돌려보냅니다(각하).'),
(3,'y','cal','둘 중 하나라도<br>지나면 끝',['취소소송은 처분이 있음을 <b>안 날부터 90일</b>, 처분이 <b>있은 날부터 1년</b> 안에 내야 합니다.'],'처음부터 효력이 없는(무효) 처분을 다툴 때는 기간 제한이 없습니다.'),
(3,'y','tag','2주가 지났어도<br>다툴 수 있다',['사용금지 기간이 끝나면 원칙적으로 소송할 이익이 없습니다.','그런데 ‘2차 위반은 더 무겁게’라는 규칙이 있으면, 기록을 지울 이익이 있어 소송할 수 있습니다.'],None),
(3,'b','quad','법정 안에서는<br>주·절·형·내를 본다',['할 수 있는 기관이(<b>주체</b>), 미리 알리고 의견을 듣고(<b>절차</b>), 문서로(<b>형식</b>), 법에 맞게(<b>내용</b>) 했는지 봅니다.','처분이 잘못됐으면 원고가 이기고(<b>인용</b>), 맞으면 집니다(<b>기각</b>).'],'각하는 문 앞에서 돌려보낸 것, 기각은 들어와서 진 것입니다.'),
(3,'r','stop','소송을 걸어도<br>처분은 멈추지 않는다',['판결 전에 2주가 지나가 버릴 수 있습니다. 그래서 <b>집행정지</b>를 따로 신청합니다.','돌이키기 어려운 손해가 생기고 급해야 받아들여집니다.'],None),
(4,'b','four','처분이 되려면<br>청·구·법·공',['<b>행정청</b>이, <b>구체적인</b> 일에, <b>법</b>대로, 힘(<b>공권력</b>)을 써서 내 권리와 의무를 바꾸는 것.','2주 사용금지는 네 가지를 모두 갖춘 처분입니다.'],'안내·권고는 권리와 의무를 직접 건드리지 않아 처분이 아닙니다.'),
(4,'g','fork','외길이면 기속,<br>갈림길이면 재량',['‘하여야 한다’는 꼭 해야 하는 <b>기속행위</b>, ‘할 수 있다’는 고를 수 있는 <b>재량행위</b>입니다.','고를 수 있어도 지나치면 법원이 취소합니다.'],None),
(4,'g','three','열어 주고,<br>새로 주고, 완성하고',['<b>허가</b>: 막아 둔 자유를 푼다. 음식점 영업허가, 운전면허','<b>특허</b>: 없던 권리를 준다. 개인택시면허, 도로점용허가','<b>인가</b>: 남의 계약을 완성한다. 토지거래허가'],'이름이 아니라 하는 일로 구별합니다.'),
(5,'r','paper','무효는 휴지,<br>취소는 도장 찍힐 때까지 유효',['<b>무효</b>인 처분은 처음부터 효력이 없습니다.','<b>취소할 수 있는</b> 처분은 위법해도 취소되기 전까지 유효합니다.'],None),
(5,'r','venn','중대하고 명백해야<br>무효',['잘못이 아주 크고(중대), 누가 봐도 뻔해야(명백) 무효입니다. 아니면 취소해야 없어집니다.','미리 알리지 않은 처분은 보통 <b>취소</b>할 처분입니다. 권한 없는 사람이 한 처분은 <b>무효</b>입니다.'],None),
(5,'r','speech','말로 한 소방명령은<br>무효',['처분은 원칙적으로 <b>문서</b>로 해야 합니다.','말로만 한 소방시설 시정명령은 무효라서, 따르지 않았다고 처벌할 수 없습니다.'],'급하거나 가벼운 일은 말로도 할 수 있습니다. 달라고 하면 문서를 주어야 합니다.'),
(5,'b','scale','효과 있나, 덜 아픈가,<br>저울이 맞나',['2주가 너무 무거운지는 <b>비례원칙</b>으로 잽니다.','효과가 있고, 덜 아픈 방법이고, 얻는 것이 잃는 것보다 커야 합니다. 지나치면 위법합니다.'],None),
(6,'g','erase','이기면 처분은<br>처음부터 없던 일',['취소판결이 확정되면 처분은 <b>처분한 날로 거슬러</b> 효력을 잃습니다. 행정청이 따로 취소할 필요가 없습니다.'],'‘판결이 확정된 때부터 효력을 잃는다’는 틀린 지문입니다.'),
(6,'r','repeat','같은 이유로<br>또 처분하면 무효',['원고가 이기면 행정청은 판결을 따라야 합니다. 이 힘이 <b>기속력</b>입니다.','다른 날 소화기가 없었던 일로 처분하거나, 빠뜨린 절차를 지켜 다시 처분하는 것은 됩니다.'],None),
(6,'b','lock','끝난 재판은<br>다시 뒤집지 못한다',['끝난 판결과 반대되는 말을 못 하게 막는 힘이 <b>기판력</b>입니다.','취소소송에서 졌다면, 같은 처분이 무효라고 다시 소송해도 이길 수 없습니다.'],'기판력은 이기든 지든 생기고, 기속력은 원고가 이긴 판결에만 생깁니다.'),
(6,'y','apt','네 말이 맞지만<br>취소는 못 한다',['취소하면 모두에게 너무 큰 피해가 생길 때, 법원은 원고를 지게 합니다. 이것이 <b>사정판결</b>입니다.','대신 판결문에 ‘처분이 위법하다’고 적고, 소송비용은 행정청이 냅니다.'],'무효인 처분에는 사정판결을 할 수 없습니다.'),
(7,'g','time','강제는 앞을 보고<br>벌은 뒤를 본다',['이번에는 업주가 의무를 안 지킬 때입니다.','<b>행정강제</b>는 앞으로 지키게 하고, <b>행정벌</b>은 지난 위반을 벌합니다. 그래서 둘을 함께 쓸 수 있습니다.'],None),
(7,'b','table','남이 대신할 수 있어야<br>대집행',['<b>대집행</b>은 대신 해 주고 비용을 받는 것입니다.','안 되는 의무는 <b>이행강제금</b>으로 압박하고, 밀린 돈은 재산을 <b>압류</b>해 팔아서 걷습니다.'],None),
(7,'r','truck','소방차를 막은<br>불법주차, 밀 수 있다',['급해서 의무를 명할 틈이 없으면 바로 실력을 씁니다. 이것이 <b>즉시강제</b>입니다.','소방활동을 방해한 불법주차 차량은 손실보상에서도 빠집니다.'],None),
(7,'y','ticket','벌금은 형사재판,<br>과태료는 60일',['<b>벌금</b>은 형벌입니다. <b>과태료</b>는 통지받은 날부터 60일 안에 이의제기하면 효력을 잃고 법원의 과태료 재판으로 갑니다.'],'과태료 부과는 취소소송으로 다투지 않습니다.'),
(8,'b','trust','말·믿음·행동·배신,<br>네 칸이 이어져야',['소방서가 괜찮다고 <b>공식으로</b> 답해서 업주가 그대로 공사했다면, 나중에 말을 뒤집으면 안 됩니다. 이것이 <b>신뢰보호</b>입니다.','차별하지 마라(<b>평등</b>), 상관없는 것을 묶지 마라(<b>부당결부금지</b>)도 지켜야 합니다.'],'업주가 거짓 도면을 냈다면 보호받지 못합니다.'),
(8,'g','attach','허가에 붙는<br>꼬리, 부관',['부관은 허가에 덧붙이는 조건이나 의무입니다. <b>조건·기한</b>은 허가와 한 몸이라 따로 다툴 수 없습니다.','의무를 하나 더 지우는 <b>부담</b>만 따로 떼어 소송할 수 있습니다.'],None),
(9,'b','steps4','처분하기 전에<br>밟는 네 계단',['사용금지처럼 불이익한 처분은 미리 <b>알리고</b> 의견을 <b>듣습니다</b>.','모든 처분은 원칙적으로 <b>이유</b>를 밝히고 <b>문서</b>로 합니다.'],'신청을 거절할 때는 미리 알리지 않아도 되지만, 이유는 적어야 합니다.'),
(9,'g','info','무엇을 보고 처분했나,<br>정보공개 청구',['업주는 점검 기록을 보여 달라고 청구할 수 있습니다. <b>모든 국민</b>이 할 수 있고, 기관은 <b>10일</b> 안에 정합니다.'],'감출 부분이 섞여 있어도 나눌 수 있으면 나머지는 보여 줍니다.'),
(10,'b','twofault','사람은 과실을 묻고,<br>시설은 묻지 않는다',['<b>공무원</b>이 법을 어겨 해를 끼쳤다면, 일부러 했거나 실수가 있어야 나라가 배상합니다.','<b>도로·신호등</b> 같은 시설의 문제는 실수가 없어도 배상합니다.'],'공무원 개인은 일부러 했거나 큰 실수일 때만 직접 책임집니다.'),
(10,'y','paylist','불을 끄다 생긴 손실,<br>누가 보상받나',['소방관이 법대로 했어도, 혼자만 크게 <b>희생</b>한 사람에게는 보상합니다.','출동길을 막은 <b>불법주차</b> 차량은 빠집니다.'],None),
]
ENDTXT = ['법에 근거가 있나','어느 문으로 가나','관문을 넘어 이길 수 있나','무엇이 처분인가','무효인가 취소인가','이긴 뒤에는 어떻게 되나','안 지키면 어떻게 하나','재량에도 선이 있나','처분 전에 무엇을 하나','손해는 누가 메우나']

def font(D):
    txt = ''.join(re.sub(r'<[^>]+>', '', c[3]) for c in D['cards']) + ''.join(re.sub(r'<[^>]+>', '', v) for v in D['v'].values()) + D['h1'] + D['endh'] + '0123456789장,.·!?‘’'
    chars = sorted(set(txt) - set('\n ·'))
    from fontTools.ttLib import TTFont
    from fontTools import subset
    from fontTools.merge import Merger
    import tempfile, os
    need, tmp = set(map(ord, chars)), []
    d = tempfile.mkdtemp()
    # 그림 카드 제목 글꼴(OFL): npm pack @fontsource/black-han-sans@6.0.1 을 풀어 이 폴더의 font/package 에 둔다
    files = sorted(glob.glob(str(Path(__file__).parent/'font/package/files/*.woff2')) or glob.glob('/home/claude/font/package/files/*.woff2'))
    if not files: raise SystemExit('그림 카드 글꼴이 없습니다. news.py 의 font() 주석을 보고 내려받으세요.')
    for f in files:
        t = TTFont(f); have = need & set(t.getBestCmap())
        if not have: continue
        o = subset.Options(); o.layout_features = []; o.notdef_outline = True; o.hinting = False
        s = subset.Subsetter(o); s.populate(unicodes=have); s.subset(t); t.flavor = None
        p = os.path.join(d, f'{len(tmp)}.ttf'); t.save(p); tmp.append(p); need -= have
    m = Merger().merge(tmp) if len(tmp) > 1 else TTFont(tmp[0])
    m.flavor = 'woff2'; out = os.path.join(d, 'o.woff2'); m.save(out)
    if need - {32}: print('폰트에 없는 글자', ''.join(map(chr, need)))
    return base64.b64encode(Path(out).read_bytes()).decode()

CSS = """
:root{--g:#00803c;--b:#0058a8;--y:#ffc20e;--r:#c4142b;--ink:#15211a;--ink2:#15211a;--sub:#4d5b53;--bg:#dfe7e1;--card:#fff;--line:#c6d1c9;--acc2:#0058a8}
@media(prefers-color-scheme:dark){:root{--bg:#0d1410;--card:#1a231d;--ink:#eef4ef;--sub:#a9b8ae;--line:#334037;--acc2:#6bb3ff}}
*{box-sizing:border-box;min-width:0}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;display:flex;flex-direction:column;height:100dvh;word-break:keep-all;overflow-wrap:anywhere}
.d,h1,h2{font-family:"BHS","Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-weight:400}
header{flex:none;width:100%;max-width:1240px;margin:0 auto;padding:10px 14px 6px}
.tp{display:flex;align-items:center;gap:10px}
.tp a{color:var(--ink);text-decoration:none;font-size:13px;border:1px solid var(--line);border-radius:14px;padding:6px 11px;background:var(--card);flex:none}
h1{font-size:17px;margin:0;flex:1;letter-spacing:-.01em}
.ch{display:flex;gap:4px;margin:10px 0 0}
.ch button{flex:var(--n) 1 0;height:26px;padding:10px 0;border:0;background:none;cursor:pointer}
.ch i{display:block;height:6px;background:var(--line);border-radius:3px;overflow:hidden}.ch b{display:block;height:100%;width:0;background:var(--lv)}
.now{font-size:13px;color:var(--sub);min-height:20px}
.rail{flex:1;display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;gap:12px;padding:4px max(14px,calc((100vw - 460px)/2)) 6px;outline-offset:-3px}
.rail::-webkit-scrollbar{display:none}
.c{flex:0 0 100%;max-width:460px;scroll-snap-align:center;background:var(--card);border-radius:16px;display:flex;flex-direction:column;overflow:hidden;height:100%;max-height:760px}
.v{flex:0 1 44%;min-height:150px;position:relative;display:grid;place-items:center;background:var(--v);color:#fff;padding:22px 20px}
.v:before{content:"";position:absolute;inset:8px;border:2px solid currentColor;border-radius:9px;pointer-events:none}
.v svg{width:100%;height:100%;max-width:400px;display:block;position:relative}
.cg{--v:var(--g)}.cb{--v:var(--b)}.cr{--v:var(--r)}.cy{--v:var(--y)}.cy .v{color:#1b1b1b}
.v{--ink2:#15211a}.cy .v{--ink2:#7a5b00}
.t{flex:1;padding:16px 20px 14px;overflow:auto;display:flex;flex-direction:column}
h2{font-size:27px;line-height:1.22;margin:0 0 10px;letter-spacing:-.01em;text-wrap:balance}
.t p{margin:0 0 8px;font-size:16px;line-height:1.55}
.t p b{font-weight:700}.t p small{font-size:.8em;color:var(--sub);white-space:nowrap}
.w{display:flex;gap:9px;align-items:flex-start;margin-top:4px!important;font-size:14.5px!important;line-height:1.45!important}
.w svg{flex:none;width:22px;height:20px;margin-top:1px}
.more{margin-top:auto;align-self:flex-start;font-size:14px;color:var(--ink);padding:7px 0 2px;text-underline-offset:4px}
.cover .v{flex-basis:54%}.cover h2{font-size:34px}
.key{display:flex;flex-wrap:wrap;gap:6px 14px;margin:auto 0 0;padding:0;list-style:none;font-size:13px;color:var(--sub)}
.key li{display:flex;align-items:center;gap:6px}.key i{width:13px;height:13px;border-radius:3px;background:var(--v)}
.end{padding:20px 20px 16px;overflow:auto}
.end ol{list-style:none;margin:6px 0 14px;padding:0;border-left:5px solid var(--lv)}
.end li a{display:block;padding:8px 0 8px 16px;color:var(--ink);text-decoration:none;position:relative}
.end li a:before{content:"";position:absolute;left:-11px;top:16px;width:9px;height:9px;border-radius:50%;background:var(--card);border:4px solid var(--lv)}
.end li b{display:block;font-size:16px}.end li span{font-size:13.5px;color:var(--sub)}
.end li a:hover b{text-decoration:underline;text-underline-offset:4px}
.many li a{padding:4px 0 4px 16px}.many li a:before{top:11px}.many h2{margin-bottom:6px}.many ol{margin-bottom:10px}
.cta{display:block;text-align:center;background:var(--lv);color:#fff;font-weight:700;border-radius:10px;padding:13px;text-decoration:none}
footer{flex:none;width:100%;max-width:560px;margin:0 auto;padding:6px 14px max(10px,env(safe-area-inset-bottom));display:flex;align-items:center;gap:10px}
footer button{flex:1;border:0;border-radius:10px;padding:13px;font:inherit;font-weight:700;font-size:16px;background:var(--ink);color:var(--card);cursor:pointer}
footer #pv{background:var(--card);color:var(--ink);border:1px solid var(--line)}
footer button:disabled{opacity:.4;cursor:default}
footer output{flex:none;min-width:72px;text-align:center;font-variant-numeric:tabular-nums;font-size:15px}
a:focus-visible,button:focus-visible,.rail:focus-visible{outline:3px solid var(--acc2);outline-offset:2px}
html[data-m="tab"] h1{font-size:22px}html[data-m="tab"] .now{font-size:15px}
html[data-m="tab"] .tp a{font-size:14.5px}
@media(min-width:740px){
html[data-m="tab"] .rail{max-width:1240px;width:100%;margin:0 auto;padding:6px 14px 10px;gap:16px;scroll-padding:0 14px;align-items:center}
html[data-m="tab"] .c{flex:0 0 calc((100% - 32px)/3);max-width:none;scroll-snap-align:start}
html[data-m="tab"] footer{max-width:640px}}
@media(min-width:740px) and (max-width:979px){html[data-m="tab"] .c{flex-basis:calc((100% - 16px)/2)}html[data-m="tab"] h2{font-size:29px}html[data-m="tab"] .t p{font-size:17px}}
@media(min-height:780px){h2{font-size:30px}.t p{font-size:17px}.w{font-size:15.5px!important}}
@media(max-height:690px){.end li a{padding:5px 0 5px 16px}.end li a:before{top:12px}.cta{padding:10px}h2{font-size:23px}.t p{font-size:15px}.v{flex-basis:38%;padding:16px}.cover .v{flex-basis:44%}.cover h2{font-size:28px}}
@media(prefers-reduced-motion:no-preference){.rail{scroll-behavior:smooth}}
"""
WARN = '<svg viewBox="0 0 24 22" role="img" aria-label="주의"><path d="M12 1.5L23 20.5H1z" fill="#ffc20e" stroke="#1b1b1b" stroke-width="1.6" stroke-linejoin="round"/><path d="M12 8v6" stroke="#1b1b1b" stroke-width="2.4" stroke-linecap="round"/><circle cx="12" cy="17.2" r="1.4" fill="#1b1b1b"/></svg>'
JS = """
const rail=document.getElementById('rail'),cs=[...rail.children],N=cs.length,pv=document.getElementById('pv'),nx=document.getElementById('nx'),no=document.getElementById('no'),now=document.getElementById('now');
const CH=%s,bars=[...document.querySelectorAll('.ch button')];let cur=0;
function step(){return Math.max(1,Math.round((rail.clientWidth-20)/(cs[1].offsetLeft-cs[0].offsetLeft)))}
function off(i){const c=cs[i],s=step();return s>1?c.offsetLeft-cs[0].offsetLeft:c.offsetLeft-(rail.clientWidth-c.offsetWidth)/2}
function go(i,jump){i=Math.max(0,Math.min(N-1,i));rail.scrollTo({left:off(i),behavior:jump?'instant':'auto'})}
function paint(){const s=step(),d=cs[1].offsetLeft-cs[0].offsetLeft;cur=Math.max(0,Math.min(N-1,Math.round((rail.scrollLeft-off(0))/d)));
  const end=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-4,last=end?N-1:Math.min(N-1,cur+s-1);
  no.textContent=(s>1?(end?N-s+1:cur+1)+'~'+(last+1):cur+1)+' / '+N;pv.disabled=rail.scrollLeft<=off(0)+4;nx.disabled=end;
  const ch=+cs[cur].dataset.ch;now.textContent=ch?ch+'장 '+CH[ch]:(cur?'마무리':'사건의 시작');
  bars.forEach(b=>{const a=+b.dataset.a,n=+b.dataset.n;b.querySelector('b').style.width=Math.max(0,Math.min(1,(last-a+1)/n))*100+'%%'});
  try{localStorage.setItem('adm_news',JSON.stringify({i:end?N-1:cur,done:end||(JSON.parse(localStorage.getItem('adm_news')||'{}').done||false)}))}catch(e){}}
pv.onclick=()=>go(cur-step());nx.onclick=()=>go(cur+step());
bars.forEach(b=>b.onclick=()=>go(+b.dataset.a));
let tk=0;rail.addEventListener('scroll',()=>{if(!tk){tk=1;requestAnimationFrame(()=>{tk=0;paint()})}},{passive:true});
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();nx.click()}if(e.key==='ArrowLeft'){e.preventDefault();pv.click()}});
addEventListener('resize',()=>go(cur,true));window.repage=()=>requestAnimationFrame(()=>{go(cur,true);paint()});
let i0=0;const h=location.hash.match(/^#c(\\d+)$/);if(h)i0=+h[1]-1;else try{const s=JSON.parse(localStorage.getItem('adm_news'));if(s&&s.i<N-1)i0=s.i}catch(e){}
go(i0,true);paint();
"""
INTRO = {'file': 'intro-0', 'key': 'adm_news', 'h1': '입문 한눈에 보기', 'lv': '입문', 'pre': 'intro', 'unit': '장', 'start': '사건의 시작', 'color': ('#00803c', '#dfe7e1', '#0d1410'),
    'ch': CH, 'v': V, 'cards': CARDS, 'endh': '사건 하나에 열 단원', 'end': ENDTXT, 'links': [f'intro-{k}' for k in range(1, 11)], 'more': True,
    'desc': '소방 공채 행정법총론 입문을 막힌 비상구 사건 하나로 훑는 그림 카드 {n}장. 법치행정, 행정쟁송, 취소소송, 처분, 무효와 취소, 판결의 효력, 실효성 확보수단, 일반원칙, 행정절차, 국가배상.'}

def build(D, MODE, SEG, SEGCSS, out):
    import json
    CARDS, V, CH = D['cards'], D['v'], D['ch']; K = len(CH) - 1
    F = font(D); n = len(CARDS) + 1
    last = {}
    for i, c in enumerate(CARDS): last[c[0]] = i
    used = [c[2] for c in CARDS]; assert len(set(used)) == len(used) and set(used) == set(V), (D['file'], set(V) ^ set(used))
    h = ''
    for i, (ch, col, v, title, body, warn) in enumerate(CARDS):
        cover = i == 0
        t = ''.join(f'<p>' + re.sub(r'\((\d{2,4}[가-힣]{1,2}\d+)\)', r' <small>\1</small>', b) + '</p>' for b in body)
        if warn: t += f'<p class="w">{WARN}<span>{warn}</span></p>'
        if cover: t += '<ul class="key" aria-label="카드 색의 뜻"><li><i class="cg"></i>안내</li><li><i class="cb"></i>외울 규칙</li><li><i class="cy"></i>주의</li><li><i class="cr"></i>금지·위법</li></ul>'
        elif last[ch] == i and D['links'][ch-1]: t += f'<a class="more" href="{D["links"][ch-1]}.html">{D["lv"]} {ch}단원에서 자세히 보기</a>'
        h += f'<article class="c c{col}{" cover" if cover else ""}" id="c{i+1}" data-ch="{ch}" aria-label="{i+1}번째 카드"><div class="v">{V[v]}</div><div class="t"><h2>{title}</h2>{t}</div></article>\n'
    ends = D.get('endlinks') or [(D['links'][k-1], f'{k}. {CH[k]}', D['end'][k-1]) for k in range(1, K+1)]
    h += f'<article class="c" id="c{n}" data-ch="0" aria-label="마지막 카드"><div class="end{" many" if len(ends) > 7 else ""}"><h2>{D["endh"]}</h2><ol>' + ''.join(f'<li><a href="{f}.html"><b>{a}</b><span>{b}</span></a></li>' for f, a, b in ends) + f'</ol><a class="cta" href="{D["pre"] + ("-11" if D["pre"] == "intro" else "-1")}.html">{"첫걸음부터 공부하기" if D["pre"] == "intro" else D["lv"] + " 1단원 공부하기"}</a></div></article>'
    starts = []
    for k in range(1, K+1):
        idx = [i for i, c in enumerate(CARDS) if c[0] == k]; starts.append((k, idx[0], len(idx)))
    bars = ''.join(f'<button type="button" style="--n:{m}" data-a="{a}" data-n="{m}" aria-label="{k}{D["unit"]} {CH[k]}로 이동"><i><b></b></i></button>' for k, a, m in starts)
    lvc, bg, dk = D['color']
    css = '@font-face{font-family:"BHS";src:url(data:font/woff2;base64,' + F + ') format("woff2");font-display:block}' + CSS + SEGCSS + f':root{{--lv:{lvc};--bg:{bg}}}@media(prefers-color-scheme:dark){{:root{{--bg:{dk}}}}}'
    js = (JS % json.dumps(CH, ensure_ascii=False)).replace('adm_news', D['key']).replace("ch+'장 '", f"ch+'{D['unit']} '").replace('사건의 시작', D['start'])
    (out/(D['file'] + '.html')).write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{D['h1']} · 행정법총론</title>
<meta name="claude:search" content="{D['desc'].format(n=n)}">
<!-- 제목 글꼴: Black Han Sans (SIL Open Font License 1.1), 쓰인 글자만 추려 넣음 -->
<style>{css}</style>
{MODE}</head><body>
<header><div class="tp"><a href="index.html">목차</a><h1>{D['h1']}</h1>{SEG}</div><div class="ch">{bars}</div><div class="now" id="now" aria-live="polite"></div></header>
<main class="rail" id="rail" tabindex="0" aria-label="카드 {n}장">
{h}
</main>
<footer><button type="button" id="pv">이전</button><output id="no"></output><button type="button" id="nx">다음</button></footer>
<script>{js}</script>
</body></html>''')
    return n
