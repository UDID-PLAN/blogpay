# 팬톡 설정 > 연동 화면 (fantalk.im/user/settings/integrations 현행 DOM 기반) + 블로그페이 연동 항목
# 현행 화면의 본문(main) 마크업·클래스를 그대로 쓰고(3bx.css), 바깥 헤더·좌측 아이콘 바만 단순 재현한다. 샘플 값만 사용.
from pathlib import Path
D = Path(__file__).parent / 'fantalk-src'
I = lambda p, c='': f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="{c}">{p}</svg>'
PATH = {
 'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 'down': '<path d="m6 9 6 6 6-6"/>', 'right': '<path d="m9 18 6-6-6-6"/>', 'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
 'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>', 'plug': '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
 'phone': '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
 'ext': '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
 'book': '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
 'gear': '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
 'puzzle': '<path d="M15.39 4.39a1 1 0 0 0 1.68-.474 2.5 2.5 0 1 1 3.014 3.015 1 1 0 0 0-.474 1.68l1.683 1.682a2.414 2.414 0 0 1 0 3.414L19.61 15.39a1 1 0 0 1-1.68-.474 2.5 2.5 0 1 0-3.014 3.015 1 1 0 0 1 .474 1.68l-1.683 1.682a2.414 2.414 0 0 1-3.414 0L8.61 19.61a1 1 0 0 0-1.68.474 2.5 2.5 0 1 1-3.014-3.015 1 1 0 0 0 .474-1.68l-1.683-1.682a2.414 2.414 0 0 1 0-3.414L4.39 8.61a1 1 0 0 1 1.68.474 2.5 2.5 0 1 0 3.014-3.015 1 1 0 0 1-.474-1.68l1.683-1.682a2.414 2.414 0 0 1 3.414 0z"/>',
}
ic = lambda n, c='': I(PATH[n], c)
BTN = 'inline-flex items-center justify-center whitespace-nowrap rounded-full text-sm font-medium transition-colors border border-line bg-transparent hover:bg-fill-ghost-hover px-5 py-2 h-11 pointer-fine:md:h-9 pointer-fine:md:px-4'
LI = 'flex min-h-11 w-full items-center gap-3 px-3 py-2 text-left text-sm'
NAV = 'flex min-h-10 min-w-0 flex-1 items-center rounded-item px-2 py-1.5 text-desk-item text-default pointer-fine:md:min-h-8'
def navitem(t, active=False, icon=None):
    ico = f'<span class="mr-2 flex size-5 shrink-0 items-center justify-center text-light [&_svg]:size-5">{ic("search","size-4")}</span>' if icon else ''
    return f'<div><div class="flex w-full min-w-0 min-h-11 md:min-h-9"><a class="{NAV}{" bg-fill-light" if active else ""}">{ico}<span class="min-w-0 flex-1 truncate text-left font-medium">{t}</span></a></div></div>'
ROW = lambda name, st, dot: (f'<li class="min-w-0"><button class="{LI} outline-none hover:bg-fill-lighter"><span class="min-w-0 flex-1 truncate font-medium text-foreground">{name}</span>'
    f'<span class="inline-flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground"><span class="h-2 w-2 shrink-0 rounded-full bg-current {dot}"></span><span>{st}</span></span>{ic("down","h-4 w-4 shrink-0 text-muted-foreground")}</button></li>')
ADD = lambda t: f'<li class="min-w-0"><button class="{LI} text-muted-foreground hover:bg-fill-lighter">{ic("plus","h-4 w-4 shrink-0")}<span class="min-w-0 flex-1 truncate">{t}</span></button></li>'
OK, OFF = 'text-success-strong', 'text-lighter'
SEC = lambda t, rows, extra='': f'<section class="min-w-0 space-y-2"><h2 class="text-base font-semibold text-foreground md:text-lg">{t}</h2><ul class="min-w-0 divide-y divide-line overflow-hidden rounded-lg border border-line">{rows}</ul>{extra}</section>'

def card(icon, name, tags, lines, box, btns, cid=''):
    tg = ''.join(f'<div class="inline-flex items-center whitespace-nowrap rounded-full border font-medium px-2.5 py-0.5 text-[10px] {c}">{t}</div>' for t, c in tags)
    ln = ''.join(f'<p class="text-sm text-muted-foreground">{l}</p>' for l in lines)
    return (f'<li class="flex flex-col justify-between gap-3 rounded-lg border border-border bg-background p-4" {cid}><div class="flex min-w-0 items-start gap-3">'
            f'<span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-border text-muted-foreground">{ic(icon,"h-4 w-4")}</span>'
            f'<div class="min-w-0 flex-1 space-y-1"><div class="flex flex-wrap items-center gap-2"><span class="min-w-0 break-words font-medium text-foreground">{name}</span>{tg}</div>{ln}</div></div>{box}'
            f'<div class="flex flex-wrap gap-2">{btns}</div></li>')
TAGP, TAGO = 'border-transparent bg-primary text-primary-foreground', 'text-default border-line'
PAYAPP = card('puzzle', '페이앱 운영센터', [('설치됨', TAGP), ('플랫폼 제공', TAGO)],
    ['<code class="block break-all font-mono text-sm text-muted-foreground">payapp-rm</code>'.replace('<p', '')] and ['조직 전체에서 쓸 수 있게 설치돼 있습니다.', '설치 26. 12. 7. 오후 1:33'],
    f'<div class="space-y-1 rounded-lg border border-border/60 bg-muted/30 p-3"><div class="flex items-center justify-between gap-3"><span class="min-w-0 break-words text-sm font-medium text-foreground">‘공구몰 고객센터’ 대메뉴에 표시</span><span class="pointer-events-none relative inline-flex h-6 w-11 shrink-0 rounded-full border-2 border-transparent bg-muted"><span class="pointer-events-none inline-block h-5 w-5 rounded-full bg-background shadow-lg ring-0 translate-x-0"></span></span></div><p class="text-sm text-muted-foreground">켜면 이 워크스페이스의 대메뉴 「연결된 시스템」에 나타나요.</p></div>',
    f'<button class="{BTN} flex-1 text-destructive sm:flex-none">해제</button><button class="{BTN} flex-1 sm:flex-none">범위 바꾸기</button><a class="inline-flex h-11 flex-1 items-center justify-center gap-1 whitespace-nowrap rounded-md px-3 text-sm font-medium text-foreground sm:flex-none">앱 정보{ic("ext","h-3.5 w-3.5")}</a>')
BLOG = card('plug', '블로그페이', [('연결됨', TAGP), ('쇼핑몰 연동', TAGO)],
    ['연결 상점 · 공구몰(sample)', 'sample.shop.blogpay.co.kr', '연결 26. 12. 15. 오후 2:20'],
    '<div class="space-y-1 rounded-lg border border-border/60 bg-muted/30 p-3" id="blogBox"><span class="min-w-0 break-words text-sm font-medium text-foreground">AI 업무 설정</span><p class="text-sm text-muted-foreground">AI가 처리할 업무와 처리 방식, 자동 처리 한도를 정해요. 저장하면 블로그페이 관리자에도 반영돼요.</p></div>',
    f'<button class="{BTN} flex-1 text-destructive sm:flex-none" id="btnUnlink">연동 해제</button><button class="{BTN} flex-1 sm:flex-none" id="btnTask">AI 업무 설정</button>'
    f'<a class="inline-flex h-11 flex-1 items-center justify-center gap-1 whitespace-nowrap rounded-md px-3 text-sm font-medium text-foreground sm:flex-none" id="btnOpen">블로그페이 관리자{ic("ext","h-3.5 w-3.5")}</a>', 'id="blogCard"')

def page(on):
    apps_btn = (f'<button class="{BTN} w-full shrink-0 sm:w-auto" id="btnBlog" style="background:#262626;color:#fff;border-color:#262626">{ic("plug","mr-1 h-4 w-4")}블로그페이 연동하기</button>' if not on else '')
    apps_btn += f'<button class="{BTN} w-full shrink-0 sm:w-auto">{ic("plus","mr-1 h-4 w-4")}앱 직접 등록</button>'
    cards = (BLOG if on else '') + PAYAPP
    apps = (f'<section class="space-y-3" id="apps"><div class="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between"><div class="min-w-0"><h2 class="text-base font-semibold text-foreground md:text-lg">연결된 앱</h2></div><div class="flex gap-2" id="appBtns">{apps_btn}</div></div>'
            f'<ul class="grid grid-cols-1 gap-3 sm:grid-cols-2">{cards}</ul></section>')
    toggle = '<label class="relative inline-flex min-h-11 items-center gap-2 text-sm text-foreground"><span>도구 사용</span><button class="relative inline-flex h-6 w-11 shrink-0 rounded-full border-2 border-transparent bg-muted"><span class="pointer-events-none inline-block h-5 w-5 rounded-full bg-background shadow-lg ring-0 translate-x-0"></span></button></label>'
    secs = (SEC('받기', ROW('웹챗 · 공구몰 고객센터', '정상', OK) + ROW('고객 연락은 호스트가', '꺼짐', OFF))
            + SEC('알리기', ADD('웹훅 붙이기') + ROW('API 알림', '켜짐', OK))
            + f'<section class="min-w-0 space-y-2"><div class="flex min-w-0 flex-wrap items-center justify-between gap-x-3 gap-y-1"><h2 class="min-w-0 text-base font-semibold text-foreground md:text-lg">부르기</h2><div class="flex min-w-0 flex-col items-end gap-1">{toggle}</div></div><ul class="min-w-0 divide-y divide-line overflow-hidden rounded-lg border border-line">{ROW("인증 정보", "없음", OFF)}{ADD("도구 붙이기")}</ul></section>'
            + SEC('열어 주기', ADD('새 키 만들기')) + SEC('서명 키', ROW('웹챗 · 공구몰 고객센터', '키 없음', OFF)) + apps)
    aside = ('<aside class="hidden w-(--secondary-nav-w) min-w-[180px] shrink-0 flex-col bg-surface-glass-higher min-[1200px]:flex"><div class="flex h-(--panel-header-h) shrink-0 items-center gap-1.5 pl-4 pr-3"><h2 class="min-w-0 flex-1 truncate text-desk-title text-strong">서비스 설정</h2></div>'
             '<div class="min-h-0 flex-1 overflow-y-auto px-1.5 pb-2.5"><nav class="flex flex-col gap-0.5"><div class="flex flex-col gap-0.5 border-b border-border pb-1.5 mb-1.5">'
             + navitem('설정 찾기', icon=True) + '</div>' + navitem('워크스페이스') + navitem('채널') + navitem('연동', True) + navitem('AI 응대')
             + '<div><button class="group flex min-h-11 w-full items-center gap-2 rounded-lg px-2 text-left hover:bg-fill-lighter"><span class="min-w-0 flex-1"><span class="block text-desk-label font-medium">고급 메뉴</span><span class="block truncate text-desk-caption text-light">브랜드</span></span>' + ic('down', 'size-4 shrink-0') + '</button></div></nav></div></aside>')
    banner = (f'<div class="mb-3 flex items-start gap-3 rounded-2xl border border-border bg-muted/40 p-3 md:items-center md:p-4"><div class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary md:mt-0">{ic("phone","h-5 w-5")}</div>'
              '<div class="flex min-w-0 flex-1 flex-col gap-2 md:flex-row md:items-center md:justify-between md:gap-3"><div class="min-w-0"><p class="text-sm font-medium text-foreground">팬톡 앱 받기</p><p class="mt-0.5 text-xs text-muted-foreground">앱에서 답변 대기 알림을 바로 받아요.</p></div>'
              '<div class="flex shrink-0 flex-wrap items-center gap-2"><a class="inline-flex items-center justify-center whitespace-nowrap rounded-full font-medium bg-fill-inverse text-inverse px-3.5 text-xs h-10 md:h-9">App Store에서 받기</a></div></div>'
              f'<button class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-muted-foreground hover:bg-muted">{ic("x","h-4 w-4")}</button></div>')
    crumb = f'<nav class="hidden md:flex items-center gap-2 text-sm mb-2"><a class="flex items-center gap-1.5 text-muted-foreground">{ic("gear","h-4 w-4")}<span class="font-medium">설정</span></a><div class="flex items-center gap-2">{ic("right","h-4 w-4 text-muted-foreground")}<a class="inline-flex min-h-10 items-center text-muted-foreground">서비스 설정</a></div><div class="flex items-center gap-2">{ic("right","h-4 w-4 text-muted-foreground")}<span class="text-foreground font-medium">연동</span></div></nav>'
    head = f'<div class="flex justify-between gap-4 flex-col sm:flex-row sm:items-center"><div class="flex items-start gap-3">{ic("plug","h-6 w-6 sm:h-8 sm:w-8 flex-shrink-0 mt-0.5 text-primary")}<div><h1 class="font-display text-xl sm:text-2xl font-bold tracking-tight leading-tight text-foreground">연동</h1></div></div></div>'
    foot = (f'<a class="inline-flex min-h-11 items-center gap-2 text-sm font-medium text-foreground hover:underline">{ic("book","h-4 w-4 shrink-0")}연동 설명서</a>'
            f'<details class="group min-w-0 rounded-lg border border-line"><summary class="flex min-h-11 cursor-pointer list-none items-center gap-2 px-3 text-sm font-medium text-foreground"><span class="min-w-0 flex-1">최근 활동</span>{ic("down","h-4 w-4 shrink-0 text-muted-foreground")}</summary></details>')
    main = (f'<main class="flex min-h-0 min-w-0 flex-1 overflow-hidden rounded-card border border-line bg-surface-high" id="mainBox"><div class="flex min-h-0 min-w-0 flex-1">{aside}'
            f'<div class="relative flex min-h-0 min-w-0 flex-1 flex-col"><div class="min-w-0 pb-8">{banner}<div class="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 pt-3 sm:pt-4 md:pt-5 pb-4 sm:pb-6">{crumb}<div class="space-y-3 sm:space-y-4">{head}<div class="min-w-0 space-y-8">{secs}</div>{foot}</div></div></div></div></div></main>')
    tabs = ''.join(f'<span class="px-4 py-2 text-sm {"rounded-full bg-fill-light font-semibold text-strong" if i == 0 else "text-light"}">{t}</span>' for i, t in enumerate(['서비스 설정', '팀·권한', '요금·사용량', '내 설정']))
    top = (f'<header style="height:56px;display:flex;align-items:center;gap:12px;padding:0 12px;position:relative" id="topbar"><div style="display:flex;align-items:center;gap:8px;border-radius:999px;background:#fff;padding:6px 14px;font-weight:600;font-size:14px">← FanTalk</div>'
           f'<div style="display:flex;align-items:center;gap:6px;border-radius:999px;background:#fff;padding:6px 14px;font-size:14px">블로그페이 연동 테스트 <span style="width:7px;height:7px;border-radius:50%;background:#ef4444;display:inline-block"></span> {ic("down","size-4")}</div>'
           f'<div style="position:absolute;left:50%;transform:translateX(-50%);display:flex;gap:4px;border-radius:999px;background:#fff;padding:4px">{tabs}</div>'
           f'<div style="margin-left:auto;display:flex;align-items:center;gap:18px;font-size:14px" class="text-light"><span>{ic("search","size-4")} 검색</span><span>팬톡헬프</span><span>🔔</span></div></header>')
    rail = ('<div id="rail" style="width:64px;flex:none;display:flex;flex-direction:column;align-items:center;padding-top:20px;gap:22px" class="text-light">'
            f'<span>←</span><span style="margin-top:auto">{ic("phone","size-5")}</span><span>?</span><span style="width:26px;height:26px;border-radius:50%;background:#ddd;font-size:12px;display:flex;align-items:center;justify-content:center">최</span><span style="padding:8px;border-radius:10px;background:#e6e6e6">{ic("gear","size-5")}</span></div>')
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><link rel="stylesheet" href="3bx.css"><style>html,body{{margin:0;padding:0}}body{{font-family:Pretendard,"Noto Sans KR","Noto Sans CJK KR",sans-serif;background:#f4f4f5;color:#262626}}'
            f'html::-webkit-scrollbar,body::-webkit-scrollbar{{display:none}}#app{{display:flex;flex-direction:column;min-height:100vh}}#row{{display:flex;flex:1;padding:0 6px 6px 0}}#row>main{{margin-left:0}}</style></head>'
            f'<body class="bg-surface"><div id="app">{top}<div id="row">{rail}{main}</div></div></body></html>')
    (D / f'ft-int-{"on" if on else "off"}.html').write_text(html, encoding='utf-8')
page(True); page(False); print('ok')
