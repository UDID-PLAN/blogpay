#!/usr/bin/env python3
"""v1.5 : 팬톡 블로그페이 연결 화면(ft-conn) 목업. build-fantalk-v12.py 의 공통 조각만 불러와 이 화면만 새로 만든다."""
import os
import pathlib
TERMS = '팬톡AI 연동 서비스 이용약관' if os.environ.get('FT_V18') == '1' else '팬톡 AI 상담 연동 서비스 이용약관'  # v1.8 : 약관 기획서와 이름 통일
_src = (pathlib.Path(__file__).resolve().parent / 'build-fantalk-v12.py').read_text(encoding='utf-8')
exec(_src[:_src.index('auth(\'login\'')].replace("'''", "'''"))
V19 = os.environ.get('FT_V19') == '1'  # v1.9 : 계정 입력은 블로그페이 계정 인증 화면으로 이동, 약관 동의만 받음
INP = 'margin-top:6px;width:100%;box-sizing:border-box;height:44px;border:1px solid #e5e5e5;border-radius:10px;padding:0 12px;font-size:14px;background:#fff'


def term_row(i, t):
    return (f'<div class="flex items-center gap-2 text-sm" id="tm{i}"><span class="flex size-4 shrink-0 items-center justify-center rounded border border-foreground bg-foreground text-background text-[10px]">✓</span>'
            f'<span class="min-w-0 flex-1 text-strong">{t} <span class="text-light">(필수)</span></span><span class="text-xs text-light underline" id="tmv{i}">보기</span></div>')


def conn_page(err=False):
    ok = not err
    all_chk = ('<span class="flex size-4 shrink-0 items-center justify-center rounded border border-foreground bg-foreground text-background text-[10px]">✓</span>')
    terms = (f'<div class="{CARD}" id="agree" style="margin-top:16px"><div class="space-y-2">'
             + term_row(1, f'{TERMS} 동의') + '</div>'
             '<p class="text-xs text-light" id="tmNote" style="margin-top:8px">이 약관에는 AI 상담 제공을 위한 개인정보 처리 위탁과 재위탁 승인이 포함돼 있어요.</p></div>')
    errbox = ('<p id="err" class="text-xs" style="margin-top:8px;color:#dc2626">블로그페이 아이디 또는 비밀번호가 맞지 않습니다. 다시 입력해 주세요.</p>' if err else '')
    form = (f'<div id="frmConn"><label class="{LBL}" for="inId">블로그페이 아이디</label><input id="inId" value="sample_admin" style="{INP}">'
            f'<label class="{LBL}" for="inPw" style="margin-top:14px">비밀번호</label><input id="inPw" type="password" value="password12" style="{INP}{";border-color:#dc2626" if err else ""}">{errbox}'
            '<p class="text-xs text-light" id="pwNote" style="margin-top:8px">비밀번호는 연결을 확인하는 데만 사용하고 저장하지 않아요.</p></div>')
    btns = (f'<div class="flex gap-2" style="margin-top:20px"><span class="{BTN_S}" id="btnCancel" style="flex:1">취소</span>'
            f'<span class="{BTN_P}" id="btnOk" style="flex:1">동의하고 연동하기</span></div>')
    sub = '블로그페이 관리자 계정으로 연결해 주세요. 연결하면 쇼핑몰의 고객 문의를 팬톡 AI가 응대해요.'
    if V19:
        sub = '쇼핑몰을 확인하고 약관에 동의해 주세요. 연결하면 쇼핑몰의 고객 문의를 팬톡 AI가 응대해요.'
        form = (f'<div class="{CARD}" id="shop"><p class="text-xs text-light">연결할 쇼핑몰</p><p class="text-sm font-semibold text-strong" style="margin-top:4px">{SHOP}</p>'
                f'<p class="text-xs text-light" style="margin-top:2px">{URL}</p></div>')
    inner = heading('블로그페이 연결', sub) + form + terms + btns
    s = shell('블로그페이 연결', 0, inner, bar=False)
    dump(s, 'conn-err' if err else 'conn')


conn_page(False)
if not V19:
    conn_page(True)
