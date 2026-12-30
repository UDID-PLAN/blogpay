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
.api{background:#f8fafc;border:2px solid #e2e8f0;border-radius:10px;padding:14px 6px 14px 16px}.api>b{display:block;color:#1e293b;font-size:15px;font-weight:600;margin-bottom:8px}
.sc{height:220px;overflow-y:scroll;padding-right:12px;font-size:13px;line-height:1.6;color:#64748b}.sc.full{height:auto;overflow:visible}.sc::-webkit-scrollbar{width:8px}.sc::-webkit-scrollbar-track{background:#e9eef4;border-radius:4px}.sc::-webkit-scrollbar-thumb{background:#a3b1c2;border-radius:4px}
.sc dl{margin:0;word-break:keep-all}.sc dt{color:#1e293b;font-weight:600;margin-top:10px}.sc dt:first-child{margin-top:0}.sc dd{margin:2px 0 0;padding-left:10px;text-indent:-10px}.sc .q{color:#ef4444}
html::-webkit-scrollbar,body::-webkit-scrollbar{display:none}
section.loginRenewal{width:600px!important;max-width:none!important}
.agr{display:flex;align-items:center;gap:8px;margin:14px 0 18px;font-size:14px;color:#1e293b}.agr i{width:18px;height:18px;border-radius:4px;background:#3b82f6;display:flex;align-items:center;justify-content:center;flex:none}.agr i::after{content:'';width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg);margin-top:-2px}.agr em{font-style:normal;font-weight:600;color:#3b82f6}
section.loginRenewal .loginBox input{padding:0 12px!important;display:block;box-sizing:border-box}section.loginRenewal .loginBox #inPw{margin-bottom:8px!important}section.loginRenewal .loginBox input.er{border-color:#ef4444!important}
.er-t{color:#ef4444;font-size:13px;line-height:1.6;margin:0 0 2px}.nt{color:#64748b;font-size:13px;line-height:1.6;margin:0 0 8px}
section.loginRenewal .loginBox p.btn-box{margin:14px 0 0;padding:0;background:none;border:0;line-height:1.6}"""
# OpenAPI 사용 권한 안내 : (제목, [(문구, 확인 전 여부)])  — build-spec-v19.py 가 복사용 문구로도 사용
NOTICE = [
  ('권한을 받는 곳', [('팬톡 (운영 : ㈜유디아이디)', 0)]),
  ('사용 목적', [('구매자 문의 답변', 0), ('판매자 문의 답변 (판매자용 상담창)', 1)]),
  ('권한 범위', [('상품 : 조회, 등록, 수정, 상태 변경, 복사, 삭제', 1), ('주문 : 조회, 상태 변경, 송장 변경, 삭제', 1), ('게시글 : 조회, 작성, 수정, 상태 변경, 삭제 (답글 포함)', 1), ('배송 : 묶음 그룹, 배송비 조회', 1)]),
  ('조회되는 개인정보', [('주문 : 회원번호, 주문자명, 전화번호, 이메일, IP 주소, 수령인명, 수령인 연락처, 우편번호, 주소, 배송 요청사항, 입금자명, 은행명, 계좌번호, 예금주, 현금영수증 번호, 주문 비밀번호', 1), ('게시글 : 회원번호, 작성자명, 전화번호, 이메일, IP 주소, 문의 내용, 첨부파일, 게시글 비밀번호', 1)]),
  ('유지 기간', [('동의한 날부터 팬톡 AI 연동을 해제할 때까지 유지되며, 해제하면 인증 토큰을 폐기합니다.', 1)]),
  ('인증 정보 보호', [('비밀번호는 계정 확인에만 사용하며, 저장하거나 팬톡에 전달하지 않습니다.', 0), ('인증 토큰은 암호화하여 전송하고 보관합니다.', 1)]),
  ('동의를 거부할 권리', [('동의를 거부할 수 있습니다. 거부하면 팬톡 AI 연동을 이용할 수 없으며, 다른 블로그페이 기능은 그대로 이용할 수 있습니다.', 0)]),
  ('함께 확인할 내용', [('개인정보 처리 위탁 · 재위탁, 국외 이전, 기록 보관 기간은 다음 단계의 팬톡AI 연동 서비스 이용약관에서 안내합니다.', 0)])]
NHTML = '<dl>' + ''.join(f'<dt>{i}. {k}</dt>' + ''.join(f'<dd{" class=q" if q else ""}>- {x}</dd>' for x, q in v) for i, (k, v) in enumerate(NOTICE, 1)) + '</dl>'
NOTICE_TEXT = 'OpenAPI 사용 권한 안내\n' + '\n'.join(f'{i}. {k}\n' + '\n'.join('- ' + x for x, _ in v) for i, (k, v) in enumerate(NOTICE, 1))
page = lambda b: f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>블로그페이 계정 인증</title>{LINKS}<style>{CSS}</style></head><body><section class="loginRenewal"><h1>{LOGO}</h1><div class="loginBox">{b}</div></section></body></html>'
def form(login=True, err=False, full=False):
    idf = '<input id="inId" type="text" value="sample_admin" disabled>' if login else '<input id="inId" type="text" placeholder="아이디">'
    return ('<p class="txt" id="hd">블로그페이 계정 인증<span id="sub">팬톡 AI 연동을 위해 블로그페이 계정을 확인합니다.</span></p>'
      f'<div class="api" id="api"><b>OpenAPI 사용 권한 안내</b><div class="sc{" full" if full else ""}">{NHTML}</div></div>'
      '<div class="agr" id="ck"><i></i><span><em>[필수]</em> OpenAPI 사용 권한 부여에 동의합니다.</span></div>'
      f'{idf}<input id="inPw" type="password" class="{"er" if err else ""}" value="{"password1" if login else ""}" placeholder="비밀번호">'
      + ('<p class="er-t" id="err">아이디 또는 비밀번호가 맞지 않습니다. 다시 입력해 주세요.</p>' if err else '') +
      '<p class="nt" id="pwNote">비밀번호는 블로그페이에서만 확인하며 팬톡에 전달하지 않습니다.</p>'
      '<button type="button" id="btnOk">동의하고 인증하기</button><p class="btn-box"><a id="btnCancel">취소</a></p>')
DONE = ('<p class="txt" id="hd">계정이 확인되었습니다<span id="sub">팬톡으로 이동해 약관 동의와 AI 설정을 이어서 진행합니다.</span></p>'
        '<p class="nt" id="mv" style="text-align:center">자동으로 이동하지 않으면 아래 버튼을 눌러 주세요.</p><button type="button" id="btnGo">팬톡으로 이동</button>')
if __name__ == '__main__':
  for n, b in {'bp-auth': form(), 'bp-auth-full': form(full=True), 'bp-auth-login': form(login=False), 'bp-auth-err': form(err=True), 'bp-auth-done': DONE}.items():
    (OUT / f'{n}.html').write_text(page(b), encoding='utf-8'); print(n)
