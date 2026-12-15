#!/usr/bin/env python3
"""v1.2 : 팬톡 화면(가입·로그인 · 업무 설정 · 자료 준비 · 답변 테스트 · 연동 완료 · 연동 설정) 상태 가공.
베이스: 팬톡 실제 화면 저장본(fantalk-src/login·signup·connect·f1·f2·f3.html + 팬톡 CSS)에서 DOM만 바꿔 상태를 연출한다.
  - login · signup : 가입·로그인 화면 그대로 (블로그페이 진입 안내만 추가)
  - f3 (온보딩 셸: 단계 표시 · 진행 막대 · 카드) : 업무 설정 · 자료 준비 · 답변 테스트
  - f1 (첫 답 채팅 위젯) : 답변 테스트의 채팅 위젯
  - connect (상점 연결 완료) : 연동 완료
  - 설정 > 워크스페이스 > 연동 : 메뉴 개편안 v1.0 의 설정 셸 이미지(st-ws) 위에 본문만 새로 구성
개인정보·상점 키는 샘플 값으로 바꾼다. 출력: fantalk-src/ft-*.html (shot.mjs / measure.mjs 로 캡처·측정, 폭은 CAP_W)
"""
import re, pathlib
from bs4 import BeautifulSoup

D = pathlib.Path(__file__).resolve().parent / 'fantalk-src'
H = lambda h: BeautifulSoup(h, 'html.parser')
SHOP, URL = '공구몰(sample)', 'sample.shop.blogpay.co.kr'


def soup(name):
    s = BeautifulSoup((D / f'{name}.html').read_text(encoding='utf-8'), 'html.parser')
    for img in s.find_all('img'):
        if img.get('alt') == 'FanTalk':
            cls = ' '.join(img.get('class', []))
            if 'md:hidden' in cls or 'dark:md:block' in cls:
                img.decompose()
                continue
            white = img.find_parent('aside') is not None
            img.replace_with(H(f'<span style="font-weight:800;font-size:20px;letter-spacing:-.02em;{"color:#fff" if white else ""}">FanTalk</span>'))
    return s


def dump(s, name):
    h = str(s).replace('최수빈', SHOP)
    (D / f'ft-{name}.html').write_text(h, encoding='utf-8')
    print(name)


# ───────── 공통 조각 (팬톡 화면의 클래스를 그대로 사용) ─────────
BTN_P = 'flex min-h-11 items-center justify-center rounded-full bg-foreground px-5 text-sm font-semibold text-background'
BTN_S = 'flex min-h-11 items-center justify-center rounded-full border border-line bg-surface px-5 text-sm font-semibold text-strong'
LBL = 'block text-[13px] font-semibold leading-[18px] text-strong'
CARD = 'min-w-0 space-y-3 rounded-xl border border-line bg-surface p-4'
CHIP_OK = 'inline-flex items-center whitespace-nowrap rounded-full border border-transparent bg-[hsl(var(--success)/0.1)] text-success px-2.5 py-0.5 text-xs font-medium'
CHIP_GR = 'inline-flex items-center whitespace-nowrap rounded-full border border-line bg-surface-higher text-light px-2.5 py-0.5 text-xs font-medium'


def heading(t, sub):
    return (f'<header class="mb-4 md:mb-6"><h1 class="break-keep text-[20px] font-semibold leading-7 text-strong md:text-[22px] md:leading-[30px]" id="ttl">{t}</h1></header>'
            f'<p class="mb-4 break-keep text-sm leading-5 text-light" id="sub">{sub}</p>')


def shell(step, pct, inner, bar=True):
    s = soup('f3')
    hdr = s.find('header', attrs={'data-testid': 'onboarding-shell-header'})
    for p in hdr.find_all('p'):
        p.string = step
    acts = hdr.find('div', attrs={'data-testid': 'onboarding-header-actions'})
    acts.find_all('button', recursive=False)[0].decompose()
    pb = s.find(attrs={'data-testid': 'onboarding-progress-bar'})
    if bar:
        pb.div['style'] = f'width: {pct}%;'
    else:
        pb.decompose()
    sec = s.find('section', attrs={'data-testid': 'onboarding-step-card'})
    sec['class'] = [c for c in sec.get('class', []) if c != 'onb-fade']
    sec.clear()
    sec.append(H(inner))
    for b in s.find_all(['button'], attrs={'aria-label': '최수빈'}):
        pass
    for sp in s.find_all('span'):
        if sp.get_text(strip=True) == '최':
            sp.string = '공'
    return s


def overlay(body_html):
    return (f'<div id="ovl" style="position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:999"></div>'
            f'<div id="dlg" style="position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);width:420px;background:#fff;border-radius:16px;padding:24px;z-index:1000;box-shadow:0 8px 32px rgba(0,0,0,.25)">{body_html}</div>')


# ───────── 가입 · 로그인 (실제 화면 + 블로그페이 진입 안내) ─────────
def auth(name, src):
    s = soup(src)
    head = s.find('h1').parent
    head.insert_before(H(f'<div id="ctx" style="margin-bottom:24px;border-radius:12px;background:#f5f5f5;padding:10px 12px;font-size:13px;line-height:19px;color:#262626">'
                         f'블로그페이 상점 <b>{SHOP}</b>의 팬톡 AI 연동을 진행하고 있어요.</div>'))
    btns = s.find_all('button')
    g = next(b for b in btns if '구글로 계속하기' in b.get_text())
    g['id'] = 'btnGoogle'
    form = s.find('form')
    form['id'] = 'frm'
    sub = form.find('button', attrs={'type': 'submit'})
    sub['id'] = 'btnSubmit'
    groups = form.find_all('div', class_='space-y-2', recursive=False)
    for i, gp in enumerate(groups):
        gp['id'] = f'f{i}'
    other = form.find_next_sibling('p')
    if other is not None:
        other['id'] = 'lnkOther'
    # 이메일 인증 안내 문구 등은 실제 화면 그대로 둔다
    if name == 'signup':
        sec = form.find('section')
        sec['id'] = 'terms'
    dump(s, name)


auth('login', 'login')
auth('signup', 'signup')

# ───────── 업무 설정 ─────────
GROUPS = [  # (업무 묶음, 포함하는 요청, 한도 적용)
    ('주문 취소', '주문 전체취소 · 주문 부분취소 · 주문 부분취소 철회', True),
    ('주문 정보 변경', '배송지 · 연락처 · 배송 요청사항 변경', False),
    ('교환·반품 접수', '교환 · 반품 신청', False),
    ('환불 계좌 입력', '환불 계좌 등록 · 변경', False),
    ('현금영수증', '현금영수증 발급 · 취소', False),
    ('정기결제 구독 취소', '정기결제 구독 해지', False)]
MODES = [('OFF', '사용 안함', '요청을 접수하지 않아요.'), ('REQ', '요청 접수만', '요청을 접수하고 판매자가 직접 처리해요.'), ('AUTO', '자동 처리', 'AI가 요청을 바로 처리해요.')]


def mode_card(i, name, inc, mode, lim_on):
    opts = ''
    for k, lab, desc in MODES:
        on = k == mode
        cls = 'border-primary bg-fill-lighter' if on else 'border-line bg-surface'
        d = desc
        if k == 'AUTO' and lim_on:
            d = '요청 금액이 자동 처리 한도 이하이면 AI가 바로 처리해요.'
        opts += (f'<label class="flex min-h-11 min-w-0 cursor-pointer items-start gap-2 rounded-item border px-3 py-2.5 {cls}" id="g{i}{k}">'
                 f'<input {"checked" if on else ""} class="mt-0.5 h-5 w-5 shrink-0 accent-primary" name="g{i}" type="radio" value="{k}">'
                 f'<span class="min-w-0 flex-1"><span class="block break-words text-sm font-semibold leading-5 text-strong">{lab}</span>'
                 f'<span class="block break-words text-[12px] leading-[17px] text-light">{d}</span></span></label>')
    tag = f' <span class="{CHIP_GR}" style="margin-left:6px">자동 처리 한도 적용</span>' if lim_on else ''
    return (f'<section class="{CARD}" id="grp{i}"><div class="min-w-0"><h3 class="text-sm font-semibold text-strong">{name}{tag}</h3>'
            f'<p class="mt-0.5 text-[13px] leading-[18px] text-light">{inc}</p></div><div class="grid grid-cols-3 gap-2" id="modes{i}">{opts}</div></section>')


def task_page(cfg, limit, mode, conflict=False):
    # mode: first / set / change
    show_lim = any(cfg[i] == 'AUTO' and GROUPS[i][2] for i in range(len(GROUPS)))
    any_auto = 'AUTO' in cfg
    cards = ''.join(mode_card(i, g[0], g[1], cfg[i], g[2]) for i, g in enumerate(GROUPS))
    lim_val = f'value="{limit}"' if limit else ''
    lim = (f'<section class="{CARD}" id="limit"><div class="min-w-0 space-y-1"><label class="{LBL}" for="limInput">자동 처리 한도</label>'
           f'<div class="flex items-center gap-2"><input class="h-11 w-full min-w-0 rounded-item border border-line bg-surface px-3 text-sm text-strong" id="limInput" type="text" {lim_val} placeholder="예) 50,000" {"" if show_lim else "disabled"}>'
           f'<span class="shrink-0 text-sm text-strong">원</span></div>'
           f'<p class="text-xs leading-4 text-light">{"한도를 넘는 요청은 요청 접수로 처리돼요. 상점 전체에 같은 금액이 적용돼요." if show_lim else "한도를 적용하는 업무 묶음(주문 취소)에서 자동 처리를 선택하면 입력할 수 있어요."}</p></div></section>')
    warn = ('<p class="break-keep rounded-row bg-fill-lighter px-3 py-2 text-[13px] leading-[18px] text-strong" id="warn" role="status">'
            '자동 처리를 선택한 업무는 AI가 바로 처리해요. 처리 범위와 한도를 다시 확인해 주세요.</p>') if any_auto else ''
    legend = ''.join(f'<div class="min-w-0 rounded-item border border-line bg-surface px-3 py-2"><p class="text-[13px] font-semibold leading-[18px] text-strong">{lab}</p>'
                     f'<p class="text-[12px] leading-[17px] text-light">{d}</p></div>' for _, lab, d in MODES)
    legend = f'<div class="grid grid-cols-3 gap-2" id="legend">{legend}</div>'
    if mode == 'change':
        foot = f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_S}" id="btnCancel">취소</a><a class="{BTN_P}" id="btnSave">저장</a></div>'
    else:
        foot = f'<div class="flex justify-end" id="foot"><a class="{BTN_P}" id="btnNext">다음</a></div>'
    inner = (heading('AI 업무 설정', 'AI에 맡길 업무 묶음과 묶음별 처리 방식을 선택해 주세요.')
             + f'<div class="w-full space-y-4"><div class="space-y-3" id="groups">{cards}</div>{warn}{lim}{foot}</div>')
    if mode == 'change':
        s = shell('AI 업무 설정', 0, inner, bar=False)
    else:
        s = shell('3 / 5 · 업무 설정', 60, inner)
    if conflict:
        s.body.append(H(overlay('<h4 style="margin:0 0 12px;font-size:16px;font-weight:600">설정 변경 안내</h4>'
                                '<p id="cfMsg" style="margin:0;font-size:14px;line-height:21px">최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.<br>변경된 설정을 확인한 후 다시 저장해 주세요.</p>'
                                '<div style="display:flex;justify-content:flex-end;margin-top:20px"><span id="cfOk" style="display:inline-block;padding:9px 24px;border-radius:999px;background:#262626;color:#fff;font-size:14px;font-weight:600">확인</span></div>')))
    return s


dump(task_page(['OFF'] * 6, '', 'first'), 'task-first')
dump(task_page(['AUTO', 'REQ', 'REQ', 'AUTO', 'AUTO', 'OFF'], '50,000', 'set'), 'task-set')
dump(task_page(['AUTO', 'REQ', 'REQ', 'AUTO', 'AUTO', 'OFF'], '50,000', 'change'), 'task-change')
dump(task_page(['AUTO', 'REQ', 'REQ', 'AUTO', 'AUTO', 'OFF'], '50,000', 'change', conflict=True), 'task-conflict')

# ───────── 자료 준비 ─────────
def prep_page(done):
    def li(t, st, sub=''):
        mark = {'done': f'<span class="{CHIP_OK}">완료</span>', 'run': f'<span class="{CHIP_GR}">진행 중</span>', 'wait': f'<span class="{CHIP_GR}">대기</span>'}[st]
        return (f'<li class="flex min-h-11 items-center gap-3 rounded-lg border border-border/60 px-4 {"bg-primary/5" if st == "run" else ""}">'
                f'<span class="min-w-0 flex-1 text-left text-sm font-medium break-keep">{t}{f"<span class=\"block text-xs font-normal text-light\">{sub}</span>" if sub else ""}</span>{mark}</li>')
    if done:
        items = li('쇼핑몰 정보 읽기', 'done', '페이지 24개를 읽었어요.') + li('주제별 답변 자료 만들기', 'done', '답변 자료 8개를 만들었어요.')
        note = '<p class="text-xs leading-4 text-light" id="note">만든 자료는 팬톡 지식 센터에서 확인하고 고칠 수 있어요.</p>'
        foot = f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_S}" id="btnSkip">건너뛰기</a><a class="{BTN_P}" id="btnTest">답변 테스트하기</a></div>'
        sub = '쇼핑몰 정보를 바탕으로 답변 자료를 만들었어요.'
    else:
        items = li('쇼핑몰 정보 읽기', 'run', '쇼핑몰 페이지를 읽고 있어요.') + li('주제별 답변 자료 만들기', 'wait')
        note = '<p class="text-xs leading-4 text-light" id="note">자료 준비는 자동으로 시작돼요. 건너뛰어도 연동은 계속할 수 있어요.</p>'
        foot = f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_S}" id="btnSkip">건너뛰기</a></div>'
        sub = '쇼핑몰 정보를 바탕으로 고객 문의에 필요한 답변 자료를 만들고 있어요.'
    inner = (heading('AI 답변 자료 준비', sub)
             + f'<div class="w-full space-y-4"><section class="{CARD}" id="prog"><div class="flex flex-wrap items-center gap-2 text-sm"><span class="break-all text-strong">{URL}</span>'
               f'<span class="{CHIP_OK}">연결됨</span></div><ol class="space-y-1" id="steps" aria-label="자료 준비 단계">{items}</ol></section>{note}{foot}</div>')
    return shell('4 / 5 · 자료 준비', 80, inner)


dump(prep_page(False), 'prep-run')
dump(prep_page(True), 'prep-done')

# ───────── 답변 테스트 (f1 의 채팅 위젯 사용) ─────────
def test_page(state):
    f1 = soup('f1')
    widget = f1.find('p', string=lambda x: x and '채팅 위젯으로' in x).parent
    # 위젯 정리: 시험 안내·입력창 제외
    msgs = widget.find('div', class_=lambda c: c and 'min-h-[240px]' in c)
    kids = [k for k in msgs.children if getattr(k, 'name', None)]
    greet, ask, ans, tags, why = kids[0], kids[1], kids[2], kids[3], kids[4]
    for k in kids[5:]:
        k.decompose()
    chips_row = widget.find('div', attrs={'role': 'group'})
    chips = chips_row.find_all('button', recursive=False)
    chips[0].find('span').string = '배송은 얼마나 걸리나요?'
    chips[1].find('span').string = '교환하려면 어떻게 해요?'
    chips[2].find('span').string = '환불받으려면 어떻게 해요?'
    lead = widget.find('p', string=lambda x: x and '시험해요' in x)
    if lead:
        lead.string = '추천 질문으로 시험해요'
    for blk in widget.find_all('div', class_=lambda c: c and 'bg-fill-light' in c and 'border-t' in c):
        blk.decompose()
    if state == 0:
        for k in (ask, ans, tags, why):
            k.decompose()
    elif state == 1:  # 일반 문의 — 답변 + 근거
        ask.find_all(string=True)[-1].replace_with('배송은 얼마나 걸리나요?')
        for p in ans.find_all('p'):
            p.string = '결제 완료 후 평균 2~3일 안에 출고돼요. 출고되면 송장번호를 문자로 안내해 드려요.'
        tags.decompose(); why.decompose()
    else:  # 교환·환불 — 상담원 확인 필요
        pass
    right = widget
    # 왼쪽 안내 패널
    left = (f'<div class="space-y-4" id="lft"><section class="{CARD}" id="intro"><h2 class="text-base font-semibold text-strong">고객이 되어 질문해 보세요</h2>'
            f'<p class="text-sm leading-5 text-light">오른쪽 채팅창의 추천 질문을 누르거나 직접 입력해 AI가 어떻게 답하는지 확인해 보세요. 테스트 대화는 실제 고객에게 보이지 않아요.</p></section>'
            f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_P}" id="btnApply">적용하기</a></div></div>')
    inner = (heading('AI 답변 테스트', '쇼핑몰에 적용하기 전에 AI의 답변을 미리 확인해 주세요.')
             + f'<div class="lg:grid lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start lg:gap-6" id="grid"><div>{left}</div><div id="wdg">{str(right)}</div></div>')
    return shell('5 / 5 · 답변 테스트', 100, inner)


dump(test_page(0), 'test-0')
dump(test_page(1), 'test-1')
dump(test_page(2), 'test-2')

# ───────── 연동 완료 (connect 화면 기반) ─────────
def done_page():
    c = soup('connect')
    main = c.find('main')
    main.clear()
    li = lambda t, sub: (f'<li class="flex min-h-11 items-center gap-3 rounded-lg border border-border/60 px-4"><span class="min-w-0 flex-1 text-left text-sm font-medium break-keep">{t}'
                         f'<span class="block text-xs font-normal text-light">{sub}</span></span><span class="{CHIP_OK}">완료</span></li>')
    main.append(H(f'<div class="space-y-6"><section class="space-y-2"><h1 class="text-2xl font-bold" id="ttl">팬톡 AI 연동이 완료됐어요</h1>'
                  f'<p class="text-sm text-light" id="sub">이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대해요.</p></section>'
                  f'<section class="{CARD}" id="res"><div class="flex flex-wrap items-center gap-2 text-sm"><span class="break-all font-semibold">{SHOP}</span><span class="break-all text-light">{URL}</span>'
                  f'<span class="{CHIP_OK}">연결됨</span></div>'
                  f'<ol class="space-y-1" aria-label="연동 결과">{li("업무 설정", "업무 묶음 6개의 처리 방식을 저장했어요.")}{li("자료 준비", "답변 자료 8개를 만들었어요.")}{li("답변 테스트", "쇼핑몰에 적용했어요.")}</ol></section>'
                  f'<div class="flex"><a class="{BTN_P}" id="btnBack">블로그페이로 돌아가기</a></div></div>'))
    top = c.find('span', string=lambda x: x and '현재 조직은' in x)
    dump(c, 'done')


done_page()

# ───────── 설정 > 워크스페이스 > 연동 (설정 셸 이미지 위에 본문 구성) ─────────
def link_page(on):
    if on:
        st = f'<span class="{CHIP_OK}" id="stChip">연결됨</span>'
        rows = [('연결 상점', SHOP), ('쇼핑몰 주소', URL), ('연결 일시', '2026-12-14 14:20')]
        acts = (f'<a class="{BTN_S}" id="btnTask" style="min-height:40px">AI 업무 설정</a>'
                f'<a class="{BTN_S}" id="btnOpen" style="min-height:40px">블로그페이 관리자 열기</a>')
    else:
        st = f'<span class="{CHIP_GR}" id="stChip">연결 안 됨</span>'
        rows = [('연결 상점', '-')]
        acts = ''
    kv = ''.join(f'<div class="flex gap-4 py-2 border-b border-line"><span class="w-28 shrink-0 text-[13px] font-semibold text-strong">{k}</span><span class="text-sm text-strong">{v}</span></div>' for k, v in rows)
    guide = '' if on else '<p class="text-[13px] leading-[19px] text-light" id="guide">블로그페이 관리자 &gt; 팬톡AI &gt; 연동 설정에서 [팬톡AI 연동하기]를 눌러 연동해 주세요.</p>'
    body = (f'<div id="lbody" style="position:absolute;left:24.2%;top:8.5%;right:2.4%;bottom:2%;background:#fff;padding:0 0 0 2px;font-family:inherit"><div style="zoom:1.12">'
            f'<p class="text-[13px] text-light" id="crumb">설정 &nbsp;›&nbsp; 워크스페이스 &nbsp;›&nbsp; <span class="text-strong">연동</span></p>'
            f'<h1 class="mt-3 text-[28px] font-bold leading-9 text-strong">연동</h1><p class="mt-1 text-sm text-light">외부 서비스와 연결해 고객 문의를 받아요.</p>'
            f'<section class="{CARD}" id="card" style="margin-top:20px"><div class="flex flex-wrap items-center justify-between gap-2"><div class="flex items-center gap-2"><h2 class="text-base font-semibold text-strong">블로그페이</h2>{st}</div>'
            f'<div class="flex gap-2">{acts}</div></div>{kv}{guide}</section>'
            f'<div class="mt-4 flex items-center justify-center rounded-xl border-2 border-dashed border-line text-sm text-light" style="height:150px" id="others">그 밖의 연동 항목은 현행 구성을 따릅니다</div></div></div>')
    # 설정 셸 이미지: 좌측 소메뉴의 선택 표시를 '연동'으로 옮긴다
    mask = ('<div id="selOff" style="position:absolute;left:4.7%;top:46.8%;width:18.2%;height:5.8%;background:#fff"></div>'
            '<div id="selOffTxt" style="position:absolute;left:7.8%;top:47.4%;height:4.8%;display:flex;align-items:center;font-size:15.5px;color:#262626">워크스페이스 정보</div>'
            '<div id="selOn" style="position:absolute;left:5.0%;top:62.9%;width:17.9%;height:5.0%;background:#e6e6e6;border-radius:8px;mix-blend-mode:multiply"></div>')
    page = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><link rel="stylesheet" href="3bx.css"><style>html,body{{margin:0;padding:0;background:#fff}}'
            f'#shell{{position:relative;width:100%;font-family:Pretendard,"Noto Sans KR",sans-serif}}#shell>img{{display:block;width:100%}}</style></head>'
            f'<body><div id="shell"><img src="st-ws.webp" alt="">{mask}{body}</div></body></html>')
    (D / f'ft-link-{"on" if on else "off"}.html').write_text(page, encoding='utf-8')
    print('link', on)


link_page(True)
link_page(False)
