# spec.json 생성. 실행 위치: requests/fantalk-rest-api
import json
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":v}
cp=lambda t,c: {"t":t,"copy":c}
TERMS={"t":"약관 전문","go":{"sheet":"terms","label":"약관 전문 보기"}}

T1='팬톡AI 연동 설정(SCR-001)'
scr001={"id":"scr001","tab":T1,"title":T1,"menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new","intro":[],
 "devices":{"pc":{"states":[
  {"id":"default","label":"팬톡 AI 연동","image":S('a-scr001'),"marks":mk('a-scr001',{2:'alert-withdraw'})},
  {"id":"consent","label":"팬톡 AI 연동 동의(SCR-002)","image":S('a-scr002'),"marks":mk('a-scr002'),
   "annotations":[
    {"n":1,"title":"약관 요약","lines":["약관 주요 내용 6줄 요약","{{확인 필요 : «광고·분석·AI 학습에 쓰지 않습니다» 보장 근거(팬톡 AI사 계약의 학습 미사용 조항)}}"]},
    {"n":2,"title":"개인정보 처리업무 위탁 안내","lines":[cp("안내 문구","구매자 개인정보의 처리자는 판매자(상점)이며, 연동을 사용하면 아래 업무를 ㈜유디아이디(팬톡)에 맡기게 됩니다."),"수탁자 ㈜유디아이디(팬톡), 재수탁자 AI 5개사(국외 이전)","{{확인 필요 : 블로그페이·팬톡(같은 법인) 간 이동을 내부 처리로 보고 판매자 → ㈜유디아이디 위탁으로 정리해도 되는지}}","{{확인 필요 : 이전 국가 팬톡 회신}}"]},
    {"n":3,"title":"(필수) 이용약관 및 위탁 동의","lines":[cp("동의 문구","(필수) 팬톡 AI 상담 연동 서비스 이용약관 및 개인정보 처리업무 위탁(재위탁·국외 이전 포함)에 동의합니다."),"[전문보기] 클릭 시 약관 전문 노출",TERMS,"{{확인 필요 : 재수탁자 변경 시 통지 + 해지권으로 위탁자 동의 요건을 충족하는지}}"]},
    {"n":4,"title":"(필수) 관리자 비밀번호 보관 동의","lines":[cp("동의 문구","(필수) 블로그페이 관리자 비밀번호를 팬톡이 암호화해 보관하는 데 동의합니다. (CS API 연동 전까지)"),"팬톡이 관리자 비밀번호를 보관하는 연결 방식을 쓰는 동안만 노출. CS API 연동 전환 후 삭제","{{확인 필요 : 팬톡의 블로그페이 관리자 비밀번호 보관이 ISMS 인증·권한관리 통제상 허용되는지}}"]},
    {"n":5,"title":"약관 판본","lines":["동의 기록에 판본 저장. 약관 본문 변경 시 판본 상향 후 재동의"]}]},
  {"id":"alert-withdraw","label":"동의 철회 알림","image":S('a-scr001-alert'),"marks":mk('a-scr001-alert'),
   "annotations":[{"n":1,"title":"알림 - 동의 철회","lines":[cp("알림 문구","약관 동의를 철회하면 팬톡 AI 연동이 함께 꺼지고, 팬톡의 주문 조회와 처리 요청이 바로 중단됩니다.\n철회하시겠습니까?")]},{"n":2,"title":"버튼 - 동의 철회","lines":["알림이 뜨는 버튼"]}]}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"약관 동의","lines":["동의 여부, 약관 판본, 동의 시각, 동의한 관리자(마스킹) 노출","[동의 내용 보기] 클릭 시 동의한 판본의 약관 전문 노출",TERMS]},
  {"n":2,"title":"버튼 - 동의 철회","lines":["확인 알림 후 약관 동의와 연동을 함께 끔"],"opens":"alert-withdraw"}],
 "blocks":{"policyHtml":"policy/admin.html",
  "questions":[Q("화면 유지 여부","판매점 관리자 내 설정 화면 제외(사장님 오더)에 <strong>이 화면</strong>이 포함되는지. 제외 시 판매자 위탁 동의 위치 재검토 필요"),
               Q("위탁 구조","블로그페이·팬톡(같은 법인) 간 이동을 내부 처리로 보고 <strong>판매자 → ㈜유디아이디 위탁</strong>으로 정리해도 되는지"),
               Q("재위탁 변경","재수탁자 변경 시 <strong>재동의</strong> 또는 <strong>통지 + 해지권</strong>"),
               Q("관리자 비밀번호","팬톡의 관리자 비밀번호 보관 허용 여부. 불가 시 <strong>CS API 전환 후 오픈</strong>")]}}

terms_doc={"id":"terms","type":"document","title":"팬톡 AI 상담 연동 서비스 이용약관","sections":[{"title":"팬톡 AI 상담 연동 서비스 이용약관","kind":"html","htmlFile":"policy/terms-full.html","open":True,"plain":True}]}

T3='블로그페이 상점 연결(SCR-003)'
scr003={"id":"scr003","tab":T3,"title":T3,"menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"처리 범위 안내","lines":[cp("변경 문구","주문 조회와 구매자 요청 접수·처리를 합니다. 처리 범위는 블로그페이 관리자에서 동의한 약관을 따릅니다.")]},
  {"n":2,"title":"(필수) 자격 보관 동의","lines":[cp("변경 문구(v2)","(필수) 블로그페이 관리자 비밀번호를 암호화해 보관하고, 구매자 문의 응대를 위한 주문 조회에만 씁니다. 연결을 끊거나 블로그페이 CS API 연동으로 바뀌면 바로 지웁니다."),"CS API 연동 전환 후 항목 삭제","{{확인 필요 : 팬톡 CS API 전환 일정(전환 전 오픈 시 v2 동의 필요)}}"]}],
 "blocks":{"policyHtml":"policy/fantalk.html","questions":[Q("CS API 전환 일정","전환 <strong>전</strong> 오픈 시 자격 보관 동의 v2 필요, <strong>후</strong> 오픈 시 항목 삭제")]}}

T8='고객 대화·본인 확인(SCR-008)'
scr008={"id":"scr008","tab":T8,"title":T8,"menuPath":"구매자 > 상점 대화 링크 > 팬톡 웹챗","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"고객 대화","image":S('f-scr008'),"marks":mk('f-scr008',{2:'notice'})},
  {"id":"notice","label":"AI 상담 안내","image":S('f-scr008-notice'),"marks":mk('f-scr008-notice'),
   "annotations":[
    {"n":1,"title":"처리하는 자","lines":["개인정보처리자 = 상점(상점명 치환), 수탁자 = ㈜유디아이디(팬톡)"]},
    {"n":2,"title":"처리 목적·항목","lines":["상점 개인정보처리방침 제1조 «AI 상담» 행과 동일"]},
    {"n":3,"title":"국외 이전","lines":["이전받는 자·국가·시기·방법·보유기간·이전 항목 공개","{{확인 필요 : 국가·연락처·보유기간 팬톡 회신}}"]},
    {"n":4,"title":"국외 이전 거부 방법","lines":[cp("안내 문구","AI 상담 대신 [상담원 연결] 또는 상점 1:1 문의를 이용해 주세요. 이 경우 AI 답변은 제공되지 않아요.")]},
    {"n":5,"title":"AI 학습·보관","lines":["{{확인 필요 : 상담 기록 보관 기간 팬톡 회신}}"]},
    {"n":6,"title":"AI 답변 오류 신고","lines":["답변 하단 [👎] 또는 [상담원 연결]"]}]}]}},
 "annotations":[
  {"n":1,"title":"하단 고지","lines":[cp("고지 문구","이 상담은 [상점명]이 ㈜유디아이디(팬톡)에 맡겨 AI가 답변하며, 답변을 만들기 위해 일부 주문 정보가 국외 AI 업체에 전달됩니다. 이용약관 · 개인정보처리방침 · AI 상담 안내"),
   {"t":"이용약관 → 상점 이용약관","go":{"sheet":"shop-terms","label":"상점 이용약관"}},{"t":"개인정보처리방침 → 상점 개인정보처리방침","go":{"sheet":"shop-privacy","label":"상점 개인정보처리방침"}},
   "{{확인 필요 : 구매자 체크 동의 없이 고지로 처리 가능한지(위탁·계약 이행 목적 국외 이전)}}"]},
  {"n":2,"title":"링크 - AI 상담 안내","lines":["클릭 시 AI 상담 개인정보 처리 안내 팝업"],"opens":"notice"}],
 "blocks":{"policyHtml":"policy/buyer.html",
  "questions":[Q("구매자 고지 방식","체크 동의 없이 <strong>고지</strong>로 처리 가능한지. 국외 이전에 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로 적용 가능 여부"),
               Q("팬톡 확인","고지 문구 <strong>상점명 치환</strong>, 하단 링크를 <strong>상점 약관·방침</strong>으로 변경 가능 여부")]}}

shop_terms={"id":"shop-terms","type":"document","title":"상점 이용약관","sections":[{"title":"반영 기준","kind":"html","htmlFile":"policy/shop-terms-rule.html","open":True},{"title":"추가 조항","kind":"html","htmlFile":"policy/shop-terms.html","open":True}]}
shop_priv={"id":"shop-privacy","type":"document","title":"상점 개인정보처리방침","sections":[{"title":"반영 기준","kind":"html","htmlFile":"policy/shop-privacy-rule.html","open":True},{"title":"추가 문구","kind":"html","htmlFile":"policy/shop-privacy.html","open":True}]}

spec={"title":"팬톡 AI 연동 약관 고지","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[{"title":"개정이력","kind":"revisions","open":True},{"title":"개요","kind":"html","htmlFile":"policy/ov-summary.html","open":True}]}]},
  {"id":"ch-scr001","title":T1,"icon":"layout","sheets":[scr001]},
  {"id":"ch-terms","title":"팬톡 AI 상담 연동 서비스 이용약관","icon":"book","sheets":[terms_doc]},
  {"id":"ch-scr003","title":T3,"icon":"link","sheets":[scr003]},
  {"id":"ch-scr008","title":T8,"icon":"phone","sheets":[scr008]},
  {"id":"ch-shop-terms","title":"상점 이용약관","icon":"book","sheets":[shop_terms]},
  {"id":"ch-shop-privacy","title":"상점 개인정보처리방침","icon":"shield","sheets":[shop_priv]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
