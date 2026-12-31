#!/usr/bin/env python3
"""v1.2 : 블로그페이 관리자 '팬톡 AI > 연동 설정' 화면 상태 가공 (v1.1 기반 · 업무 묶음 · 처리 방식 3단계).
베이스: 저장소의 실제 관리자 저장본(meta-product-sync/materials/admin/sns_connect.html + files/)에서 DOM만 바꿔 상태를 연출한다.
출력: real/c-link-*.html  (shot.mjs / measure.mjs 로 캡처·측정)
"""
import re, pathlib
from bs4 import BeautifulSoup
import os
from pathlib import Path
V15 = os.environ.get('FT_V15') == '1'  # v1.5 : 연동 설정의 [팬톡 대시보드] 삭제 · 메뉴명 AI 업무 목록
V14 = os.environ.get('FT_V14') == '1'  # v1.4 빌드에서만 켬 (v1.3 산출물 재생성 시 기존 모양 유지)

V19 = os.environ.get('FT_V19') == '1'  # v1.9 : 연동 변경 이력에 쇼핑몰 정보 사용 동의 추가 · 해제 시 함께 철회
V17 = os.environ.get('FT_V17') == '1'  # v1.7 : GNB [AI 관리] 통합 대메뉴 · LNB 팬톡 AI / 게시판 AI 상담 묶음
V17_CSS = '<style id="v17menu">.sidebar .lnb_grp{padding:14px 14px 5px;font-size:12px;font-weight:600;color:#7b8794;background:#fff}.sidebar .lnb_grp+ul.nav-sidebar{margin-top:0}</style>'
def v17_lnb(active):
    """active: 1=연동 설정, 2=AI 업무 목록, 0=없음"""
    a = lambda i: ' class="active"' if i == active else ''
    return ('<h4 class="lnb_title">AI 관리</h4>'
            '<div class="lnb_grp">팬톡 AI</div>'
            f'<ul class="nav nav-sidebar" id="lnb"><li{a(1)} id="lnb1"><a href="javascript:;">연동 설정</a></li><li{a(2)} id="lnb2"><a href="javascript:;">AI 업무 목록</a></li></ul>'
            '<div class="lnb_grp">게시판 AI 상담</div>'
            '<ul class="nav nav-sidebar" id="lnb_b"><li><a href="javascript:;">기본 · 상담 설정</a></li><li><a href="javascript:;">연동 · 인증 관리</a></li><li><a href="javascript:;">답변 이력 · 확인 필요</a></li></ul>')
BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE.parents[2] / 'meta-product-sync' / 'materials' / 'admin' / 'sns_connect.html'
OUT = BASE / 'real'
H = lambda h: BeautifulSoup(h, 'html.parser')

GROUPS = [  # (AI 업무, 설명, 미사용, 설정키)  — 블로그페이 3차 API 1개 = 1줄 (팬톡 답변 12-15)
    ('주문 정보 변경', '', False, 'info'),
    ('주문 전체취소', '', False, 'cancel'),
    ('주문 부분취소', '', False, 'part'),
    ('주문 부분취소 철회', '', False, 'wd'),
    ('교환/반품 신청', '', False, 'exch'),
    ('환불 계좌 입력', '', False, 'acct'),
    ('현금영수증 발급', '', False, 'rcpt'),
    ('현금영수증 취소', '', False, 'rcptc'),
    ('정기결제 구독 취소', '', False, 'sub')]
MODE = {'OFF': ('사용 안함', 'label-default'), 'REQ': ('요청 접수만', 'label-warning'), 'AUTO': ('자동 처리', 'label-success')}
CFG = {'info': 'REQ', 'cancel': 'AUTO', 'part': 'REQ', 'wd': 'OFF', 'exch': 'REQ', 'acct': 'AUTO', 'rcpt': 'AUTO', 'rcptc': 'OFF', 'sub': 'OFF'}
TERMS = (BASE / 'terms-body.html').read_text(encoding='utf-8')

CSS = """<style id="mockfix">
input[type=radio]{-webkit-appearance:radio!important;appearance:auto!important;opacity:1!important;position:static!important;width:14px!important;height:14px!important;display:inline-block!important;margin:0 5px 0 0!important;visibility:visible!important}
#fantalk-chat-launcher,#fantalk-chat-panel,.btn-totop,.toast-container{display:none!important}
.fai-new{display:inline-block;margin-left:5px;padding:0 4px;border-radius:3px;background:#ef4444;color:#fff;font-size:9px;line-height:14px;font-weight:700;vertical-align:middle;font-style:italic}
.fai-badge{float:right;min-width:18px;height:18px;line-height:18px;border-radius:9px;background:#ef4444;color:#fff;font-size:11px;text-align:center;padding:0 5px;margin-top:2px}
.fai .sec-txt{font-size:12px;color:#64748b;font-weight:400}
.fai .label{display:inline-block;min-width:74px;padding:5px 8px;font-size:12px;font-weight:600}
.fai table.al th,.fai table.al td{vertical-align:middle!important}
.fai .stt{display:inline-block;padding:3px 9px;border-radius:3px;font-size:12px;font-weight:700;color:#fff;margin-right:8px}
.fai .stt.on{background:#16a34a}.fai .stt.off{background:#64748b}
.fai .muted{color:#64748b;font-size:12px}
.fai .row-r{float:right}
.fai .btn[disabled],.fai .btn.disabled{opacity:.5;cursor:not-allowed}
#nAlert{position:fixed;top:24px;left:50%;margin-left:-180px;width:360px;background:#fff;border-radius:16px;box-shadow:0 4px 24px rgba(0,0,0,.35);padding:24px 24px 20px;z-index:99999;transform:scale(1.4);transform-origin:top center;font-family:Pretendard,"Noto Sans KR",sans-serif;color:#1f1f1f}
#nAlert h4{margin:0 0 14px;font-size:16px;font-weight:600;color:#1f1f1f}#nAlert p{margin:0;font-size:14px;line-height:20px}#nAlert .b{display:flex;justify-content:flex-end;gap:8px;margin-top:24px}
#nAlert .b span{display:inline-block;padding:9px 24px;border-radius:999px;background:#0b57d0;color:#fff;font-size:14px;font-weight:500}#nAlert .b span.c{background:#d3e3fd;color:#0b57d0}
.modal-backdrop.in{opacity:.5}
.tt{width:100%;border-collapse:collapse;margin:8px 0 10px;font-size:11px}.tt th,.tt td{border:1px solid #d5dbe3;padding:4px 6px;vertical-align:top}.tt th{background:#eef2f7}
html::-webkit-scrollbar,body::-webkit-scrollbar{display:none}#tbox::-webkit-scrollbar{width:14px}#tbox::-webkit-scrollbar-track{background:#eef0f3;border-left:1px solid #d5dbe3}#tbox::-webkit-scrollbar-thumb{background:#9aa3af;border-radius:7px;border:3px solid #eef0f3}
#tbox .clause{margin-bottom:10px}#tbox p{margin:3px 0;line-height:1.6}
#ckBox2 label{font-weight:400;margin:0}.ckb{display:inline-block;width:16px;height:16px;border:1px solid #94a3b8;border-radius:3px;background:#fff;vertical-align:middle;margin-right:8px;color:#fff;font-size:12px;line-height:14px;text-align:center;font-style:normal}.ckb.on{background:#3b82f6;border-color:#3b82f6}
</style>"""

def sec(id_, title, right, body):
    return (f'<div class="table-wrap fai" id="{id_}"><table class="table table-bordered"><tbody><tr><td>'
            f'<div class="down-wrap active"><span class="sec-tit">{title}</span><div class="float_r">{right}</div></div>'
            f'</td></tr><tr><td class="table-pt10 table-pb10">{body}</td></tr></tbody></table></div>')

def page(consent, linked, hist, revoke_alert=False, ver_txt=None, consent_modal=None, limit=True, terms_modal=False, approve=False, ust=None, notice=False, api_modal=False):
    """consent: 동의완료 여부 / linked: 연동완료 여부 / ver_txt: 연동 약관 행 우측 기록 문구"""
    s = BeautifulSoup(SRC.read_text(encoding='utf-8'), 'html.parser')
    for t in s.find_all('script'):
        t.decompose()
    s.head.append(H(CSS))
    for t in s.select('#fantalk-chat-launcher, #fantalk-chat-panel'):
        t.decompose()
    ul = s.select_one('#navbar ul.dropdown')
    for li in ul.find_all('li', recursive=False):
        li['class'] = [c for c in (li.get('class') or []) if c != 'active']
        if li.a and li.a.get_text(strip=True).startswith('부가서비스'):
            anchor = li
    anchor.insert_after(H('<li class="active" id="gnbAi"><a href="javascript:;">' + ('AI 관리' if V17 else '팬톡 AI') + '<span class="fai-new">NEW</span></a></li>'))
    side = s.select_one('.sidebar .menusub1')
    side.clear()
    if V17:
        s.head.append(H(V17_CSS))
        side.append(H(v17_lnb(1)))
    else:
        side.append(H('<h4 class="lnb_title">팬톡 AI</h4>'))
        side.append(H('<ul class="nav nav-sidebar" id="lnb"><li class="active" id="lnb1"><a href="javascript:;">연동 설정</a></li>'
                      '<li id="lnb2"><a href="javascript:;">' + ('AI 업무 목록' if V15 else '처리 내역') + '</a></li></ul>'))
    main = s.select_one('.main.clearfix')
    hdr = main.select_one('h2.page-header .pull-left')
    for e in list(main.children):
        if getattr(e, 'name', None) and e.name != 'h2':
            e.decompose()
    hdr.string = '연동 설정'
    h2 = hdr.parent
    h2['style'] = 'position:relative'
    warn = ('<div class="alert alert-warning mb20" id="warn" style="line-height:1.9;margin-bottom:20px">'
            '- 팬톡 AI를 연동하면 쇼핑몰 고객 문의에 응대하고 설정에 따라 주문 관련 업무를 처리할 수 있습니다.<br>'
            '- AI 업무별 처리 방식은 팬톡에서 변경할 수 있습니다.</div>')
    # 카드 1 : 서비스 연동
    ust = ust or ('on' if linked else 'before')
    NOTE = '<div class="muted" id="uNote" style="margin-top:8px">연결이 해제되었습니다. 다시 쓰려면 [팬톡AI 연동하기]를 눌러주세요.</div>' if notice else ''
    if ust == 'on':
        use = ('<span class="stt on" id="uState">사용 중</span>'
               '<a href="javascript:;" class="btn btn-default btn-sm" id="btnOff">팬톡AI 끄기</a> '
               '<a href="javascript:;" class="btn btn-danger btn-sm" id="btnUnlink">팬톡AI 연동해제</a>')
    elif ust == 'off':
        use = ('<span class="stt off" id="uState">꺼짐</span>'
               '<a href="javascript:;" class="btn btn-primary btn-sm" id="btnOn">팬톡AI 켜기</a> '
               '<a href="javascript:;" class="btn btn-danger btn-sm" id="btnUnlink">팬톡AI 연동해제</a>')
    elif ust == 'prep':
        use = ('<span class="stt off" id="uState">준비 중</span>'
               '<a href="javascript:;" class="btn btn-primary btn-sm" id="btnLink">팬톡AI 연동하기</a>')
    else:
        use = ('<span class="stt off" id="uState">사용 전</span>'
               '<a href="javascript:;" class="btn btn-primary btn-sm" id="btnLink">팬톡AI 연동하기</a>' + NOTE)
    if consent:
        cons = '<span class="stt on" id="cState">동의완료</span><span class="muted" id="cRec">' + (ver_txt or 'v3.0 2026-12-14 14:20 동의') + '</span><a href="javascript:;" class="btn btn-default btn-sm" id="btnTerms" style="margin-left:8px">약관 보기</a>'
    else:
        cons = '<span class="stt off" id="cState">미동의</span>' + (f'<span class="muted" id="cRec">{ver_txt}</span>' if ver_txt else '')
    lab = '연동 약관'
    if V19:  # v1.9 : 동의는 2가지지만 상태는 한 줄로 묶고 [약관 보기]만 2개
        lab = '약관 동의'
        if consent:
            cons = ('<span class="stt on" id="cState">동의완료</span><span class="muted" id="cRec">2026-12-14 14:20 동의</span>'
                    '<a href="javascript:;" class="btn btn-default btn-sm" id="btnApi" style="margin-left:8px">쇼핑몰 정보 이용 권한 보기</a> '
                    '<a href="javascript:;" class="btn btn-default btn-sm" id="btnTerms">연동 약관 보기</a>')
        else:
            cons = '<span class="stt off" id="cState">미동의</span>' + ('<span class="muted" id="cRec">2026-12-14 16:02 동의철회</span>' if ver_txt else '')
    card1_body = ('<table class="table table-bordered al" style="margin:0"><colgroup><col width="15%"><col width=""></colgroup><tbody>'
        f'<tr id="rUse"><th class="text-center">팬톡 AI 사용 여부</th><td>{use}</td></tr>'
        f'<tr id="rConsent"><th class="text-center">{lab}</th><td>{cons}</td></tr></tbody></table>')
    dash = ('' if V15 else ('<a href="javascript:;" class="btn btn-primary btn-sm" id="btnDash">팬톡 대시보드 ↗</a>' if linked
            else '<a href="javascript:;" class="btn btn-default btn-sm disabled" id="btnDash">팬톡 대시보드 ↗</a>'))
    c1 = sec('cBase', '서비스 연동', dash, card1_body)
    # 카드 2 : AI 업무 설정 (읽기 전용 표)
    bt = ('<a href="javascript:;" class="btn btn-primary btn-sm" id="btnAgent">설정 변경 ↗</a>' if linked
          else '<a href="javascript:;" class="btn btn-default btn-sm disabled" id="btnAgent">설정 변경 ↗</a>')
    cells = ''
    if V14:  # v1.4 : 9개 업무를 좌우 2열(5행 + 4행)로 배치 (v1.1.1 과 같은 방식)
        half = (len(GROUPS) + 1) // 2
        for i in range(half):
            row = ''
            for j in (i, i + half):
                if j < len(GROUPS):
                    name, inc, lim_on, k = GROUPS[j]
                    m = MODE[CFG[k] if linked else 'OFF']
                    row += f'<td>{name}</td><td class="text-center"><span class="label {m[1]}">{m[0]}</span></td>'
                else:
                    row += '<td></td><td></td>'
            cells += f'<tr id="r{i}">{row}</tr>'
    else:
        for i, (name, inc, lim_on, k) in enumerate(GROUPS):
            m = MODE[CFG[k] if linked else 'OFF']
            cells += (f'<tr id="r{i}"><td>{name}</td>'
                      f'<td class="text-center"><span class="label {m[1]}">{m[0]}</span></td></tr>')
    lim = '50,000원' if linked else '미설정'
    card2_body = ('<table class="table table-bordered al" id="lim" style="margin:0 0 10px"><colgroup><col width="20%"><col width=""></colgroup><tbody>'
        f'<tr><th class="text-center">자동 처리 한도</th><td>{lim}<span class="muted" style="margin-left:10px">자동 처리를 선택한 업무에서 주문 금액이 한도를 넘으면 요청 접수로 처리합니다.</span></td></tr></tbody></table>'
        + ('<table class="table table-bordered al" id="allow" style="margin:0"><colgroup><col width="28%"><col width="22%"><col width="28%"><col width="22%"></colgroup>'
           '<thead><tr><th class="text-center">AI 업무</th><th class="text-center">처리 방식</th><th class="text-center">AI 업무</th><th class="text-center">처리 방식</th></tr></thead>' if V14 else
           '<table class="table table-bordered al" id="allow" style="margin:0"><colgroup><col width="40%"><col width=""></colgroup>'
           '<thead><tr><th class="text-center">AI 업무</th><th class="text-center">처리 방식</th></tr></thead>') +
        f'<tbody>{cells}</tbody></table>')
    c2 = sec('cAllow', 'AI 업무 설정', bt, card2_body)
    # 카드 3 : 연동 변경 이력
    if hist:
        rows = ''.join(f'<tr><td class="text-center">{h[0]}</td><td class="text-center">{h[5] if len(h) > 5 else "v3.0"}</td><td class="text-center"><span class="label {h[2]}">{h[1]}</span></td><td class="text-center">{h[4] if len(h) > 4 else "sam***"}</td><td>{h[3]}</td></tr>' for h in hist)
    else:
        rows = '<tr id="histEmpty"><td colspan="5" class="text-center" style="padding:30px 0;color:#64748b">변경 이력이 없습니다.</td></tr>'
    card3_body = ('<table class="table table-bordered al" id="hist" style="margin:0"><thead><tr><th class="text-center" width="18%">변경 일시</th><th class="text-center" width="10%">약관 버전</th>'
                  '<th class="text-center" width="18%">변경 내용</th><th class="text-center" width="14%">관리자</th><th class="text-center">비고</th></tr></thead>'
                  f'<tbody>{rows}</tbody></table>')
    c3 = sec('cHist', '연동 변경 이력', '', card3_body)
    main.append(H(warn + c1 + c2 + c3))
    if consent_modal is not None:
        n = consent_modal  # 체크된 개수 0 / 4(전체)
        cb = lambda on: f'<i class="ckb{" on" if on else ""}">{"✓" if on else ""}</i>'
        allon = n == 4
        okt = '승인하고 연동하기' if approve else '동의하고 연동하기'
        sub = ('<p id="apvNote" style="margin:0 0 14px;color:#475569">팬톡에서 시작한 연동 요청입니다. 약관을 확인하고 동의하면 연동이 진행됩니다.</p>' if approve else '')
        s.body.append(H(f'<div class="modal-backdrop fade in"></div><div class="modal fade in" style="display:block" id="mConsent"><div class="modal-dialog"><div class="modal-content">'
            f'<div class="modal-header"><button type="button" class="close" id="mClose"><span>×</span></button><h4 class="modal-title">{"팬톡 AI 연동 승인" if approve else "팬톡 AI 연동 동의"}</h4></div>'
            f'<div class="modal-body">{sub}<div id="tbox" style="height:220px;overflow-y:scroll;border:1px solid #cbd5e1;background:#fff;padding:12px 14px;font-size:12px;line-height:1.6">{TERMS}</div>'
            '<div id="ckGroup" style="border:1px solid #cbd5e1;margin-top:20px;border-radius:3px">'
            f'<div id="ckAll" style="padding:11px 14px;font-weight:700;border-bottom:1px solid #e2e8f0">{cb(allon)}전체 동의합니다</div>'
            f'<div style="padding:9px 14px">{cb(allon)}<span style="color:#2563eb;font-weight:700">[필수]</span> 팬톡 AI 연동 이용약관 동의</div>'
            f'<div style="padding:9px 14px">{cb(allon)}<span style="color:#2563eb;font-weight:700">[필수]</span> 구매자 개인정보의 처리 위탁 동의</div>'
            f'<div style="padding:9px 14px" id="ckLast">{cb(allon)}<span style="color:#2563eb;font-weight:700">[필수]</span> 구매자 개인정보의 국외 이전 동의</div></div></div>'
            '<div class="modal-footer"><button type="button" class="btn btn-default" id="mCancelBtn">취소</button> '
            f'<button type="button" class="btn btn-primary{"" if allon else " disabled"}" id="mOkBtn">{okt}</button></div></div></div></div>'))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    if terms_modal:
        s.body.append(H('<div class="modal-backdrop fade in"></div><div class="modal fade in" style="display:block" id="mTerms"><div class="modal-dialog"><div class="modal-content">'
            '<div class="modal-header"><button type="button" class="close" id="tClose"><span>×</span></button><h4 class="modal-title">팬톡 AI 연동 약관</h4></div>'
            f'<div class="modal-body"><div id="tbox" style="height:300px;overflow-y:scroll;border:1px solid #cbd5e1;background:#fff;padding:12px 14px;font-size:12px;line-height:1.6">{TERMS}</div></div>'
            '<div class="modal-footer"><button type="button" class="btn btn-default" id="tCloseBtn">닫기</button></div></div></div></div>'))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    if api_modal:
        import importlib.util as _u
        sp = _u.spec_from_file_location('auth', Path(__file__).resolve().parent / 'build-auth-v19.py'); au = _u.module_from_spec(sp); sp.loader.exec_module(au)
        body = '<p style="margin:0 0 10px;font-size:13px"><b>쇼핑몰 정보 이용 권한 안내 (블로그페이 API)</b></p>' + ''.join(f'<div class="clause"><b>{i}. {k}</b>' + ''.join(f'<p>- {x}</p>' for x, _ in v) + '</div>' for i, (k, v) in enumerate(au.NOTICE, 1))
        s.body.append(H('<div class="modal-backdrop fade in"></div><div class="modal fade in" style="display:block" id="mTerms"><div class="modal-dialog"><div class="modal-content">'
            '<div class="modal-header"><button type="button" class="close" id="tClose"><span>×</span></button><h4 class="modal-title">쇼핑몰 정보 이용 권한 안내</h4></div>'
            f'<div class="modal-body"><div id="tbox" style="height:300px;overflow-y:scroll;border:1px solid #cbd5e1;background:#fff;padding:12px 14px;font-size:12px;line-height:1.6">{body}</div></div>'
            '<div class="modal-footer"><button type="button" class="btn btn-default" id="tCloseBtn">닫기</button></div></div></div></div>'))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    if revoke_alert:
        s.body.append(H('<div id="nAlert"><h4>sample.shop.blogpay.co.kr 내용:</h4><p id="nMsg">팬톡 AI 연동을 해제하시겠습니까?<br>AI 상담 및 주문 처리가 중단되며 약관 동의도 철회됩니다.</p>'
                        '<div class="b"><span id="mOk">확인</span><span class="c" id="mCancel">취소</span></div></div>'))
    return str(s)

HIST_DONE = [('2026-12-14 15:02:40', '업무 설정', 'label-info', '주문 전체취소 처리 방식 변경 (요청 접수만 → 자동 처리)', '팬톡(sel***)'),
             ('2026-12-14 14:20:18', '연동', 'label-success', '약관 동의 및 AI 업무 설정 후 연동 완료')]
V18 = os.environ.get('FT_V18') == '1'  # v1.8 : 준비 중 화면의 연동 변경 이력에 약관 동의 1줄
HIST_PREP = [('2026-12-14 14:20:18', '약관 동의', 'label-info', '팬톡 연결 화면에서 약관 동의', '팬톡(sel***)')] if V18 else []
REVOKE_ROW = '관리자가 연동 해제, 약관 동의 철회'
if V19:
    HIST_API = ('2026-12-14 14:18:05', '정보 이용 동의', 'label-info', '블로그페이 계정 인증 화면에서 쇼핑몰 정보 이용(블로그페이 API) 동의', 'sam***', 'v1.0')
    HIST_PREP = HIST_PREP + [HIST_API]
    HIST_DONE = [HIST_DONE[0], ('2026-12-14 14:35:40', '연동', 'label-success', 'AI 업무 설정 후 연동 완료', '팬톡(sel***)')] + HIST_PREP
    REVOKE_ROW = '관리자가 연동 해제, 약관 및 쇼핑몰 정보 이용(블로그페이 API) 동의 철회'
STATES = {
  'c-link-before':     dict(consent=False, linked=False, hist=[]),
  'c-link-done':       dict(consent=True, linked=True, hist=HIST_DONE),
  'c-link-off':        dict(consent=True, linked=True, hist=HIST_DONE, ust='off'),
  'c-link-prep':       dict(consent=True, linked=False, hist=HIST_PREP, ust='prep'),
  'c-link-revoked':    dict(consent=False, linked=False, ver_txt='v3.0 2026-12-14 16:02 동의철회', hist=[('2026-12-14 16:02:11', '연동해제', 'label-danger', REVOKE_ROW)] + HIST_DONE),
  'c-link-consent':    dict(consent=False, linked=False, hist=[], consent_modal=0),
  'c-link-approve':    dict(consent=False, linked=False, hist=[], consent_modal=4, approve=True),
  'c-link-consent-on': dict(consent=False, linked=False, hist=[], consent_modal=4),
  'c-link-terms':      dict(consent=True, linked=True, hist=HIST_DONE, terms_modal=True),
  **({'c-link-api': dict(consent=True, linked=True, hist=HIST_DONE, api_modal=True)} if V19 else {}),
  'c-link-revoke':     dict(consent=True, linked=True, hist=HIST_DONE, revoke_alert=True),
}
for f in OUT.glob('c-link-*.html'):
    f.unlink()
for name, kw in STATES.items():
    (OUT / f'{name}.html').write_text(page(**kw), encoding='utf-8')
    print(name)
