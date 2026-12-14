#!/usr/bin/env python3
"""블로그페이 관리자 '팬톡 AI > 연동 및 동의 설정' 화면 상태 가공.
베이스: 저장소의 실제 관리자 저장본(meta-product-sync/materials/admin/sns_connect.html + files/)에서 DOM만 바꿔 상태를 연출한다.
출력: real/<state>.html  (shot.mjs / measure.mjs 로 캡처·측정)
"""
import re, pathlib
from bs4 import BeautifulSoup
BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE.parents[2] / 'meta-product-sync' / 'materials' / 'admin' / 'sns_connect.html'
OUT = BASE / 'real'
H = lambda h: BeautifulSoup(h, 'html.parser')

ACTIONS = [  # (표시명, 설정키)
    ('배송지·주문 정보 변경', 'info'), ('환불 계좌 입력', 'acct'),
    ('주문 취소 (전체)', 'full'), ('현금영수증 발급 신청', 'rcpt'),
    ('주문 취소 접수 (부분)', 'part'), ('현금영수증 취소', 'rcptc'),
    ('교환/반품 신청 접수', 'exch'), ('정기결제 구독 취소', 'sub'),
    ('주문 취소 철회', 'wd'), (None, None)]
MODE = {'OFF': ('사용 안함', 'label-default'), 'REQ': ('요청 접수만', 'label-warning'),
        'APR': ('승인 후 실행', 'label-danger'), 'AUTO': ('자동 실행', 'label-success')}
CFG = {'info': 'APR', 'acct': 'AUTO', 'full': 'AUTO', 'rcpt': 'AUTO', 'part': 'REQ', 'rcptc': 'OFF', 'exch': 'APR', 'sub': 'OFF', 'wd': 'OFF'}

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
#nAlert h4{margin:0 0 12px;font-size:16px;font-weight:400}#nAlert p{margin:0;font-size:14px;line-height:20px}#nAlert .b{display:flex;justify-content:flex-end;gap:8px;margin-top:22px}
#nAlert .b span{display:inline-block;padding:10px 24px;border-radius:999px;background:#2f5a8f;color:#fff;font-size:14px}#nAlert .b span.c{background:#e8eef6;color:#2f5a8f}
.modal-backdrop.in{opacity:.5}
</style>"""

def sec(id_, title, right, body):
    return (f'<div class="table-wrap fai" id="{id_}"><table class="table table-bordered"><tbody><tr><td>'
            f'<div class="down-wrap active"><span class="sec-tit">{title}</span><div class="float_r">{right}</div></div>'
            f'</td></tr><tr><td class="table-pt10 table-pb10">{body}</td></tr></tbody></table></div>')

def page(consent, use, ver, hist, terms_modal=False, revoke_alert=False, revoked_at=None, consent_modal=None):
    s = BeautifulSoup(SRC.read_text(encoding='utf-8'), 'html.parser')
    for t in s.find_all('script'):
        t.decompose()
    s.head.append(H(CSS))
    for t in s.select('#fantalk-chat-launcher, #fantalk-chat-panel'):
        t.decompose()
    # GNB: 팬톡 AI 대메뉴 (부가서비스 오른쪽)
    ul = s.select_one('#navbar ul.dropdown')
    for li in ul.find_all('li', recursive=False):
        li['class'] = [c for c in (li.get('class') or []) if c != 'active']
        if li.a and li.a.get_text(strip=True).startswith('부가서비스'):
            anchor = li
    anchor.insert_after(H('<li class="active" id="gnbAi"><a href="javascript:;">팬톡 AI<span class="fai-new">NEW</span></a></li>'))
    # LNB
    side = s.select_one('.sidebar .menusub1')
    side.clear()
    side.append(H('<h4 class="lnb_title">팬톡 AI</h4>'))
    side.append(H('<ul class="nav nav-sidebar" id="lnb"><li class="active" id="lnb1"><a href="javascript:;">연동 및 동의 설정</a></li>'
                  '<li id="lnb2"><a href="javascript:;">AI 주문 요청 · 처리<span class="fai-badge">4</span></a></li>'
                  '<li id="lnb3"><a href="javascript:;">전체 감사 로그 · 추적</a></li></ul>'))
    # 본문
    main = s.select_one('.main.clearfix')
    hdr = main.select_one('h2.page-header .pull-left')
    for e in list(main.children):
        if getattr(e, 'name', None) and e.name != 'h2':
            e.decompose()
    hdr.string = '연동 및 동의 설정'
    h2 = hdr.parent
    h2['style'] = 'position:relative'
    h2.append(H('<a href="javascript:;" class="btn btn-default btn-sm" id="btnList" style="position:absolute;right:0;top:50%;margin-top:-24px;float:none">AI 주문 요청 · 처리 목록 →</a>'))
    warn = ('<div class="alert alert-warning mb20" id="warn" style="line-height:1.9;margin-bottom:20px">'
            '- 연동을 켜면 상점 구매자의 문의에 팬톡 AI가 답하고, 허용된 범위 안에서 주문 정보를 조회·처리합니다.<br>'
            '- <strong>관리자 화면의 블로그페이 고객센터 상담창</strong>은 이 설정과 관계없이 그대로 유지됩니다.</div>')
    # 카드 1
    u_on, u_off = ('checked=""', '') if use else ('', 'checked=""')
    if consent:
        cons = (f'<span class="stt on">동의함</span>약관 판본 <strong>v3.0</strong> · 2026-12-14 14:20 · 동의 관리자 sam***'
                '<span class="row-r"><a href="javascript:;" class="btn btn-default btn-sm" id="btnTerms">약관 보기</a> '
                '<a href="javascript:;" class="btn btn-danger btn-sm" id="btnRevoke">동의 철회</a></span>')
    else:
        extra = f'철회 완료 · {revoked_at}' if revoked_at else '약관에 동의하면 팬톡 에이전트가 열리고, 연동을 마치면 사용함으로 전환됩니다.'
        cons = (f'<span class="stt off">동의 안 함</span>{extra}'
                '<span class="row-r"><a href="javascript:;" class="btn btn-primary btn-sm" id="btnStart">동의하고 연동 켜기</a></span>')
    card1_body = (f'<table class="table table-bordered al" style="margin:0"><colgroup><col width="15%"><col width=""></colgroup><tbody>'
        f'<tr id="rUse"><th class="text-center">팬톡 AI 연동 사용</th><td><label class="radio-inline"><input type="radio" name="u" {u_on}>사용함</label>'
        f'<label class="radio-inline"><input type="radio" name="u" {u_off}>사용안함</label>'
        f'<span class="row-r muted">사용안함 시 팬톡 API 호출 즉시 거절 (403 / 2203)</span></td></tr>'
        f'<tr id="rConsent"><th class="text-center">정보 공유 동의</th><td>{cons}</td></tr></tbody></table>')
    c1 = sec('cBase', '기본 연동 및 정보 공유 동의', '', card1_body)
    # 카드 2
    en = consent
    bt = (f'<a href="javascript:;" class="btn btn-primary btn-sm" id="btnAgent"{"" if en else " disabled"}>팬톡 에이전트에서 설정 변경 ↗</a>'
          if en else '<a href="javascript:;" class="btn btn-default btn-sm disabled" id="btnAgent">팬톡 에이전트에서 설정 변경 ↗</a>')
    cells = ''
    for i in range(0, len(ACTIONS), 2):
        row = ''
        for name, k in ACTIONS[i:i + 2]:
            if name:
                m = MODE[CFG[k] if ver else 'OFF']
                row += f'<td>{name}</td><td class="text-center"><span class="label {m[1]}">{m[0]}</span></td>'
            else:
                row += '<td></td><td></td>'
        cells += f'<tr id="r{i//2}">{row}</tr>'
    limit = '50,000원' if ver else '0원'
    card2_body = (f'<p class="muted" style="margin:0 0 10px">3차 직접 처리 허용 범위와 자동 한도는 팬톡 에이전트에서 변경하며, 저장 즉시 자동 동기화됩니다.'
        f'<span class="row-r" id="ver">설정 판본 <strong style="color:#2563eb">v{ver}{"" if ver else " (미설정)"}</strong> · 자동 한도 <strong>{limit}</strong></span></p>'
        '<table class="table table-bordered al" id="allow" style="margin:0"><colgroup><col width="28%"><col width="22%"><col width="28%"><col width="22%"></colgroup>'
        '<thead><tr><th class="text-center">3차 기능 (9종)</th><th class="text-center">현재 허용 상태</th><th class="text-center">3차 기능 (9종)</th><th class="text-center">현재 허용 상태</th></tr></thead>'
        f'<tbody>{cells}</tbody></table>')
    c2 = sec('cAllow', '팬톡 에이전트 직접 처리 허용 현황 (읽기 전용)', bt, card2_body)
    # 카드 3
    if hist:
        rows = ''.join(f'<tr><td class="text-center">{a}</td><td class="text-center">v3.0</td><td class="text-center"><span class="label {c}">{b}</span></td><td class="text-center">sam***</td><td>{d}</td></tr>' for a, b, c, d in hist)
    else:
        rows = '<tr id="histEmpty"><td colspan="5" class="text-center" style="padding:30px 0;color:#64748b">변경 이력이 없습니다.</td></tr>'
    card3_body = ('<table class="table table-bordered al" id="hist" style="margin:0"><thead><tr><th class="text-center" width="18%">변경 일시</th><th class="text-center" width="10%">약관 판본</th>'
                  '<th class="text-center" width="18%">처리 내용</th><th class="text-center" width="14%">처리 관리자</th><th class="text-center">비고</th></tr></thead>'
                  f'<tbody>{rows}</tbody></table>')
    c3 = sec('cHist', '동의 및 연동 변경 이력', '<span class="sec-txt">동의 · 철회 시각과 관리자 자동 기록</span>', card3_body)
    main.append(H(warn + c1 + c2 + c3))
    if terms_modal:
        s.body.append(H('<div class="modal-backdrop fade in"></div><div class="modal fade in" style="display:block" id="mTerms"><div class="modal-dialog"><div class="modal-content">'
            '<div class="modal-header"><button type="button" class="close" id="mClose"><span>×</span></button><h4 class="modal-title">팬톡 AI 연동 정보 공유 약관 (v3.0)</h4></div>'
            '<div class="modal-body"><div id="tbox" style="border:1px solid #e2e8f0;background:#f8fafc;padding:14px 16px;line-height:1.9">'
            '1. 상점 구매자 문의 응대를 위해 주문·배송·결제 상태를 조회합니다.<br>2. 구매자 문자 인증(SMS OTP) 번호는 주문자 대조에만 사용합니다.<br>'
            '3. 3차 직접 처리는 판매자가 팬톡 에이전트에서 별도 허용한 항목만 실행합니다.<br>4. 언제든 연동을 끄면 조회·처리 요청이 즉시 차단됩니다.</div></div>'
            '<div class="modal-footer"><button type="button" class="btn btn-default" id="mFooterClose">닫기</button></div></div></div></div>'))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    if consent_modal is not None:
        on = consent_modal
        ck = ('<i id="ckBox" style="display:inline-block;width:18px;height:18px;border:1px solid #94a3b8;border-radius:3px;background:%s;vertical-align:middle;margin-right:8px;position:relative;color:#fff;font-size:13px;line-height:16px;text-align:center;font-style:normal">%s</i>' % ('#3b82f6' if on else '#fff', '✓' if on else ''))
        s.body.append(H('<div class="modal-backdrop fade in"></div><div class="modal fade in" style="display:block" id="mConsent"><div class="modal-dialog"><div class="modal-content">'
            '<div class="modal-header"><button type="button" class="close" id="mClose"><span>×</span></button><h4 class="modal-title">팬톡 AI 연동 정보 공유 약관 (v3.0)</h4></div>'
            '<div class="modal-body"><div id="tbox" style="border:1px solid #e2e8f0;background:#f8fafc;padding:14px 16px;line-height:1.9">'
            '1. 상점 구매자 문의 응대를 위해 주문·배송·결제 상태를 조회합니다.<br>2. 구매자 문자 인증(SMS OTP) 번호는 주문자 대조에만 사용합니다.<br>'
            '3. 3차 직접 처리는 판매자가 팬톡 에이전트에서 별도 허용한 항목만 실행합니다.<br>4. 언제든 연동을 끄면 조회·처리 요청이 즉시 차단됩니다.</div>'
            '<p style="margin:10px 0 0"><a href="javascript:;" id="lFull" style="color:#2563eb;text-decoration:underline">약관 전문 보기</a></p>'
            f'<p style="margin:14px 0 0;font-weight:600" id="ckRow">{ck}위 약관에 동의합니다 (필수)</p></div>'
            '<div class="modal-footer"><button type="button" class="btn btn-default" id="mCancelBtn">취소</button> '
            f'<button type="button" class="btn btn-primary{"" if on else " disabled"}" id="mOkBtn">확인</button></div></div></div></div>'))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    if revoke_alert:
        s.body.append(H('<div id="nAlert"><h4>sample.shop.blogpay.co.kr 내용:</h4><p id="nMsg">정보 공유 동의를 철회하면 팬톡 AI 연동 사용도 함께 꺼집니다.<br>계속할까요?</p>'
                        '<div class="b"><span id="mOk">확인</span><span class="c" id="mCancel">취소</span></div></div>'))
    return str(s)

HIST_DONE = [('2026-12-14 14:20:18', '동의 및 연동 켬', 'label-success', '약관 동의 후 팬톡 에이전트 연동 완료')]
STATES = {
  'a-link-before':   dict(consent=False, use=False, ver=0, hist=[]),
  'a-link-done':     dict(consent=True, use=True, ver=3, hist=HIST_DONE),
  'a-link-done-new': dict(consent=True, use=True, ver=0, hist=HIST_DONE),
  'a-link-off':      dict(consent=True, use=False, ver=3, hist=[('2026-12-14 16:02:11', '연동 끔', 'label-default', '판매자가 연동 사용을 사용안함으로 변경')] + HIST_DONE),
  'a-link-revoked':  dict(consent=False, use=False, ver=3, hist=[('2026-12-14 16:02:11', '동의 철회 · 연동 끔', 'label-danger', '동의 철회에 따른 연동 자동 해제')] + HIST_DONE, revoked_at='2026-12-14 16:02'),
  'a-link-consent':  dict(consent=False, use=False, ver=0, hist=[], consent_modal=False),
  'a-link-consent-on': dict(consent=False, use=False, ver=0, hist=[], consent_modal=True),
  'a-link-terms':    dict(consent=True, use=True, ver=3, hist=HIST_DONE, terms_modal=True),
  'a-link-revoke':   dict(consent=True, use=True, ver=3, hist=HIST_DONE, revoke_alert=True),
}
for name, kw in STATES.items():
    (OUT / f'{name}.html').write_text(page(**kw), encoding='utf-8')
    print(name)
