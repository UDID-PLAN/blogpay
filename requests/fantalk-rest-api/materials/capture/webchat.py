# 구매자 웹챗 화면 3종 생성 — 실제 웹챗 캡처(w1.png)의 헤더·입력창·하단을 그대로 쓰고,
# 가운데 본문에 본부장 제안안(materials/ai_v1_3.html)의 UI(본인 확인 카드의 필수 동의, 상세 보기 팝업, 실행 전 확인 카드)를 넣는다.
# 실행 위치: requests/fantalk-rest-api  →  materials/capture/f-chat-{otp,popup,confirm}.png + f-chat-marks.json
import base64, io, json, os, subprocess
from PIL import Image

C = 'materials/capture'
src = Image.open(f'{C}/w1.png').convert('RGB')
def b64(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

TOP = src.crop((0, 0, 502, 94))          # 헤더(파란 영역)
INP = src.crop((0, 740, 502, 796))       # 입력창
BOT = src.crop((0, 840, 502, 877))       # Powered by FanTalk
EDGE = src.crop((0, 650, 502, 651))      # 본문 좌우 가장자리(그림자·테두리) 1px 행
BODY_H = 600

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
.pop{position:absolute;left:31px;right:31px;top:96px;border-radius:16px;background:#fff;overflow:hidden;box-shadow:0 10px 30px rgba(15,23,42,.25)}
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

BOT_ROW = '<div class="meta"><i></i><span>UDID 기업부설연구소 · 오전 11:25</span></div>'
OTP = '''<div class="bub" id="g">안녕하세요! 주문 조회나 취소·배송지 변경을 도와드리려면 <b>주문자 휴대폰 문자 인증(24시간 유효)</b>과 <b>필수 동의</b>가 필요합니다.</div>''' + BOT_ROW + '''
<div class="card"><div class="lbl">주문자 휴대폰 번호</div><div class="inp">010-0000-0000</div>
<div class="consent" id="c"><span class="cb"></span><span><span class="req">[필수]</span> AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. <span class="more" id="m">[상세 보기]</span></span></div>
<div class="btn">필수 동의 후 인증번호 받기</div></div>'''
CONF = '''<div class="me"><span>배송지를 변경하고 싶어요</span></div><div class="ts">오전 11:31</div>
<div class="bub">아래 내용으로 처리할까요? 확인하시면 바로 처리됩니다.</div>''' + BOT_ROW + '''
<div class="conf" id="k"><h4>실행 전 확인</h4><div class="row"><b>요청:</b> 배송지 변경 (주문 #20261204-001)<br><b>변경 후:</b> 서울시 구로구 디지털로 OO길 101호</div>
<div class="btns"><div class="no">취소</div><div class="go">확인 후 실행</div></div></div>'''
POP = '''<div class="dim"></div><div class="pop"><div class="hd"><span>개인정보 수집·연계 및 국외 이전 상세 고지</span><s>×</s></div>
<div class="bd"><div class="sec" id="s1"><strong>1. 개인정보 수집·이용 및 주문 연계 (필수)</strong>
• 처리 주체: 주식회사 유디아이디 (블로그페이·팬톡)<br>• 목적: 주문자 본인 확인(SMS OTP), 상점 구매자 AI 주문·배송·결제 문의 응대 및 요청 주문 처리(접수·직접 처리)<br>• 항목: 인증용 휴대폰 번호, 상담 대화, (3차 요청 시) 변경 수령인·주소·연락처 및 주문 연계 정보<br>• 보유: 계약 종료 후 30일(백업 37일), 계약 중 <span class="ref">[팬톡 확정 보관 기간]</span>, 분쟁 기록 3년·거래 기록 5년<br>• 거부권: 동의 거부 시 AI 웹챗 주문 조회·처리 불가</div>
<div class="sec" id="s2"><strong>2. 개인정보 국외 이전 — 해외 AI 모델 처리위탁 (필수)</strong>
• 항목: 허용 범위 주문 정보 및 상담 내용<br>• 업체·국가: <span class="ref">[Google, OpenAI, Cohere, OpenRouter, Anthropic 중 실제 호출 업체·국가·연락처]</span><br>• 방법·목적: 상담 요청 시 암호화 실시간 API 전송 / AI 답변 생성(학습 미사용 보장)<br>• 거부 방법: 동의 거부 또는 웹챗 미이용</div></div>
<div class="ft"><div class="a">동의하고 닫기</div><div class="b">닫기</div></div></div>'''

def page(inner, overlay='', body_h=BODY_H):
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="w" id="w">
<img src="{b64(TOP)}"><div class="body">{inner}</div><img src="{b64(INP)}"><img src="{b64(BOT)}">{overlay}</div>
<script>
var R=function(id){{var e=document.getElementById(id);if(!e)return null;var r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}};
document.title=JSON.stringify({{g:R('g'),c:R('c'),m:R('m'),k:R('k'),s1:R('s1'),s2:R('s2'),h:document.getElementById('w').getBoundingClientRect().height}});
</script>'''

H = 94 + BODY_H + 56 + 37
os.makedirs('/tmp/wc', exist_ok=True)
out = {}
for name, html in {'otp': page(OTP), 'confirm': page(CONF), 'popup': page(OTP, POP)}.items():
    f = f'/tmp/wc/{name}.html'; open(f, 'w', encoding='utf8').write(html)
    png = f'{C}/f-chat-{name}.png'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', f'--window-size=502,{H}', '--virtual-time-budget=2000', f'--screenshot={png}', 'file://' + f], check=True, capture_output=True)
    dom = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', f'--window-size=502,{H}', '--virtual-time-budget=2000', '--dump-dom', 'file://' + f], capture_output=True, text=True).stdout
    t = dom.split('<title>')[1].split('</title>')[0].replace('&quot;', '"') if '<title>' in dom else '{}'
    out[name] = json.loads(t)
    print(name, Image.open(png).size, out[name])
json.dump(out, open(f'{C}/f-chat-rects.json', 'w'), indent=1)
