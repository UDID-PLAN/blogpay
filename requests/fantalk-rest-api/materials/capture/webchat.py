# 구매자 웹챗 제안 화면 생성 — 팬톡 화면정의서 SCR-008 현행 캡처(scr008.png, 390px)를 그대로 쓰고,
# 바뀌는 부분만 HTML로 그려 끼워 넣는다(본인 확인 카드에 필수 동의 추가 / 하단 고지 문구 변경 / 상세 고지·AI 상담 안내 팝업 / 실행 전 확인 카드).
# 본부장 제안안(materials/ai_v1_3.html)의 문구를 그대로 쓴다. 실행 위치: requests/fantalk-rest-api
import base64, io, json, subprocess
from PIL import Image

C = 'materials/capture'
P = Image.open(f'{C}/scr008.png').convert('RGB')   # 390 x 844
W = 390
def b64(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
def part(y0, y1): return f'<img src="{b64(P.crop((0, y0, W, y1)))}">'

CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff;font-family:"Pretendard","Noto Sans CJK KR","Noto Sans KR","Malgun Gothic",sans-serif;color:#1e293b;-webkit-font-smoothing:antialiased}
.w{position:relative;width:390px}
.w>img,.w .st>img{display:block;width:390px}
.strip{padding:2px 113px 6px 33px;background-repeat:repeat-y;background-size:390px 1px}
.cons{display:flex;gap:8px;align-items:flex-start;font-size:12px;line-height:1.55;color:#334155}
.cb{flex:none;width:16px;height:16px;margin-top:2px;border:1.5px solid #94a3b8;border-radius:4px;background:#fff}
.req{color:#4f46e5;font-weight:700}
.more{color:#4f46e5;font-weight:700;text-decoration:underline;white-space:nowrap}
.foot{padding:4px 10px 6px;background:#fff;font-size:11px;line-height:16px;color:#64748b}
.foot u{color:#3b4a7a}
.body{height:630px;padding:14px 16px 0;background:#fff;position:relative}
.chip{width:fit-content;margin:0 auto 14px;padding:2px 10px;border-radius:12px;background:#f1f5f9;font-size:12px;color:#64748b}
.me{display:flex;justify-content:flex-end}
.me span{padding:10px 14px;border-radius:18px 18px 4px 18px;background:#4f46e5;color:#fff;font-size:15px}
.ts{text-align:right;font-size:11px;color:#94a3b8;margin:4px 0 16px}
.bub{display:inline-block;max-width:300px;padding:12px 16px;border-radius:16px 16px 16px 4px;background:#f1f5f9;font-size:15px;line-height:1.5}
.meta{margin:6px 0 0 4px}
.conf{margin-top:14px;width:278px;padding:16px;border:1px solid #e2e8f0;border-radius:16px;background:#fff;box-shadow:0 1px 4px rgba(15,23,42,.08)}
.conf h4{font-size:14px;font-weight:700;margin-bottom:8px;color:#0f172a}
.conf .row{padding:10px 12px;border:1px solid #e2e8f0;border-radius:10px;background:#fff;font-size:13px;line-height:1.7;color:#334155}
.conf .row b{font-weight:700;color:#0f172a}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
.btns div{padding:10px;border-radius:10px;text-align:center;font-size:14px;font-weight:700}
.btns .no{border:1px solid #cbd5e1;background:#fff;color:#334155}
.btns .go{background:#4f46e5;color:#fff}
.dim{position:absolute;inset:0;background:rgba(15,23,42,.45)}
.pop{position:absolute;left:16px;right:16px;top:100px;border-radius:16px;background:#fff;overflow:hidden;box-shadow:0 10px 30px rgba(15,23,42,.25)}
.pop .hd{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;background:#4f46e5;color:#fff;font-size:14px;font-weight:700}
.pop .hd s{text-decoration:none;font-size:20px;line-height:1}
.pop .bd{padding:16px;font-size:12px;line-height:1.7;color:#334155}
.pop .sec{padding:8px 10px;margin:0 -10px}
.pop .sec+.sec{margin-top:6px}
.pop .sec strong{display:block;margin-bottom:2px;font-size:13px;color:#0f172a}
.pop .ft{display:flex;justify-content:flex-end;gap:8px;padding:12px 16px;background:#f8fafc;border-top:1px solid #e2e8f0}
.pop .ft div{padding:9px 14px;border-radius:10px;font-size:13px;font-weight:700}
.pop .ft .a{background:#4f46e5;color:#fff}.pop .ft .b{background:#fff;border:1px solid #cbd5e1;color:#334155}
.ref{color:#d11a2a;font-weight:700}
.sheet{position:absolute;left:0;right:0;bottom:0;border-radius:24px 24px 0 0;background:#fff;padding:20px 20px 24px;font-size:12px;line-height:1.65;color:#334155}
.sheet .tt{display:flex;justify-content:space-between;font-size:15px;font-weight:700;color:#0f172a;margin-bottom:10px}
.sheet .s{padding:5px 0}
.sheet .s strong{display:block;font-size:13px;color:#0f172a;margin-bottom:1px}
.sheet table{width:100%;border-collapse:collapse;margin:4px 0;font-size:11px}
.sheet th,.sheet td{border:1px solid #e2e8f0;padding:5px 6px;text-align:center}
.sheet th{background:#f8fafc;color:#0f172a;white-space:nowrap}
'''

META = f'<img class="meta" src="{b64(P.crop((16, 247, 170, 265)))}" style="width:154px">'
ROW404 = b64(P.crop((0, 404, W, 405)))

CONS = ('<div class="strip" style="background-image:url(%s)"><div class="cons" id="c"><span class="cb"></span><span>'
        '<span class="req">[필수]</span> AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. '
        '<span class="more" id="m">[상세 보기]</span></span></div></div>') % ROW404
OTP = part(0, 404) + CONS + part(404, 844)

POP = ('<div class="dim"></div><div class="pop"><div class="hd"><span>개인정보 수집·연계 및 국외 이전 상세 고지</span><s>×</s></div>'
 '<div class="bd"><div class="sec" id="s1"><strong>1. 개인정보 수집·이용 및 주문 연계 (필수)</strong>'
 '• 처리 주체: 주식회사 유디아이디 (블로그페이·팬톡)<br>• 목적: 주문자 본인 확인(SMS OTP), 상점 구매자 AI 주문·배송·결제 문의 응대 및 요청 주문 처리(접수·직접 처리)<br>'
 '• 항목: 인증용 휴대폰 번호, 상담 대화, (3차 요청 시) 변경 수령인·주소·연락처 및 주문 연계 정보<br>'
 '• 보유: 계약 종료 후 30일(백업 37일), 계약 중 <span class="ref">[팬톡 확정 보관 기간]</span>, 분쟁 기록 3년·거래 기록 5년<br>• 거부권: 동의 거부 시 AI 웹챗 주문 조회·처리 불가</div>'
 '<div class="sec" id="s2"><strong>2. 개인정보 국외 이전 — 해외 AI 모델 처리위탁 (필수)</strong>'
 '• 항목: 허용 범위 주문 정보 및 상담 내용<br>• 업체·국가: <span class="ref">[Google, OpenAI, Cohere, OpenRouter, Anthropic 중 실제 호출 업체·국가·연락처]</span><br>'
 '• 방법·목적: 상담 요청 시 암호화 실시간 API 전송 / AI 답변 생성(학습 미사용 보장)<br>• 거부 방법: 동의 거부 또는 웹챗 미이용</div></div>'
 '<div class="ft"><div class="a">동의하고 닫기</div><div class="b">닫기</div></div></div>')

CONF = (part(0, 85) + '<div class="body"><div class="chip">오늘</div><div class="me"><span>배송지를 변경하고 싶어요</span></div><div class="ts">12. 3. 오전 9:31</div>'
 '<div class="bub">아래 내용으로 처리할까요? 확인하시면 바로 처리됩니다.</div>' + META +
 '<div class="conf" id="k"><h4>실행 전 확인</h4><div class="row"><b>요청:</b> 배송지 변경 (주문 #20261204-001)<br><b>변경 후:</b> 서울시 구로구 디지털로 OO길 101호</div>'
 '<div class="btns"><div class="no">취소</div><div class="go">확인 후 실행</div></div></div></div>' + part(715, 844))

FOOT = ('<div class="foot" id="f">이 상담은 [상점명]이 ㈜유디아이디(팬톡)에 맡겨 AI가 답변하며, 답변을 만들기 위해 일부 주문 정보가 국외 AI 업체에 전달됩니다. '
        '<u>이용약관</u> · <u>개인정보처리방침</u> · <u id="l">AI 상담 안내</u></div>')
FOOTER_PAGE = part(0, 774) + FOOT + part(816, 844)

NOTICE = ('<div class="dim"></div><div class="sheet"><div class="tt"><span>AI 상담 개인정보 처리 안내</span><span>×</span></div>'
 '<div class="s" id="s1"><strong>처리하는 자</strong>개인정보처리자 : [상점명] · 수탁자 : ㈜유디아이디(팬톡)</div>'
 '<div class="s" id="s2"><strong>처리 목적·항목</strong>문의 답변, 주문자 본인 확인, 요청하신 주문 처리 / 인증한 휴대폰 번호, 상담 내용, 주문 정보(주문번호·상태·상품·금액·배송 정보)</div>'
 '<div class="s" id="s3"><strong>국외 이전</strong><table><tr><th>이전받는 자</th><th>국가</th><th>시기·방법</th><th>보유기간</th></tr>'
 '<tr><td>Google LLC 등 5개사 <span class="ref">[연락처]</span></td><td><span class="ref">[ ]</span></td><td>답변 생성 시 네트워크 전송</td><td><span class="ref">[ ]</span></td></tr></table>이전 항목 : 상담 내용, 주문 정보(이름·주소·연락처 제외)</div>'
 '<div class="s" id="s4"><strong>국외 이전을 원하지 않으면</strong>AI 상담 대신 [상담원 연결] 또는 상점 1:1 문의를 이용해 주세요. 이 경우 AI 답변은 제공되지 않아요.</div>'
 '<div class="s" id="s5"><strong>AI 학습·보관</strong>상담 내용은 AI 모델 학습에 쓰이지 않으며, <span class="ref">[ ]</span>일 보관 후 파기해요.</div>'
 '<div class="s" id="s6"><strong>AI 답변 오류 신고</strong>답변 아래 [👎] 또는 [상담원 연결]로 알려 주세요.</div></div>')

def page(inner, overlay=''):
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="w" id="w">{inner}{overlay}</div>
<script>
var R=function(id){{var e=document.getElementById(id);if(!e)return null;var r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}};
document.title=JSON.stringify({{c:R('c'),m:R('m'),k:R('k'),f:R('f'),l:R('l'),s1:R('s1'),s2:R('s2'),s3:R('s3'),s4:R('s4'),s5:R('s5'),s6:R('s6'),h:document.getElementById('w').getBoundingClientRect().height}});
</script>'''

import os
os.makedirs('/tmp/wc', exist_ok=True)
out = {}
for name, html in {'otp': page(OTP), 'popup': page(OTP, POP), 'confirm': page(CONF), 'foot': page(FOOTER_PAGE), 'notice': page(FOOTER_PAGE, NOTICE)}.items():
    f = f'/tmp/wc/{name}.html'; open(f, 'w', encoding='utf8').write(html)
    dom = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', f'--window-size={W},1400', '--virtual-time-budget=2000', '--dump-dom', 'file://' + f], capture_output=True, text=True).stdout
    t = dom.split('<title>')[1].split('</title>')[0].replace('&quot;', '"')
    d = json.loads(t); h = int(round(d['h']))
    png = f'{C}/f-chat-{name}.png'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', f'--window-size={W},1400', '--virtual-time-budget=2000', f'--screenshot=/tmp/wc/{name}_full.png', 'file://' + f], check=True, capture_output=True)
    Image.open(f'/tmp/wc/{name}_full.png').convert('RGB').crop((0, 0, W, h)).save(png)
    out[name] = d; print(name, W, h)
json.dump(out, open(f'{C}/f-chat-rects.json', 'w'), indent=1)
