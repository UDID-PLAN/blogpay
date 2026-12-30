#!/usr/bin/env python3
"""v1.9 : 블로그페이 계정 인증 화면(신규 단독 페이지) 목업. 출력: real/bp-auth*.html (shot.mjs / measure.mjs, CAP_W=1440)"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent / 'real'
CSS = """*{box-sizing:border-box;margin:0;padding:0}body{background:#f1f4f8;font-family:Pretendard,'Noto Sans KR','Noto Sans CJK KR',sans-serif;color:#1e293b;letter-spacing:-.2px}
.top{height:60px;background:#1f2937;color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:700}
.card{width:640px;margin:48px auto;background:#fff;border:1px solid #dbe2ea;border-radius:10px;padding:40px 44px}
h1{font-size:26px;line-height:34px}.sub{font-size:16px;color:#64748b;margin-top:8px;line-height:24px}
.box{margin-top:26px;background:#f8fafc;border:1px solid #dbe2ea;border-radius:8px;padding:18px 20px}.box b{font-size:16px}.box ul{margin:8px 0 0 18px;font-size:15px;line-height:25px;color:#475569}
.ck{margin-top:16px;display:flex;align-items:center;gap:10px;font-size:16px}.ck i{width:20px;height:20px;border-radius:4px;background:#3b82f6;color:#fff;font-style:normal;font-size:13px;display:flex;align-items:center;justify-content:center}.ck em{font-style:normal;color:#2563eb;font-weight:700}
label{display:block;font-size:15px;font-weight:700;margin:24px 0 8px}.f+label{margin-top:18px}input{width:100%;height:48px;border:1px solid #cbd5e1;border-radius:6px;padding:0 14px;font:16px Pretendard,'Noto Sans CJK KR',sans-serif;color:#1e293b;background:#fff}
input.ro{background:#eef2f6;color:#64748b}input.er{border-color:#dc2626}.err{color:#dc2626;font-size:14px;margin-top:8px}.nt{color:#64748b;font-size:14px;margin-top:8px}
.bs{display:flex;gap:10px;margin-top:28px}.b{height:50px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:16px;font-weight:700;flex:1;background:#3b82f6;color:#fff}.b.s{flex:.42;background:#fff;color:#334155;border:1px solid #cbd5e1}
.ok{width:72px;height:72px;border-radius:50%;background:#dcfce7;color:#16a34a;font-size:34px;font-weight:700;display:flex;align-items:center;justify-content:center;margin:12px auto 24px}.c{text-align:center}"""
page = lambda body: f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>블로그페이 계정 인증</title><style>{CSS}</style></head><body><div class="top">BlogPay</div><div class="card">{body}</div></body></html>'
def form(login=True, err=False):
    idf = '<input id="inId" class="ro" value="sample_admin" readonly>' if login else '<input id="inId" value="" placeholder="블로그페이 아이디를 입력하세요">'
    pw = '' if not login else 'password12'
    return ('<div id="hd"><h1>블로그페이 계정 인증</h1><p class="sub">팬톡 AI 연동을 위해 블로그페이 계정을 확인합니다.</p></div>'
      '<div class="box" id="api"><b>OpenAPI 사용 권한 안내</b><ul><li>팬톡이 OpenAPI로 쇼핑몰의 상품 · 주문 정보를 조회하고 변경할 수 있습니다.</li><li>이 권한은 팬톡 AI 연동을 해제할 때까지 유지됩니다.</li></ul></div>'
      '<div class="ck" id="ck"><i>✓</i><span><em>[필수]</em> OpenAPI 사용 권한 부여에 동의합니다.</span></div>'
      f'<label>아이디</label><div class="f">{idf}</div><label>비밀번호</label><div class="f"><input id="inPw" type="password" class="{"er" if err else ""}" value="{pw}" placeholder="비밀번호를 입력하세요">'
      + ('<p class="err" id="err">비밀번호가 맞지 않습니다. 다시 입력해 주세요.</p>' if err else '') +
      '<p class="nt" id="pwNote">비밀번호는 블로그페이에서만 확인하며 팬톡에 전달하지 않습니다.</p></div>'
      '<div class="bs"><span class="b s" id="btnCancel">취소</span><span class="b" id="btnOk">동의하고 인증하기</span></div>')
DONE = ('<div class="c"><div class="ok">✓</div><div id="hd"><h1>계정이 확인되었습니다</h1><p class="sub">팬톡으로 이동해 약관 동의와 AI 설정을 이어서 진행합니다.</p></div>'
        '<div id="mv" style="margin-top:40px"><p class="nt">자동으로 이동하지 않으면 아래 버튼을 눌러 주세요.</p><span class="b" id="btnGo" style="width:220px;margin:14px auto 8px">팬톡으로 이동</span></div></div>')
for n, b in {'bp-auth': form(), 'bp-auth-login': form(login=False), 'bp-auth-err': form(err=True), 'bp-auth-done': DONE}.items():
    (OUT / f'{n}.html').write_text(page(b), encoding='utf-8'); print(n)
