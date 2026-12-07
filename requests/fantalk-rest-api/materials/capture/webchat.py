# 구매자 웹챗 화면 생성 — 실제 팬톡 웹챗(fantalk.im/chat/…) 캡처 w3.png(현행 화면)의 헤더·입력창·하단을 그대로 쓰고,
# 가운데 본문에 본부장 제안안(materials/ai_v1_3.html)의 UI(필수 동의 카드, 상세 보기 팝업, 실행 전 확인 카드)를 넣는다.
# 케이스 A·B는 같은 틀(헤더·대화·입력창)이며 하단 안내 줄만 다르다: A = 현행 안내(w3), B = 고지 문구 수정 제안(w1)
# 실행 위치: requests/fantalk-rest-api  →  materials/capture/f-chat-{a,b}-{otp,popup,confirm}.png + f-chat-rects.json
import base64, io, json, os, subprocess
from PIL import Image

C = 'materials/capture'
cur = Image.open(f'{C}/w3.png').convert('RGB')   # 현행 웹챗
prop = Image.open(f'{C}/w1.png').convert('RGB')  # 하단 고지 수정 제안이 들어간 웹챗
sheet = Image.open(f'{C}/w2.png').convert('RGB') # AI 상담 안내 팝업(바텀시트)
def b64(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

TOP = cur.crop((0, 0, 502, 94))
INP = cur.crop((0, 740, 502, 796))
NOTE = {'a': cur.crop((0, 796, 502, 840)), 'b': prop.crop((0, 796, 502, 840))}
BOT = cur.crop((0, 840, 502, 878))
EDGE = cur.crop((0, 650, 502, 651))
SHEET = sheet.crop((11, 430, 490, 877))   # 팝업 흰 영역(바텀시트)
BODY_H = 640
H = 94 + BODY_H + 56 + 44 + 38
CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#e4ebef;font-family:"Pretendard","Noto Sans CJK KR","Noto Sans KR","Malgun Gothic",sans-serif;color:#1e293b;-webkit-font-smoothing:antialiased}
.w{position:relative;width:502px}
.w img{display:block;width:502px}
.body{position:relative;width:502px;height:%dpx;background:url(%s) repeat-y;padding:20px 27px 0 27px}
.bub{display:inline-block;max-width:340px;padding:14px 16px;border-radius:16px;background:#f1f5f9;font-size:15px;line-height:1.55;color:#1e293b}
.bub b{font-weight:700}
.meta{display:flex;align-items:center;gap:6px;margin:8px 0 0 4px;font-size:12px;color:#64748b}
.meta i{width:20px;height:20px;border-radius:50%%;background:#0372b9;display:inline-block}
.card{margin-top:16px;padding:16px;border:1px solid #e2e8f0;border-radius:16px;background:#f8fafc}
.lbl{font-size:13px;font-weight:700;color:#334155;margin-bottom:6px}
.inp{padding:10px 12px;border:1px solid #e2e8f0;border-radius:10px;background:#fff;font-size:14px;color:#64748b}
.consent{margin-top:14px;padding:12px;border:1px solid #bcd9ec;border-radius:10px;background:#eef6fb;display:flex;gap:10px;align-items:flex-start;font-size:13px;line-height:1.55;color:#1e293b}
.cb{flex:none;width:18px;height:18px;margin-top:2px;border:1.5px solid #94a3b8;border-radius:4px;background:#fff}
.req{color:#0372b9;font-weight:700}
.more{color:#0372b9;font-weight:700;text-decoration:underline;margin-left:4px;white-space:nowrap}
.btn{margin-top:14px;padding:12px;border-radius:12px;background:#80b7db;color:#fff;text-align:center;font-size:14px;font-weight:700}
.me{display:flex;justify-content:flex-end;margin-bottom:6px}
.me span{padding:9px 16px;border:1px solid #0372b9;border-radius:20px;font-size:15px;color:#0372b9;background:#fff}
.ts{text-align:right;font-size:12px;color:#94a3b8;margin-bottom:18px}
.conf{margin-top:12px;padding:14px;border:1px solid #e2e8f0;border-radius:16px;background:#f8fafc}
.conf h4{font-size:14px;font-weight:700;margin-bottom:10px;color:#0f172a}
.conf .row{padding:10px 12px;border:1px solid #e2e8f0;border-radius:10px;background:#fff;font-size:13px;line-height:1.7;color:#334155}
.conf .row b{font-weight:700;color:#0f172a}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
.btns div{padding:10px;border-radius:10px;text-align:center;font-size:14px;font-weight:700}
.btns .no{border:1px solid #cbd5e1;background:#fff;color:#334155}
.btns .go{background:#0372b9;color:#fff}
.dim{position:absolute;inset:0;background:rgba(15,23,42,.45)}
.pop{position:absolute;left:31px;right:31px;top:110px;border-radius:16px;background:#fff;overflow:hidden;box-shadow:0 10px 30px rgba(15,23,42,.25)}
.pop .hd{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;background:#0372b9;color:#fff;font-size:14px;font-weight:700}
.pop .hd s{text-decoration:none;font-size:20px;line-height:1}
.pop .bd{padding:18px;font-size:12.5px;line-height:1.75;color:#334155}
.pop .sec{padding:8px 10px;margin:0 -10px}
.pop .sec+.sec{margin-top:6px}
.pop .sec strong{display:block;margin-bottom:2px;font-size:13px;color:#0f172a}
.pop .ft{display:flex;justify-content:flex-end;gap:8px;padding:12px 18px;background:#f8fafc;border-top:1px solid #e2e8f0}
.pop .ft div{padding:9px 16px;border-radius:10px;font-size:13px;font-weight:700}
.pop .ft .a{background:#0372b9;color:#fff}.pop .ft .b{background:#fff;border:1px solid #cbd5e1;color:#334155}
.ref{color:#d11a2a;font-weight:700}
''' % (BODY_H, b64(EDGE))
CSS += '''
.hd-name{position:absolute;left:66px;top:28px;width:140px;height:28px;background:#0372b9;color:#fff;font-size:16px;font-weight:700;line-height:28px}
.hd-logo{position:absolute;left:27px;top:26px;width:31px;height:31px;border-radius:50%;background:#fff;color:#0372b9;font-size:12px;font-weight:700;line-height:31px;text-align:center}
.chip{width:56px;margin:0 auto 24px;padding:4px 0;border-radius:12px;background:#eef2f6;text-align:center;font-size:12px;color:#475569}
.me span{max-width:330px;display:inline-block;text-align:left}
'''
HD = '<div class="hd-logo">OO</div><div class="hd-name">OO상점</div>'
BOT_ROW = '<div class="meta"><i></i><span>OO상점 · 12. 7. 오후 2:45</span></div>'
CHIP = '<div class="chip">오늘</div>'
GREET = '<div class="bub">안녕하세요. OO상점 이용과 관련해 무엇을 도와드릴까요?</div>' + BOT_ROW
ASK = '<div class="me" style="margin-top:20px"><span>배송지를 변경하고 싶어요</span></div><div class="ts">12. 7. 오후 2:45</div>'
OTP_A = CHIP + GREET + ASK + '''<div class="bub" id="g">주문을 확인하려면 <b>주문자 휴대폰 문자 인증(24시간 유효)</b>과 <b>필수 동의</b>가 필요해요.</div>''' + BOT_ROW + '''
<div class="card"><div class="lbl">주문자 휴대폰 번호</div><div class="inp">010-0000-0000</div>
<div class="consent" id="c"><span class="cb"></span><span><span class="req">[필수]</span> AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. <span class="more" id="m">[상세 보기]</span></span></div>
<div class="btn">필수 동의 후 인증번호 받기</div></div>'''
OTP_B = CHIP + GREET + ASK + '''<div class="bub" id="g">주문을 확인하려면 <b>주문자 휴대폰 문자 인증(24시간 유효)</b>이 필요해요.</div>''' + BOT_ROW + '''
<div class="card"><div class="lbl">주문자 휴대폰 번호</div><div class="inp">010-0000-0000</div>
<div class="btn" style="background:#0372b9">인증번호 받기</div></div>'''
CONF = '''<div class="bub">인증이 완료됐어요. 변경할 배송지를 알려 주세요.</div>''' + BOT_ROW + '''
<div class="me" style="margin-top:20px"><span>서울시 구로구 디지털로 OO길 101호로 바꿔 주세요</span></div><div class="ts">12. 7. 오후 2:46</div>
<div class="bub">요청하신 내용이 맞는지 확인해 주세요. 확인하시면 바로 처리해 드려요.</div>''' + BOT_ROW.replace('2:45','2:46') + '''
<div class="conf" id="k"><h4>이렇게 처리해 드릴까요?</h4><div class="row"><b>요청:</b> 배송지 변경 (주문 #20261204-001)<br><b>변경 후:</b> 서울시 구로구 디지털로 OO길 101호</div>
<div class="btns"><div class="no">취소</div><div class="go">확인 후 실행</div></div></div>'''
POP = '''<div class="dim"></div><div class="pop"><div class="hd"><span>개인정보 수집·이용 및 국외 이전 상세 고지</span><s>×</s></div>
<div class="bd"><div class="sec" id="s1"><strong>1. 개인정보 수집·이용 (필수)</strong>
• 처리자: [상점명] (수탁자: ㈜유디아이디(블로그페이·팬톡))<br>• 목적: 본인 확인, 문의 응대, 주문 관련 요청 접수·처리<br>• 항목: 인증용 휴대폰 번호, 상담 내용, 주문 정보(주문번호·상품·결제·배송·취소 상태 등), 요청 처리에 필요한 입력 정보(변경 배송지, 환불 계좌 등)<br>• 보유기간: 상담 기록은 <span class="ref">[OO]</span>까지, 상점의 AI 상담 연동 해제 후 <span class="ref">[30일]</span> 이내 파기. 분쟁·거래 기록은 관계 법령에서 정한 기간<br>• 동의 거부 시: AI 상담의 주문 조회·처리를 이용할 수 없음</div>
<div class="sec" id="s2"><strong>2. 개인정보 국외 이전 (필수)</strong>
• 이전받는 자: Google, OpenAI, Cohere, OpenRouter, Anthropic (연락처 <span class="ref">[OO]</span>)<br>• 이전 국가: <span class="ref">[OO]</span><br>• 이전 항목: 상담 내용, 답변 생성에 필요한 주문·상품·결제·배송 정보(이름·주소·연락처 제외)<br>• 이전 목적·시기·방법: AI 답변 생성 요청 시 네트워크를 통해 전송<br>• 이용 제한·보유기간: 답변 생성 목적 범위 내에서만 이용, AI 학습에 이용하지 않음 / 보유기간 <span class="ref">[OO]</span><br>• 거부 방법 및 영향: 동의하지 않으면 AI 상담을 이용할 수 없으며, 상담원 연결 또는 1:1 문의를 이용할 수 있음</div></div>
<div class="ft" id="ft"><div class="a">동의하고 닫기</div><div class="b">닫기</div></div></div>'''


SHEET_TOP = H - 447
def page(inner, case, overlay=''):
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="w" id="w">
<div style="position:relative"><img src="{b64(TOP)}">{HD}</div><div class="body">{inner}</div><img src="{b64(INP)}"><img src="{b64(NOTE[case])}"><img src="{b64(BOT)}">{overlay}</div>
<script>
var R=function(id){{var e=document.getElementById(id);if(!e)return null;var r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}};
document.title=JSON.stringify({{g:R('g'),c:R('c'),m:R('m'),k:R('k'),s1:R('s1'),s2:R('s2'),f:R('ft'),h:document.getElementById('w').getBoundingClientRect().height}});
</script>'''

SHEET_OVL = '<div style="position:absolute;inset:0;background:rgba(15,23,42,.45)"></div><img src="%s" style="position:absolute;left:11px;top:%dpx;width:479px;height:447px">' % (b64(SHEET), SHEET_TOP)
os.makedirs('/tmp/wc', exist_ok=True)
jobs = {'a-otp': page(OTP_A, 'a'), 'a-popup': page(OTP_A, 'a', POP), 'a-confirm': page(CONF, 'a'),
        'b-otp': page(OTP_B, 'b'), 'b-popup': page(OTP_B, 'b', SHEET_OVL), 'b-confirm': page(CONF, 'b')}
out = {}
for name, html in jobs.items():
    f = f'/tmp/wc/{name}.html'; open(f, 'w', encoding='utf8').write(html)
    png = f'{C}/f-chat-{name}.png'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', f'--window-size=502,{H}', '--virtual-time-budget=2000', f'--screenshot={png}', 'file://' + f], check=True, capture_output=True)
    dom = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', f'--window-size=502,{H}', '--virtual-time-budget=2000', '--dump-dom', 'file://' + f], capture_output=True, text=True).stdout
    t = dom.split('<title>')[1].split('</title>')[0].replace('&quot;', '"') if '<title>' in dom else '{}'
    out[name] = json.loads(t)
# 케이스 B 하단 고지(w1 캡처 좌표 → 이 틀의 좌표) / AI 상담 안내 팝업 항목(w2 캡처 좌표 → 바텀시트 위치)
dy = 94 + BODY_H + 56 - 796
out['b-otp']['n1'] = [20.8, 798.9 + dy, 478.8, 829.9 + dy]
out['b-otp']['n2'] = [235.8, 814.9 + dy, 288.8, 827.9 + dy]
ox, oy = 580 / (1568 / 1920), 14 / (1568 / 1920)
NR = {1: (739, 498, 1181, 536), 2: (739, 544, 1181, 602), 3: (739, 610, 1181, 706), 4: (739, 714, 1181, 772), 5: (739, 780, 1181, 818), 6: (739, 826, 1181, 865)}
out['b-popup']['items'] = {n: [r[0] - ox, r[1] - oy - 430 + SHEET_TOP, r[2] - ox, r[3] - oy - 430 + SHEET_TOP] for n, r in NR.items()}
for k, v in out.items(): print(k, Image.open(f'{C}/f-chat-{k}.png').size)
json.dump(out, open(f'{C}/f-chat-rects.json', 'w'), indent=1)
