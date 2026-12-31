#!/usr/bin/env python3
"""v1.9 : v1.8 spec 을 기반으로 계정 인증 시트 추가 · 연결/연동 설정/팬톡 연동 시트 수정. 화면 캡처와 마커 측정까지 수행한다. (레포 루트에서 실행)
먼저: (cwd=materials/admin) FT_V14=1 FT_V15=1 FT_V17=1 FT_V18=1 FT_V19=1 로 build-real-v12.py · build-fantalk-v15.py · build-auth-v19.py 실행"""
import json, os, re, subprocess, copy
from PIL import Image
import importlib.util as _u
R = 'requests/fantalk-admin-setting'; V = f'{R}/v1.9'; M = f'{R}/materials/admin'
_s = _u.spec_from_file_location('auth', f'{M}/build-auth-v19.py'); AU = _u.module_from_spec(_s); _s.loader.exec_module(AU)
def meas(html, sel, w, h):
    r = subprocess.run(['node', 'tools/capture/measure.mjs', html, json.dumps(sel), '', str(h)], capture_output=True, text=True, env={**os.environ, 'CAP_W': str(w)})
    assert r.returncode == 0, (html, r.stderr); return json.loads(r.stdout.strip().splitlines()[-1])
def bottom(html, q, w):
    m = meas(html, {'1': [q]}, w, 2000)[0]; return (m['y'] + m['h']) * 20
def shot(html, name, w, h, scroll=False):
    out = f'/tmp/v19-{name}.png'
    if os.path.exists(out): os.remove(out)
    subprocess.run(['node', 'tools/capture/shot.mjs', html, out, 'pc', str(h)], capture_output=True, env={**os.environ, 'CAP_W': str(w), **({'SHOW_SCROLLBARS': '1'} if scroll else {})})
    im = Image.open(out).convert('RGB'); assert im.size == (w, h), im.size
    im.save(f'{V}/screens/{name}.webp', 'WEBP', quality=80, method=6)
s = json.load(open(f'{R}/v1.8/spec.json', encoding='utf-8'))
s = json.loads(re.sub(r'\[\[1\.8\|(.+?)\]\]', r'\1', json.dumps(s, ensure_ascii=False)))
def strip(o):
    if isinstance(o, dict):
        if o.get('rev') == '1.8': del o['rev']
        for v in o.values(): strip(v)
    elif isinstance(o, list):
        for v in o: strip(v)
strip(s)
s['version'] = '1.9'; s['date'] = '2026-12-31'
s['revisions'].insert(0, {'version': 'v1.9', 'date': '2026-12-31', 'reason': '연동 인증 방식 변경', 'changes': [
  '블로그페이 계정 인증 : 화면 신규 추가 (블로그페이 API 사용 동의, 비밀번호 입력)',
  '블로그페이 연결 : 아이디 · 비밀번호 입력 삭제, 연동 약관 동의만 진행',
  '연동 설정 : 블로그페이 API 사용 동의 상태 · 약관 보기 추가, 연동 해제 시 함께 철회'], 'author': '최수빈', 'reviewer': '-'})
SH = {x['id']: x for c in s['chapters'] for x in c['sheets']}
A = lambda n, t, l, **k: {'n': n, 'title': t, 'lines': l, **k}
CP = lambda c: {'t': '문구', 'copy': c}
N = lambda t: f'[[1.9|{t}]]'
# ── 연동 설정
lm = {x['id']: x for x in SH['link-main']['devices']['pc']['states']}
# 블로그페이 API 사용 동의를 3번으로 추가하고 기존 3번 이후는 1씩 민다
for k in ('default', 'prep', 'done', 'off'):
    for a in lm[k]['annotations']:
        if a['n'] >= 3: a['n'] += 1
    ln = ['약관 버전·시각 노출'] + ([] if k == 'default' else ['[약관 보기] 클릭 시 약관 팝업 노출', {'t': '팝업 → ', 'go': {'sheet': 'link-main', 'state': 'api', 'label': 'API 약관 보기'}}])
    lm[k]['annotations'].insert(2, A(3, '블로그페이 API 사용 동의 - 미동의 / 동의완료', ln, rev='1.9'))
_st = SH['link-main']['devices']['pc']['states']
lm['api'] = {'id': 'api', 'label': 'API 약관 보기', 'image': 'screens/c-link-api.webp', 'rev': '1.9', 'marks': [], 'annotations': [A(1, '약관 본문', ['약관 내용은 별도 정리']), A(2, '버튼 - 닫기', [])]}
_st.insert(next(i for i, x in enumerate(_st) if x['id'] == 'terms'), lm['api'])
LINK = {1: ['#uState'], 3: ['#aState', '#aRec', '#btnApi'], 4: ['#cState', '#cRec', '#btnTerms'], 5: ['#btnAgent'], 6: ['#cAllow'], 7: ['#cHist']}
for sid, f, extra in [('default', 'c-link-before', {2: ['#btnLink'], 3: ['#aState'], 4: ['#cState']}), ('prep', 'c-link-prep', {2: ['#btnLink']}), ('done', 'c-link-done', {2: ['#btnUnlink'], 8: ['#btnOff']}), ('off', 'c-link-off', {2: ['#btnUnlink'], 8: ['#btnOn']}),
                      ('api', 'c-link-api', None), ('terms', 'c-link-terms', None), ('revoke', 'c-link-revoke', None)]:
    html = f'{M}/real/{f}.html'; h = max(1270, round(bottom(html, '#cHist', 1920)) + 92)
    shot(html, f, 1920, h, scroll=(sid in ('api', 'terms')))
    if extra is not None:
        lm[sid]['marks'] = meas(html, {**LINK, **extra}, 1920, h)
    elif sid in ('api', 'terms'): lm[sid]['marks'] = meas(html, {1: ['#tbox'], 2: ['#tCloseBtn']}, 1920, h)
_r = f'{M}/real/c-link-revoke.html'; lm['revoke']['marks'] = meas(_r, {1: ['#nMsg'], 2: ['#mCancel'], 3: ['#mOk']}, 1920, max(1270, round(bottom(_r, '#cHist', 1920)) + 92))
html = f'{M}/real/c-link-revoked.html'; h = round(bottom(html, '#cHist', 1920)) + 92; shot(html, 'c-link-revoked', 1920, h)
for a in lm['default']['annotations']:
    for c in a.get('cases', []):
        if c.get('image', '').endswith('revoked.webp'): c['marks'] = meas(html, {1: ['#uState']}, 1920, h)
GO = {'t': '새 탭 → ', 'go': {'sheet': 'bp-auth', 'state': 'default', 'label': '블로그페이 계정 인증'}}
for sid in ('default', 'prep', 'done', 'off'):
    for a in lm[sid]['annotations']:
        if a['title'] == '연동 변경 이력': a['lines'][0] = '연동 상태 · ' + N('블로그페이 API 사용 동의') + ' · 약관 동의 · AI 업무 설정 변경을 최신순으로 기록'
        if a['title'].startswith('버튼 - 연동하기'):
            if sid == 'default': a['lines'] = [N('클릭 시 블로그페이 계정 인증 화면을 새 탭으로 노출'), GO]
            if sid == 'prep': a['lines'] = [N('클릭 시 팬톡에서 남은 연동 설정을 새 탭으로 이어서 진행 (계정 인증 · 약관 동의 생략)')]
for k in ('default', 'prep', 'done', 'off'): lm[k]['rev'] = '1.9'
# ── 계정 인증 (신규)
W = 1100; Ah = lambda n: round(bottom(f'{M}/real/{n}.html', '.loginBox', W)) + 68
SEL = {1: ['#hd'], 2: ['#api'], 3: ['#ck'], 4: ['#inId'], 5: ['#inPw'], 6: ['#pwNote'], 7: ['#btnOk'], 8: ['#btnCancel']}
hs = {n: Ah(n) for n in ('bp-auth', 'bp-auth-login', 'bp-auth-err')}; hs['bp-auth-done'] = Ah('bp-auth-done')
for n, h in hs.items(): shot(f'{M}/real/{n}.html', n, W, h, scroll=True)
mk = lambda n, sel: meas(f'{M}/real/{n}.html', sel, W, hs[n])
auth = {'id': 'bp-auth', 'tab': '계정 인증', 'icon': 'user-plus', 'title': '블로그페이 계정 인증', 'menuPath': '블로그페이 > 계정 인증 (새 탭 · GNB와 LNB가 없는 단독 페이지)', 'kind': 'new', 'rev': '1.9',
  'intro': ['팬톡 AI 연동을 위해 블로그페이 API 사용에 동의하고 비밀번호로 계정을 확인하는 화면. 블로그페이와 팬톡 어느 쪽에서 시작해도 같은 화면으로 진입'],
  'devices': {'pc': {'states': [
    {'id': 'default', 'label': '입력', 'image': 'screens/bp-auth.webp', 'marks': mk('bp-auth', SEL), 'annotations': [
      A(1, '제목 · 안내 문구', [CP('블로그페이 계정 인증\n팬톡 AI를 연동할 블로그페이 계정을 확인해 주세요.')]),
      A(2, '블로그페이 API 사용 권한 안내', ['약관 내용은 별도 정리']),
      A(3, '체크박스 - 블로그페이 API 사용 동의', ['블로그페이 API 토큰(/Api/getToken) 발급에 필요한 필수 동의', '팬톡 연결 화면의 연동 약관 동의와 별도로 받음', CP('[필수] 쇼핑몰 정보 이용 권한(블로그페이 API) 부여에 동의합니다.')]),
      A(4, '아이디', ['블로그페이에 로그인된 상태면 로그인한 아이디를 노출하고 수정 불가', '로그인되어 있지 않으면 직접 입력'], cases=[{'label': '로그인 상태'}, {'label': '로그인 안 됨', 'image': 'screens/bp-auth-login.webp', 'marks': mk('bp-auth-login', {4: ['#inId']})}]),
      A(5, '비밀번호', ['로그인 상태여도 비밀번호를 입력해야 인증 가능', '인증에 실패하면 입력란 아래에 오류 안내를 노출하고 다시 입력'], cases=[{'label': '기본'}, {'label': '인증 실패', 'image': 'screens/bp-auth-err.webp', 'marks': mk('bp-auth-err', {5: ['#inPw', '#err']})}]),
      A(6, '비밀번호 처리 안내', [CP('입력한 비밀번호는 팬톡 연동을 위한 인증에만 사용되며 저장되지 않습니다.')]),
      A(7, '버튼 - 동의하고 인증하기', ['아이디 · 비밀번호 입력과 필수 동의 시 활성', '클릭 시 계정을 확인하고, 성공하면 블로그페이 API 토큰(/Api/getToken)을 발급해 팬톡에 전달', '비밀번호는 팬톡에 전달하지 않음', {'t': '인증 성공 → ', 'go': {'sheet': 'bp-auth', 'state': 'done', 'label': '인증 완료'}}]),
      A(8, '버튼 - 취소', ['클릭 시 아무것도 저장하지 않고 탭을 닫음'])]},
    {'id': 'done', 'label': '인증 완료', 'image': 'screens/bp-auth-done.webp', 'marks': mk('bp-auth-done', {1: ['#hd'], 2: ['#btnGo']}), 'annotations': [
      A(1, '완료 안내 문구', ['안내 노출 후 같은 탭에서 팬톡 에이전트로 자동 이동', CP('블로그페이 계정 인증이 완료되었습니다\n팬톡에서 약관 동의와 AI 설정을 이어서 진행해 주세요.')]),
      A(2, '버튼 - 팬톡으로 이동', ['자동으로 이동하지 않을 때 클릭하면 팬톡 에이전트로 이동', '팬톡에 로그인되어 있지 않으면 기존 팬톡 로그인 · 가입 후 이어서 진행', {'t': '이동 화면 → ', 'go': {'sheet': 'ag-conn', 'state': 'default', 'label': '블로그페이 연결'}}])]}]}, 'mobile': None},
  'annotations': [], 'blocks': {'policyHtml': 'policy/bp-auth.html', 'flow': None, 'questions': [
    {'k': '인증 실패 횟수', 'v': '블로그페이 로그인의 **실패 제한 횟수**와, 이 화면에서 횟수를 초과하면 **로그인된 관리자도 로그아웃되는지** 개발 확인 필요'}]}}
# ── 팬톡 연결
Cn = f'{M}/fantalk-src/ft-conn.html'; ch = round(bottom(Cn, '#btnOk', 1568)) + 61; shot(Cn, 'ft-conn', 1568, ch)
ac = SH['ag-conn']; st = ac['devices']['pc']['states'][0]; an = {a['title']: a for a in st['annotations']}
ac['intro'] = ['계정 인증을 마친 뒤 연결할 쇼핑몰을 확인하고 연동 약관에 동의하는 화면. 블로그페이에서 시작해도 팬톡에서 시작해도 같은 흐름']
st['label'] = '약관 동의'; st['rev'] = '1.9'
st['marks'] = meas(Cn, {1: ['#ttl', '#sub'], 2: ['#shop'], 3: ['#agree'], 4: ['#btnCancel'], 5: ['#btnOk']}, 1568, ch)
ok = an['버튼 - 동의하고 연동하기']
st['annotations'] = [
  A(1, '제목 · 안내 문구', [CP('블로그페이 연결\n쇼핑몰을 확인하고 약관에 동의해 주세요. 연결하면 쇼핑몰의 고객 문의를 팬톡 AI가 응대해요.')], rev='1.9'),
  A(2, '연결할 쇼핑몰', [N('계정 인증을 마친 쇼핑몰의 이름과 주소를 노출')]),
  {**an['체크박스 - 동의'], 'n': 3},
  A(4, '버튼 - 취소', [N('클릭 시 연동을 중단하고 탭을 닫음. 동의 전 이탈과 같게 처리')]),
  {**ok, 'n': 5, 'lines': [N('필수 약관 동의 시 활성'), N('클릭 시 연동하고, 동의 이력을 블로그페이에 전달')] + ok['lines'][2:]}]
# ── 팬톡 연동
for x in SH['ft-link']['devices']['pc']['states']:
    if x['id'] == 'off':
        x['rev'] = '1.9'
        L = x['annotations'][0]['lines']; L[0] = N('클릭 시 블로그페이 계정 인증 화면을 새 탭으로 노출')
        for i, l in enumerate(L):
            if isinstance(l, dict): L[i] = GO
# ── 시트 추가 · 사용자 흐름
ad = next(c for c in s['chapters'] if c['id'] == 'ch-admin')
auth['blocks']['flow'] = copy.deepcopy(SH['link-main']['blocks']['flow'])
ad['sheets'].insert(1, auth)
S_AUTH = {'label': '블로그페이 API 사용 동의, 비밀번호 입력 후 [동의하고 인증하기] 클릭', 'sheet': 'bp-auth', 'state': 'default', 'n': 7}
S_DONE = {'label': '인증 완료 후 팬톡 에이전트로 자동 이동 (로그인되어 있지 않으면 기존 팬톡 로그인 · 가입)', 'sheet': 'bp-auth', 'state': 'done', 'n': 2}
S_CONN = {'label': '필수 약관 동의 후 [동의하고 연동하기] 클릭', 'sheet': 'ag-conn', 'state': 'default', 'n': 5}
cnt = 0
for c in s['chapters']:
    for sh in c['sheets']:
        for f in (sh.get('blocks', {}).get('flow') or []):
            out = []
            for p in f['steps']:
                if p['sheet'] == 'ag-conn': out += [dict(S_AUTH), dict(S_DONE), dict(S_CONN)]; cnt += 1; continue
                p = dict(p)
                if p['label'].startswith('[팬톡AI 연동하기] 클릭'): p['label'] = '[팬톡AI 연동하기] 클릭 (계정 인증 화면이 새 탭으로 열림)'
                if p['label'].startswith('블로그페이 [연결하기] 클릭'): p['label'] = '블로그페이 [연결하기] 클릭 (계정 인증 화면이 새 탭으로 열림)'
                out.append(p)
            f['steps'] = out
def shift(o):
    if isinstance(o, dict):
        if o.get('sheet') == 'link-main' and o.get('state') in ('default', 'prep', 'done', 'off') and o.get('n', 0) >= 3: o['n'] += 1
        for v in o.values(): shift(v)
    elif isinstance(o, list):
        for v in o: shift(v)
shift(s)
print('흐름 수정', cnt)
json.dump(s, open(f'{V}/spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
