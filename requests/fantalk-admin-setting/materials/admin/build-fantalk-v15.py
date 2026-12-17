#!/usr/bin/env python3
"""v1.5 : 팬톡 블로그페이 연결 화면(ft-conn) 목업. build-fantalk-v12.py 의 공통 조각만 불러와 이 화면만 새로 만든다."""
import pathlib
_src = (pathlib.Path(__file__).resolve().parent / 'build-fantalk-v12.py').read_text(encoding='utf-8')
exec(_src[:_src.index('auth(\'login\'')].replace("'''", "'''"))
INP = 'margin-top:6px;width:100%;box-sizing:border-box;height:44px;border:1px solid #e5e5e5;border-radius:10px;padding:0 12px;font-size:14px;background:#fff'


def term_row(i, t):
    return (f'<div class="flex items-center gap-2 text-sm" id="tm{i}"><span class="flex size-4 shrink-0 items-center justify-center rounded border border-foreground bg-foreground text-background text-[10px]">✓</span>'
            f'<span class="min-w-0 flex-1 text-strong">{t} <span class="text-light">(필수)</span></span><span class="text-xs text-light underline" id="tmv{i}">보기</span></div>')


def conn_page(err=False):
    ok = not err
    all_chk = ('<span class="flex size-4 shrink-0 items-center justify-center rounded border border-foreground bg-foreground text-background text-[10px]">✓</span>')
    terms = (f'<div class="{CARD}" id="agree" style="margin-top:16px"><div class="flex items-center gap-2 text-sm font-semibold text-strong" id="agAll">{all_chk}<span>전체 동의</span></div><div class="space-y-2" style="margin-top:8px">'
             + term_row(1, '팬톡 AI 연동 이용약관 동의') + term_row(2, '구매자 개인정보의 처리 위탁 동의') + term_row(3, '구매자 개인정보의 국외 이전 동의') + '</div></div>')
    errbox = ('<p id="err" class="text-xs" style="margin-top:8px;color:#dc2626">블로그페이 아이디 또는 비밀번호가 맞지 않습니다. 다시 입력해 주세요.</p>' if err else '')
    form = (f'<div id="frmConn"><label class="{LBL}" for="inId">블로그페이 아이디</label><input id="inId" value="sample_admin" style="{INP}">'
            f'<label class="{LBL}" for="inPw" style="margin-top:14px">비밀번호</label><input id="inPw" type="password" value="password12" style="{INP}{";border-color:#dc2626" if err else ""}">{errbox}'
            '<p class="text-xs text-light" id="pwNote" style="margin-top:8px">입력한 비밀번호는 연동 확인에만 사용하고 확인 직후 삭제해요. 팬톡에는 저장되지 않아요.</p></div>')
    btns = (f'<div class="flex gap-2" style="margin-top:20px"><span class="{BTN_S}" id="btnCancel" style="flex:1">취소</span>'
            f'<span class="{BTN_P}" id="btnOk" style="flex:1">동의하고 연동하기</span></div>')
    inner = heading('블로그페이 연결', '블로그페이 관리자 계정으로 연결해 주세요. 연결하면 쇼핑몰의 고객 문의를 팬톡 AI가 응대해요.') + form + terms + btns
    s = shell('블로그페이 연결', 0, inner, bar=False)
    dump(s, 'conn-err' if err else 'conn')


conn_page(False)
conn_page(True)
