#!/usr/bin/env python3
"""v1.9 : 블로그페이 계정 인증 화면(신규 단독 페이지) 목업.
블로그페이 판매점 로그인(/controller/login)의 마크업(section.loginRenewal)과 실제 관리자 CSS(meta-product-sync/materials/admin/files)를 그대로 사용한다.
출력: real/bp-auth*.html (shot.mjs / measure.mjs, CAP_W=1100)"""
import pathlib
B = pathlib.Path(__file__).resolve().parent; OUT = B / 'real'
F = '../../../../meta-product-sync/materials/admin/files/'
LOGO = (B / 'blogpay-logo.svg').read_text(encoding='utf-8')
LINKS = ''.join(f'<link rel="stylesheet" href="{F}{c}">' for c in ('pretendard.css', 'common.css', 'bsblogpay.css', 'adm_modern.css'))
# 로그인 화면에 없는 요소(권한 안내 · 동의 · 오류)만 추가. 색상은 로그인 화면 값 사용
CSS = """body{background:#f8fafc!important;padding:0!important;min-width:0!important}
section.loginRenewal .loginBox p.txt span{margin-bottom:24px}
.api{background:#f8fafc;border:2px solid #e2e8f0;border-radius:10px;padding:14px 16px;font-size:13px;line-height:1.6;color:#64748b}.api b{display:block;color:#1e293b;font-size:14px;font-weight:600;margin-bottom:6px}.api div{padding-left:10px;text-indent:-10px}
.agr{display:flex;align-items:center;gap:8px;margin:14px 0 18px;font-size:14px;color:#1e293b}.agr i{width:18px;height:18px;border-radius:4px;background:#3b82f6;display:flex;align-items:center;justify-content:center;flex:none}.agr i::after{content:'';width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg);margin-top:-2px}.agr em{font-style:normal;font-weight:600;color:#3b82f6}
section.loginRenewal .loginBox input{padding:0 12px!important;display:block;box-sizing:border-box}section.loginRenewal .loginBox #inPw{margin-bottom:8px!important}section.loginRenewal .loginBox input.er{border-color:#ef4444!important}
.er-t{color:#ef4444;font-size:13px;line-height:1.6;margin:0 0 2px}.nt{color:#64748b;font-size:13px;line-height:1.6;margin:0 0 8px}
section.loginRenewal .loginBox p.btn-box{margin:14px 0 0;padding:0;background:none;border:0;line-height:1.6}"""
page = lambda b: f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>블로그페이 계정 인증</title>{LINKS}<style>{CSS}</style></head><body><section class="loginRenewal"><h1>{LOGO}</h1><div class="loginBox">{b}</div></section></body></html>'
def form(login=True, err=False):
    idf = '<input id="inId" type="text" value="sample_admin" disabled>' if login else '<input id="inId" type="text" placeholder="아이디">'
    return ('<p class="txt" id="hd">블로그페이 계정 인증<span id="sub">팬톡 AI 연동을 위해 블로그페이 계정을 확인합니다.</span></p>'
      '<div class="api" id="api"><b>OpenAPI 사용 권한 안내</b><div>- 팬톡이 OpenAPI로 쇼핑몰의 상품 · 주문 정보를 조회하고 변경할 수 있습니다.</div><div>- 이 권한은 팬톡 AI 연동을 해제할 때까지 유지됩니다.</div></div>'
      '<div class="agr" id="ck"><i></i><span><em>[필수]</em> OpenAPI 사용 권한 부여에 동의합니다.</span></div>'
      f'{idf}<input id="inPw" type="password" class="{"er" if err else ""}" value="{"password1" if login else ""}" placeholder="비밀번호">'
      + ('<p class="er-t" id="err">비밀번호가 맞지 않습니다. 다시 입력해 주세요.</p>' if err else '') +
      '<p class="nt" id="pwNote">비밀번호는 블로그페이에서만 확인하며 팬톡에 전달하지 않습니다.</p>'
      '<button type="button" id="btnOk">동의하고 인증하기</button><p class="btn-box"><a id="btnCancel">취소</a></p>')
DONE = ('<p class="txt" id="hd">계정이 확인되었습니다<span id="sub">팬톡으로 이동해 약관 동의와 AI 설정을 이어서 진행합니다.</span></p>'
        '<p class="nt" id="mv" style="text-align:center">자동으로 이동하지 않으면 아래 버튼을 눌러 주세요.</p><button type="button" id="btnGo">팬톡으로 이동</button>')
for n, b in {'bp-auth': form(), 'bp-auth-login': form(login=False), 'bp-auth-err': form(err=True), 'bp-auth-done': DONE}.items():
    (OUT / f'{n}.html').write_text(page(b), encoding='utf-8'); print(n)
