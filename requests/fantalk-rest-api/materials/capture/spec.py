# spec.json 생성. 실행 위치: requests/fantalk-rest-api
import json, re
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":re.sub(r"</?strong>","",v)}
cp=lambda t,c: {"t":t,"copy":c}
GOTO=lambda label,state: {"t":"클릭 시 이동 → ","go":{"sheet":"bp-terms","state":state,"label":label}}

T1='팬톡 AI 연동'
P_NEW="- 연동을 켜면 구매자 문의에 팬톡 AI가 답하며, 이를 위해 주문 정보를 조회합니다.\n- 답변 생성을 위해 외부 AI 서비스에 일부 정보가 국외로 전달될 수 있습니다.\n- 연동을 끄면 조회·처리가 즉시 중단됩니다."
scr001={"id":"bp-set","tab":T1,"title":T1,"menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new","intro":["판매자가 팬톡 AI 연동을 켤 때 뜨는 동의 창입니다."],
 "devices":{"pc":{"states":[
  {"id":"consent","label":"팬톡 AI 연동 동의","image":S('a-scr002'),"marks":[dict(m,pin='right') for m in mk('a-scr002')],
   "annotations":[
    {"n":1,"title":"안내 문구","lines":[cp("안내 문구",P_NEW)]},
    {"n":2,"title":"전문 보기","lines":[GOTO("서비스 이용약관","default")]}]}]},"mobile":None},
 "annotations":[],
 "blocks":{
  "questions":[Q("내부 결정 · 화면 유지 여부","판매점 관리자 내 설정 화면 제외 방침에 <strong>이 화면</strong>이 포함되는지. 제외 시 판매자 위탁 동의 위치 재검토 필요"),Q("ISMS ① 처리 관계","블로그페이·팬톡(같은 법인) 간 이동을 내부 처리로 보고 <strong>판매자 → ㈜유디아이디 위탁</strong>으로 정리해도 되는지, 제3자 제공으로 보아야 하는지"),Q("ISMS 보조 · 관리자 비밀번호","비밀번호 없이 연결하는 방식(API)으로 <strong>전환하기 전 기간</strong>에 한해 팬톡의 관리자 비밀번호 보관을 허용할 수 있는지. 불가 시 전환 후 오픈"),Q("법무 · 재수탁자 변경","재수탁자 변경 시 <strong>재동의</strong> 또는 <strong>통지 + 해지권</strong>"),Q("팬톡 회신","호출 업체·이전 국가·연락처, AI사 계약의 <strong>학습 미사용 조항</strong>(동의 창 4항에 «AI 학습 미사용» 문구를 추가할지 결정하는 근거)")]}}

bp_terms={"id":"bp-terms","tab":"이용약관","title":"팬톡 AI 상담 연동 서비스 이용약관","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동 > 동의 창 [전문보기]","kind":"new","intro":[],
 "devices":{"pc":{"states":[
  {"id":"default","label":"서비스 이용약관","html":"pages/bp-terms.html", "css": "pages/page.css"},
  {"id":"pw","label":"관리자 비밀번호 보관 동의 (가안)","html":"pages/bp-pw.html", "css": "pages/page.css",
   "annotations":[{"n":"※","title":"관리자 비밀번호 보관 동의 [팬톡]","lines":["관리자 비밀번호 보관이 **꼭 필요한지** 확인 필요"]}]}]},"mobile":None},
 "annotations":[
  {"n":"※","note":True,"title":"팬톡 연계 구분 [ISMS]","lines":["팬톡과 블로그페이가 같은 법인이라, 현재 약관은 **팬톡과 연계·처리**하고 구매자에게는 **챗봇에서 별도 추가 동의**를 받는 구조로 작성함","이 구조가 적절한지, 같은 법인이어도 **처리위탁 또는 제3자 제공** 형태로 작성하는 것이 맞는지 확인 필요"]},
  {"n":"※","note":True,"title":"국외 이전 [ISMS]","lines":["팬톡이 해외 AI 업체로 정보를 보내므로(국외 이전), 현재 약관은 **이전 항목을 표로 공개**하고 구매자에게는 **챗봇에서 국외 이전 동의**를 받는 구조로 작성함","이 구조(**약관 표 공개 + 구매자 챗봇 동의**)로 충분한지 확인 필요",{"t":"참고 : ","go":{"sheet":"buyer-a","state":"popup","n":2,"label":"구매자 챗봇 화면"}}]},
  {"n":1,"title":"구매자 확인 [팬톡]","lines":["챗봇에서 **구매자 동의·처리 내용 확인**을 거치는 것을 전제로 약관 작성함",{"t":"참고 : ","go":{"sheet":"buyer-a","label":"구매자 챗봇 화면"}}]},
  {"n":2,"title":"이전 업체 [팬톡]","lines":["**이전 국가, 담당 연락처, 업체별 보관기간, AI 학습 미사용 여부** 확인 필요"]},
  {"n":3,"title":"관리자 비밀번호 [팬톡]","lines":["CS API 전환으로 **관리자 비밀번호를 수집하지 않는 것**으로 명시함","관리자 비밀번호 보관이 **꼭 필요한지** 확인 필요"]},
  {"n":4,"title":"구매자 입력 정보 [팬톡]","lines":["처리 목적 달성 후 **파기·마스킹**하는 것으로 작성함","변경 배송지·환불 계좌 등 구매자 입력 정보의 **저장·파기 기준** 확인 필요"]}],
 "blocks":{}}

bp_priv={"id":"bp-privacy","tab":"개인정보처리방침","title":"블로그페이 개인정보처리방침","menuPath":"블로그페이 > 하단 개인정보처리방침 (blogpay.co.kr/submenu/payapp/member.html?tab=2)","kind":"extend","intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/bp-privacy.html","css":"pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"처리 관계 [ISMS]","lines":["팬톡과 블로그페이가 같은 법인이라 재위탁 업체인 AI 모델사만 작성함","같은 법인이어도 팬톡 서비스를 위탁 또는 제3자 제공 형태로 추가 등록하는 것이 안전한지 확인 필요"]},
  {"n":2,"title":"국외 이전 [팬톡]","lines":["이전 국가, 담당 연락처, 업체별 보관기간 확인 필요"]}],
 "blocks":{}}


T3='블로그페이 상점 연결'
scr003={"id":"seller","tab":T3,"title":T3,"menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend","intro":["팬톡의 블로그페이 상점 연결 화면에 처리 범위 안내와 자격 보관 동의 문구를 추가합니다."],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"처리 범위 안내","lines":[cp("변경 문구","주문 조회와 구매자 요청 접수·처리를 합니다. 처리 범위는 블로그페이 관리자에서 동의한 약관을 따릅니다.")]},
  {"n":2,"title":"(필수) 자격 보관 동의","lines":[cp("변경 문구(v2)","(필수) 블로그페이 관리자 비밀번호를 암호화해 보관하고, 구매자 문의 응대를 위한 주문 조회에만 씁니다. 연결을 끊거나 비밀번호 없이 연결하는 방식으로 바뀌면 바로 지웁니다."),"비밀번호 없이 연결하는 방식으로 전환된 후 이 항목 삭제","{{확인 필요(팬톡 회신) : 비밀번호 없이 연결하는 방식으로의 전환 일정. 전환 전에 오픈하면 이 동의 문구 필요}}"]}],
 "blocks":{"policyHtml":"policy/fantalk.html","questions":[Q("팬톡 회신 · 연결 방식 전환 일정","비밀번호 없이 연결하는 방식으로 전환하기 <strong>전</strong> 오픈 시 자격 보관 동의 필요, <strong>후</strong> 오픈 시 항목 삭제")]}}

T8='고객 대화·본인 확인'
MP="블로그페이 판매몰 > 상점 대화 링크 > 팬톡 챗봇"
CONF_ST=lambda case: {"id":"confirm","label":"실행 전 확인","image":S(f'f-chat-{case}-confirm'),"marks":mk(f'f-chat-{case}-confirm'),
 "annotations":[{"n":1,"title":"실행 전 확인 카드","lines":["구매자가 요청한 처리(주문 취소·배송지 변경 등)는 모두 이 확인을 거침","요청 종류·주문번호, 변경 후 내용 노출","[확인 후 실행] 클릭한 건만 처리, [취소] 클릭 시 처리 안 함"]}]}
scr008a={"id":"buyer-a","tab":"체크 동의","title":T8,"menuPath":MP,"kind":"extend","intro":["구매자가 주문 관련 요청을 하면 본인 확인·동의 카드가 노출됩니다."],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"본인 확인·동의","image":S('f-chat-a-otp'),"marks":[dict(m,pin='right') if m['n']==2 else m for m in mk('f-chat-a-otp',{2:'popup'})]},
  {"id":"popup","label":"상세 고지 팝업","image":S('f-chat-a-popup'),"marks":mk('f-chat-a-popup'),
   "annotations":[
    {"n":1,"title":"1. 개인정보 수집·이용 및 주문 연계 (필수)","lines":[cp("고지 문구","• 처리 주체: 주식회사 유디아이디 (블로그페이·팬톡)\n• 목적: 주문자 본인 확인(SMS OTP), 상점 구매자 AI 주문·배송·결제 문의 응대 및 요청 주문 처리(접수·직접 처리)\n• 항목: 인증용 휴대폰 번호, 상담 대화, (3차 요청 시) 변경 수령인·주소·연락처 및 주문 연계 정보\n• 보유: 계약 종료 후 30일(백업 37일), 계약 중 [팬톡 확정 보관 기간], 분쟁 기록 3년·거래 기록 5년\n• 거부권: 동의 거부 시 AI 챗봇 주문 조회·처리 불가"),"{{수정 제안 : 처리 주체를 «[상점명] (수탁자 ㈜유디아이디(블로그페이·팬톡))» 형태로 바꿔 상점 약관·방침의 «처리자 = 상점, 수탁자 = ㈜유디아이디»와 통일}}"]},
    {"n":2,"title":"2. 개인정보 국외 이전 (필수)","lines":[cp("고지 문구","• 항목: 허용 범위 주문 정보 및 상담 내용\n• 업체·국가: [Google, OpenAI, Cohere, OpenRouter, Anthropic 중 실제 호출 업체·국가·연락처]\n• 방법·목적: 상담 요청 시 암호화 실시간 API 전송 / AI 답변 생성(학습 미사용 보장)\n• 거부 방법: 동의 거부 또는 챗봇 미이용"),"{{확인 필요(팬톡 회신) : 상점명 치환, 계약 중 보관 기간(기록별 주체·기산점), 호출 업체·이전 국가·연락처, «학습 미사용 보장» 근거(AI사 계약 조항)}}","[동의하고 닫기] 클릭 시 동의 체크 선택 후 닫기, [닫기] 클릭 시 동의 없이 닫기"]}]},
  CONF_ST('a')]}},
 "annotations":[
    {"n":1,"title":"(필수) 동의 체크","lines":[cp("동의 문구","[필수] AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. [상세 보기]"),"체크 전 [필수 동의 후 인증번호 받기] 비활성","동의 후 SMS 인증번호 발송, 인증 유효시간 24시간"]},
    {"n":2,"title":"링크 - 상세 보기","lines":["클릭 시 상세 고지 팝업 노출"],"opens":"popup"}],
 "blocks":{"policyHtml":"policy/buyer-a.html",
  "questions":[Q("팬톡 회신","동의 문구·상세 고지의 <strong>상점명 치환</strong>, 계약 중 보관 기간(기록별 주체·기산점), 호출 업체·국가·연락처, «학습 미사용 보장» 근거, 주문 관련 요청 시 카드를 노출하는 시점")]}}


shop_terms={"id":"shop-terms","tab":"이용약관","title":"상점 이용약관","menuPath":"쇼핑몰 > 하단 이용약관 (/userpage/agree_detail)","kind":"extend",
 "intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"이용약관","html":"pages/shop-terms.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[],
 "blocks":{}}
shop_priv={"id":"shop-privacy","tab":"개인정보처리방침","title":"상점 개인정보처리방침","menuPath":"쇼핑몰 > 하단 개인정보처리방침 (/userpage/agree_detail1)","kind":"extend","intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/shop-privacy.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":"※","note":True,"title":"기본 방침 반영 [ISMS]","lines":["상점이 개인정보처리자이고 ㈜유디아이디가 수탁자라, AI 상담 사용 여부와 관계없이 위탁표·국외 이전 문구를 상점 기본 방침에 넣는 것으로 작성함","AI 상담을 쓰지 않는 상점 방침에도 위탁·국외 이전 문구가 노출되는 것이 문제없는지 확인 필요","국외 이전을 상점이 자기 방침에 공개하는 것이 맞는지 확인 필요"]},
  {"n":1,"title":"국외 이전 [팬톡]","lines":["이전 국가, 담당 연락처, 업체별 보관기간 확인 필요"]}],
 "blocks":{}}
shop_chapter={"id":"ch-shop","title":"블로그페이 쇼핑몰 (구매자 약관)","icon":"book","sheets":[shop_terms,shop_priv]}

spec={"title":"팬톡 AI 연동 약관 고지","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[{"title":"개정이력","kind":"revisions","open":True},{"title":"공통 정책","kind":"html","htmlFile":"policy/ov-summary.html","open":True}]}]},
  {"id":"ch-bp","title":"블로그페이 관리자 (판매자 동의)","icon":"layout","sheets":[scr001,bp_terms]},
  {"id":"ch-bppriv","title":"블로그페이 개인정보처리방침","icon":"shield","sheets":[bp_priv]},
  shop_chapter,
  {"id":"ch-seller","title":"팬톡 상점 연결 (판매자)","icon":"link","sheets":[scr003]},
  {"id":"ch-buyer","title":"팬톡 챗봇 (구매자 상담)","icon":"phone","sheets":[scr008a],"flow":[[{"label":"본인 확인·동의","sheet":"buyer-a","state":"default","n":1},{"label":"상세 고지 팝업","sheet":"buyer-a","state":"popup"},{"label":"실행 전 확인","sheet":"buyer-a","state":"confirm","n":1}]]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
