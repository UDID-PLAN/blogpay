# spec.json 생성. 실행 위치: requests/fantalk-rest-api
import json, re
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":re.sub(r"</?strong>","",v)}
cp=lambda t,c: {"t":t,"copy":c}
GOTO=lambda label,state: {"t":"클릭 시 이동 → ","go":{"sheet":"bp-terms","state":state,"label":label}}

T1='팬톡 AI 연동'
P9="이 서비스는 ㈜유디아이디(블로그페이·팬톡)에 처리를 맡기며, 답변을 만들기 위해 Google LLC, OpenAI, Cohere, OpenRouter, Anthropic 등 외부 AI 업체에 일부 정보가 국외로 전달될 수 있습니다. 자세한 내용은 아래 [전문 보기]에서 확인할 수 있습니다."
scr001={"id":"bp-set","tab":T1,"title":T1,"menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new","intro":[],
 "devices":{"pc":{"states":[
  {"id":"default","label":"팬톡 AI 연동","image":S('a-scr001'),"marks":[dict(m,pin='right') for m in mk('a-scr001',{1:'consent'})]},
  {"id":"consent","label":"팬톡 AI 연동 동의","image":S('a-scr002'),"marks":[dict(m,pin='right') for m in mk('a-scr002')],
   "annotations":[
    {"n":1,"title":"9항 위탁·제3자 제공 고지 문구 자리 - 수정 제안","lines":["현행 : «위탁·제3자 제공 고지 문구 자리»(문구 미작성)",cp("제안 문구",P9),"{{수정 제안 : 위탁(㈜유디아이디)과 재위탁·국외 이전(AI 업체)을 이 항목에 고지}}","{{확인 필요 : 호출 업체·이전 국가·연락처 팬톡 회신}}"]},
    {"n":2,"title":"(필수) 정보 공유 동의 문구 - 수정 제안","lines":["현행 : (필수) 팬톡 AI 연동을 위한 정보 공유에 동의합니다.",cp("제안 문구","(필수) 이용약관 및 개인정보 처리 위탁(국외 이전 포함)에 동의합니다."),"{{수정 제안 : 법적 구조(판매자 → ㈜유디아이디 위탁)에 맞춰 «정보 공유» 표현 정리}}","{{확인 필요 : 위탁·국외 이전 표현 법무 검토}}"]},
    {"n":3,"title":"전문 보기 (정보 공유 동의)","lines":[GOTO("서비스 이용약관","default")]},
    {"n":4,"title":"전문 보기 (관리자 비밀번호 보관 동의)","lines":[GOTO("관리자 비밀번호 보관 동의","pw")]}]}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"팬톡 AI 연동 사용","lines":["약관 미동의 상태에서 [사용함] 선택 시 팬톡 AI 연동 동의 팝업 노출"],"opens":"consent"},
  {"n":2,"title":"버튼 - 동의 내용 보기","lines":[GOTO("동의한 판본의 서비스 이용약관","default")]}],
 "blocks":{"policyHtml":"policy/admin.html",
  "questions":[Q("화면 유지 여부","판매점 관리자 내 설정 화면 제외(사장님 오더)에 <strong>이 화면</strong>이 포함되는지. 제외 시 판매자 위탁 동의 위치 재검토 필요"),
               Q("위탁 구조","블로그페이·팬톡(같은 법인) 간 이동을 내부 처리로 보고 <strong>판매자 → ㈜유디아이디 위탁</strong>으로 정리해도 되는지"),
               Q("재위탁 변경","재수탁자 변경 시 <strong>재동의</strong> 또는 <strong>통지 + 해지권</strong>"),
               Q("관리자 비밀번호","팬톡의 관리자 비밀번호 보관 허용 여부. 불가 시 <strong>CS API 전환 후 오픈</strong>"),
               Q("AI 학습 미사용 고지","동의 창 4항은 «광고·분석에 쓰지 않습니다»까지만 있음. <strong>AI 학습 미사용</strong> 문구 추가 여부는 팬톡 AI사 계약의 학습 미사용 조항 확인 후 결정")]}}

bp_terms={"id":"bp-terms","tab":"이용약관","title":"팬톡 AI 상담 연동 서비스 이용약관","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동 > 동의 창 [전문보기]","kind":"new","intro":[],
 "devices":{"pc":{"states":[
  {"id":"default","label":"서비스 이용약관","html":"pages/bp-terms.html", "css": "pages/page.css"},
  {"id":"pw","label":"관리자 비밀번호 보관 동의","html":"pages/bp-pw.html", "css": "pages/page.css",
   "annotations":[{"n":1,"title":"제1조 보관 및 이용","lines":["동의 창 (필수) 관리자 비밀번호 보관 동의의 [전문보기] 대상","팬톡 연결 화면 자격 보관 동의와 같은 내용","{{확인 필요 : 팬톡의 블로그페이 관리자 비밀번호 보관이 ISMS 인증·권한관리 통제상 허용되는지}}"]}]}]},"mobile":None},
 "annotations":[{"n": 1, "title": "제3조 [서비스의 내용]", "lines": ["{{확인 필요 : 직접 처리 범위 - 처리 종류를 판매자가 기능별로 허용할지, 회사가 일괄로 정할지 미정. 제3항은 어느 쪽이든 유지되는 문구}}"]}, {"n": 2, "title": "제5조 [개인정보 처리업무의 위탁]", "lines": ["{{확인 필요 : 위탁 구조 - 같은 법인(블로그페이·팬톡) 간 이동을 내부 처리로 보고 판매자 → ㈜유디아이디 위탁으로 정리해도 되는지}}", "{{확인 필요 : 목적 외 이용 금지(제2항) - 팬톡이 자체 목적(서비스 개선·학습)으로 쓰면 제3자 제공이 됨}}", "{{확인 필요 : 3차 처리 정보(제1항 ③) - 처리 항목 팬톡 회신 필요}}"]}, {"n": 3, "title": "제6조 [재위탁 및 국외 이전]", "lines": ["{{확인 필요 : 재위탁 동의 - 재수탁자 변경 시 통지 + 해지권으로 위탁자 동의 요건을 충족하는지, 재동의가 필요한지}}", "{{확인 필요 : 팬톡 회신 - 사별 이전 국가·연락처, 학습 미사용 계약 여부}}"]}, {"n": 4, "title": "제7조 [구매자 본인 확인 및 처리 조건]", "lines": ["{{확인 필요 : 자동화된 결정(제3항) - 처리 불가 시 사람 연결 경로를 두는 것으로 개인정보 보호법 제37조의2 대상에서 벗어나는지}}"]}, {"n": 5, "title": "제8조 [연동 인증 정보의 관리]", "lines": ["{{확인 필요 : 관리자 비밀번호 보관 - 팬톡이 블로그페이 관리자 비밀번호를 보관하는 것이 ISMS 인증·권한관리 통제상 허용되는지. 불가하면 CS API 전환 후 오픈하고 단서 삭제}}"]}, {"n": 6, "title": "제9조 [개인정보의 보유 및 파기]", "lines": ["{{확인 필요 : 보관 기간 - 팬톡 회신 필요(현행 팬톡 방침 : 웹챗 기록 계약 종료 후 30일, 백업 37일)}}", "{{확인 필요 : 분쟁 기록 3년 - 전자상거래법상 판매자 보존 의무와의 관계, 상담 기록 다운로드 제공 가능 여부}}"]}, {"n": 7, "title": "제10조 [회원의 의무]", "lines": ["{{확인 필요 : 상점 약관·방침 개정(제1항) - 판매자 명의 문서에 블로그페이가 기본 문구를 일괄 추가해도 되는지, 7일 전 공지 주체}}"]}, {"n": 8, "title": "제11조 [손해배상]", "lines": ["{{확인 필요 : 책임 범위 - 수탁자 위반 시 위탁자(판매자)가 구매자에게 책임지는 구조에서 회사·판매자 간 배상 문구가 적정한지 (고의·중과실 면책 불가)}}"]}, {"n": 9, "title": "제14조 [약관 외 준칙]", "lines": ["{{확인 필요 : 약관 체계 - 블로그페이 쇼핑몰 서비스 전반 약관이 공개되어 있지 않아 독립 약관으로 작성. 판매자↔㈜유디아이디 기존 위탁 근거 문서가 있으면 그 부속 약관으로 둘지}}"]}],
 "blocks":{"policyHtml":"policy/admin.html","questions":[Q("약관 체계","블로그페이 쇼핑몰 서비스 전반 약관이 공개되어 있지 않아 독립 약관으로 작성. 판매자↔㈜유디아이디 기존 위탁 근거 문서가 있으면 그 부속 약관으로 둘지"),Q("시행일","약관 시행일 [ ]")]}}

T3='블로그페이 상점 연결'
scr003={"id":"seller","tab":T3,"title":T3,"menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"처리 범위 안내 - 수정 제안","lines":["현행 : 주문 조회만 합니다. 결제·환불·취소는 하지 않습니다.",cp("제안 문구","주문 조회와 구매자 요청 접수·처리를 합니다. 처리 범위는 블로그페이 관리자에서 동의한 약관을 따릅니다.")]},
  {"n":2,"title":"(필수) 자격 보관 동의 - 수정 제안","lines":["현행 : (필수) 비밀번호를 암호화해 보관하고, 고객 문의에 답할 때 주문 조회에만 씁니다. 언제든 연결을 끊으면 지웁니다.",cp("제안 문구(v2)","(필수) 블로그페이 관리자 비밀번호를 암호화해 보관하고, 구매자 문의 응대를 위한 주문 조회에만 씁니다. 연결을 끊거나 블로그페이 CS API 연동으로 바뀌면 바로 지웁니다."),"CS API 연동 전환 후 항목 삭제","{{확인 필요 : 팬톡 CS API 전환 일정(전환 전 오픈 시 v2 동의 필요)}}"]}],
 "blocks":{"policyHtml":"policy/fantalk.html","questions":[Q("CS API 전환 일정","전환 <strong>전</strong> 오픈 시 자격 보관 동의 v2 필요, <strong>후</strong> 오픈 시 항목 삭제")]}}

T8='고객 대화·본인 확인'
scr008a={"id":"buyer-a","tab":"케이스 A. 체크 동의","title":T8+" (케이스 A. 체크 동의)","menuPath":"구매자 > 상점 대화 링크 > 팬톡 웹챗","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"현행 화면","image":S('f-scr008-a'),"marks":[dict(m,pin='right') for m in mk('f-scr008-a',{1:'otp'})]},
  {"id":"otp","label":"제안: 본인 확인·동의","image":S('f-chat-otp'),"marks":[dict(m,pin='right') if m['n']==2 else m for m in mk('f-chat-otp',{2:'popup'})],
   "annotations":[
    {"n":1,"title":"(필수) 동의 체크 - 수정 제안","lines":[cp("제안 문구","[필수] AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. [상세 보기]"),"체크 전 [인증코드 받기] 비활성(버튼 문구는 현행 유지)","동의 후 SMS 인증코드 발송, 인증 유효시간 24시간","{{확인 필요 : 구매자 체크 동의를 받을지, 상점 약관·방침 고지로 갈음할지(판매자 = 처리자, ㈜유디아이디 = 수탁자 구조에서 위탁·계약 이행 목적 국외 이전)}}"]},
    {"n":2,"title":"링크 - 상세 보기","lines":["클릭 시 상세 고지 팝업 노출"],"opens":"popup"}]},
  {"id":"popup","label":"제안: 상세 고지 팝업","image":S('f-chat-popup'),"marks":mk('f-chat-popup'),
   "annotations":[
    {"n":1,"title":"1. 개인정보 수집·이용 및 주문 연계 (필수)","lines":[cp("고지 문구","• 처리 주체: 주식회사 유디아이디 (블로그페이·팬톡)\n• 목적: 주문자 본인 확인(SMS OTP), 상점 구매자 AI 주문·배송·결제 문의 응대 및 요청 주문 처리(접수·직접 처리)\n• 항목: 인증용 휴대폰 번호, 상담 대화, (3차 요청 시) 변경 수령인·주소·연락처 및 주문 연계 정보\n• 보유: 계약 종료 후 30일(백업 37일), 계약 중 [팬톡 확정 보관 기간], 분쟁 기록 3년·거래 기록 5년\n• 거부권: 동의 거부 시 AI 웹챗 주문 조회·처리 불가"),"{{확인 필요 : 처리 주체 표기 - 상점 약관·방침의 «처리자 = 상점, 수탁자 = ㈜유디아이디»와 일치시킬지}}","{{확인 필요 : 계약 중 보관 기간 팬톡 회신}}"]},
    {"n":2,"title":"2. 개인정보 국외 이전 (필수)","lines":[cp("고지 문구","• 항목: 허용 범위 주문 정보 및 상담 내용\n• 업체·국가: [Google, OpenAI, Cohere, OpenRouter, Anthropic 중 실제 호출 업체·국가·연락처]\n• 방법·목적: 상담 요청 시 암호화 실시간 API 전송 / AI 답변 생성(학습 미사용 보장)\n• 거부 방법: 동의 거부 또는 웹챗 미이용"),"{{확인 필요 : 호출 업체·이전 국가·연락처 팬톡 회신}}","{{확인 필요 : «학습 미사용 보장» 근거(AI사 계약 조항)}}","[동의하고 닫기] 클릭 시 동의 체크 선택 후 닫기, [닫기] 클릭 시 동의 없이 닫기"]}
   ]}]}},
 "annotations":[
    {"n":1,"title":"본인 확인 카드 - 수정 제안","lines":["현행 : 휴대폰 번호 입력 후 [인증코드 받기]. 개인정보·국외 이전 동의 항목 없음","{{수정 제안 : 번호 입력란 아래에 (필수) 동의 체크와 [상세 보기] 추가}}"],"opens":"otp"}],
 "blocks":{"policyHtml":"policy/buyer-a.html",
  "questions":[Q("구매자 고지 방식","웹챗 본인 확인 단계에서 <strong>체크 동의</strong>를 받을지, 상점 약관·방침 <strong>고지</strong>로 처리할지. 국외 이전에 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로 적용 가능 여부(케이스 B와 택일)"),
               Q("팬톡 확인","동의 문구·상세 고지의 <strong>상점명 치환</strong>, 보관 기간, 호출 업체·국가·연락처 회신")]}}

scr008b={"id":"buyer-b","tab":"케이스 B. 하단 고지","title":T8+" (케이스 B. 하단 고지)","menuPath":"구매자 > 상점 대화 링크 > 팬톡 웹챗","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"현행 화면","image":S('f-scr008-b'),"marks":[dict(m,pin='right') for m in mk('f-scr008-b',{1:'foot'})]},
  {"id":"foot","label":"제안: 하단 고지","image":S('f-chat-foot'),"marks":[dict(m,pin='right') if m['n']==2 else m for m in mk('f-chat-foot',{2:'notice'})],
   "annotations":[
    {"n":1,"title":"하단 고지 - 수정 제안","lines":[cp("제안 문구","이 상담은 [상점명]이 ㈜유디아이디(팬톡)에 맡겨 AI가 답변하며, 답변을 만들기 위해 일부 주문 정보가 국외 AI 업체에 전달됩니다. 이용약관 · 개인정보처리방침 · AI 상담 안내"),{"t":"이용약관 → ","go":{"sheet":"shop-terms","label":"상점 이용약관"}},{"t":"개인정보처리방침 → ","go":{"sheet":"shop-privacy","label":"상점 개인정보처리방침"}},"체크 동의 없이 고지만 하는 방식. 케이스 A와 택일(확정 전)"]},
    {"n":2,"title":"링크 - AI 상담 안내","lines":["클릭 시 AI 상담 개인정보 처리 안내 팝업 노출"],"opens":"notice"}]},
  {"id":"notice","label":"제안: AI 상담 안내","image":S('f-chat-notice'),"marks":mk('f-chat-notice'),
   "annotations":[
    {"n":1,"title":"처리하는 자","lines":["개인정보처리자 = 상점(상점명 치환), 수탁자 = ㈜유디아이디(팬톡)"]},
    {"n":2,"title":"처리 목적·항목","lines":["상점 개인정보처리방침 제1조 «AI 상담» 행과 동일"]},
    {"n":3,"title":"국외 이전","lines":["이전받는 자·국가·시기·방법·보유기간·이전 항목 공개","{{확인 필요 : 국가·연락처·보유기간 팬톡 회신}}"]},
    {"n":4,"title":"국외 이전 거부 방법","lines":[cp("안내 문구","AI 상담 대신 [상담원 연결] 또는 상점 1:1 문의를 이용해 주세요. 이 경우 AI 답변은 제공되지 않아요.")]},
    {"n":5,"title":"AI 학습·보관","lines":["{{확인 필요 : 상담 기록 보관 기간 팬톡 회신}}"]},
    {"n":6,"title":"AI 답변 오류 신고","lines":["답변 하단 [👎] 또는 [상담원 연결]"]}
   ]}]}},
 "annotations":[
    {"n":1,"title":"하단 안내 문구 - 수정 제안","lines":["현행 : 문의 접수 시 이용약관 및 개인정보처리방침에 따라 정보가 수집·이용되며, 처리 결과 안내 등 정보성 알림을 받으실 수 있습니다.","{{수정 제안 : AI 답변·위탁·국외 이전 고지와 [AI 상담 안내] 링크 추가}}"],"opens":"foot"}],
 "blocks":{"policyHtml":"policy/buyer-b.html",
  "questions":[Q("국외 이전 근거","체크 동의 없이 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로 적용 가능 여부(상점 개인정보처리방침 제5조의2와 같은 쟁점)"),
               Q("팬톡 확인","고지 문구의 <strong>상점명 치환</strong>, 보관 기간, 호출 업체·국가·연락처 회신")]}}

scr008c={"id":"buyer-c","tab":"공통. 실행 전 확인","title":T8+" (공통. 실행 전 확인)","menuPath":"구매자 > 상점 대화 링크 > 팬톡 웹챗","kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"실행 전 확인","image":S('f-chat-confirm'),"marks":mk('f-chat-confirm')}]}},
 "annotations":[
    {"n":1,"title":"실행 전 확인 카드","lines":["요청 종류·주문번호, 변경 후 내용 노출","[확인 후 실행] 클릭한 건만 처리",{"t":"동일 적용 → 상점 이용약관 제4조의2 ③","go":{"sheet":"shop-terms","label":"상점 이용약관"}}]}],
 "blocks":{"policyHtml":"policy/buyer-c.html"}}

shop_terms={"id":"shop-terms","tab":"이용약관","title":"상점 이용약관","menuPath":"쇼핑몰 > 하단 이용약관 (/userpage/agree_detail)","kind":"extend",
 "intro":[],
 "devices":{"pc":{"states":[{"id":"default","label":"이용약관","html":"pages/shop-terms.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"제4조의2 ① AI 상담 제공·위탁","lines":[cp("신설 문구","① “몰”은 이용자의 문의에 답변하기 위하여 인공지능(AI)을 이용한 상담 서비스(이하 “AI 상담”이라 함)를 제공할 수 있으며, AI 상담 업무는 ㈜유디아이디(팬톡)에 위탁하여 운영합니다."),"{{확인 필요 : 상점 약관에 수탁자를 밝히는 방식이 적정한지}}"]},
  {"n":2,"title":"제4조의2 ② 답변 기준·본인 확인","lines":[cp("신설 문구","② AI 상담은 “몰”이 등록한 운영정책과 이용자의 주문 정보를 바탕으로 답변하며, 주문 정보를 안내하기 전에 휴대전화 문자 인증으로 이용자 본인 여부를 확인합니다.")]},
  {"n":3,"title":"제4조의2 ③ 요청 처리·효력","lines":[cp("신설 문구","③ 이용자가 AI 상담을 통해 주문 취소·반품·교환 등을 요청하는 경우 “몰”은 처리할 내용을 이용자에게 보여 주고, 이용자가 확인한 경우에만 처리합니다. 이렇게 처리된 요청은 이용자가 “몰”에 직접 요청한 것과 같은 효력을 가집니다."),"{{확인 필요 : AI 상담을 통한 요청을 직접 요청과 같은 효력으로 보는 문구가 적정한지}}"]},
  {"n":4,"title":"제4조의2 ④ 답변 우선순위·책임","lines":[cp("신설 문구","④ AI 상담의 답변이 “몰”의 운영정책 또는 이 약관과 다른 경우에는 운영정책 및 이 약관을 따릅니다. 다만, AI 상담의 잘못된 안내로 이용자에게 손해가 발생한 경우 “몰”은 관계법령에 따라 책임을 집니다."),"{{확인 필요 : 약관규제법상 소비자 불리 조항 여부}}"]},
  {"n":5,"title":"제4조의2 ⑤⑥ 대체 수단·개인정보","lines":[cp("신설 문구","⑤ 이용자는 AI 상담 대신 상담원 연결, 1:1 문의 또는 고객센터를 이용할 수 있습니다.\n⑥ AI 상담에서 처리하는 개인정보에 관한 사항은 “몰”의 개인정보처리방침에 따릅니다.")]}],
 "blocks":{"policyHtml":"policy/shop-terms-rule.html","questions":[Q("수탁자 표기","상점 약관에 수탁자(㈜유디아이디)를 밝히는 방식이 적정한지"),Q("처리 효력","AI 상담을 통한 요청을 직접 요청과 같은 효력으로 보는 문구가 적정한지"),Q("소비자 불리 조항","제4조의2 ④ 책임 문구가 약관규제법상 문제 소지가 없는지")]}}
shop_priv={"id":"shop-privacy","tab":"개인정보처리방침","title":"상점 개인정보처리방침","menuPath":"쇼핑몰 > 하단 개인정보처리방침 (/userpage/agree_detail1)","kind":"extend",
 "intro":[],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/shop-privacy.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"목차 추가","lines":["5-2. 개인정보의 국외 이전","5-3. AI 상담에 관한 사항"]},
  {"n":2,"title":"제1조 수집항목 표 - AI 상담 행 추가","lines":["구분 : AI 상담 / 필수","수집항목 : 휴대전화번호(본인 확인), 상담 내용","이용목적 : 문의 응대, 주문 조회 및 주문 처리 요청"]},
  {"n":3,"title":"제5조 위탁 표 - 행 추가","lines":["구매자 문의 응대(AI 상담), 주문 조회 및 처리 요청 접수 : ㈜유디아이디(팬톡)","(㈜유디아이디를 통한 재위탁) AI 답변 생성 : Google LLC, OpenAI, Cohere, OpenRouter, Anthropic","{{확인 필요 : 재위탁 표기는 블로그페이 개인정보처리방침의 «(BGF네트웍스를 통한 재위탁)» 방식을 따름}}"]},
  {"n":4,"title":"제5조의2 개인정보의 국외 이전 (신설)","lines":[cp("신설 문구","회사는 AI 상담 답변 생성을 위하여 아래와 같이 개인정보 처리업무를 국외에 위탁합니다.\n- 이전받는 자(연락처) : Google LLC, OpenAI, Cohere, OpenRouter, Anthropic [각 사 연락처]\n- 이전 국가 : [ ]\n- 이전 항목 : 상담 내용, 주문 정보(이름·주소·연락처 제외)\n- 이전 시기·방법 : AI 상담 답변 생성 시 네트워크를 통해 전송\n- 이용 목적·보유기간 : AI 답변 생성 / [처리 후 즉시 삭제 또는 ○일]\n국외 이전을 원하지 않는 고객은 AI 상담 대신 상담원 연결 또는 1:1 문의를 이용할 수 있으며, 이 경우 AI 답변은 제공되지 않습니다."),"{{확인 필요 : 동의 없이 처리방침 공개로 처리 가능한지(개인정보 보호법 제28조의8 제1항 제3호 가목, 계약 이행 목적 위탁)}}","{{확인 필요 : 국가·연락처·보유기간 팬톡 회신}}"]},
  {"n":5,"title":"제5조의3 AI 상담에 관한 사항 (신설)","lines":[cp("신설 문구","① AI 상담 내용은 인공지능 모델 학습에 이용되지 않습니다.\n② 상담 기록은 [ ]일간 보관한 후 파기합니다.\n③ AI 상담의 부적절한 답변은 상담 화면의 신고 기능 또는 상담원 연결을 통해 신고할 수 있습니다."),"{{확인 필요 : 상담 기록 보관 기간 팬톡 회신}}"]}],
 "blocks":{"policyHtml":"policy/shop-privacy-rule.html","questions":[Q("국외 이전 근거","동의 없이 <strong>처리방침 공개</strong>로 처리할 수 있는지 (제28조의8 제1항 제3호 가목, 계약 이행 목적 위탁)"),Q("팬톡 회신","이전 국가·연락처·보유기간, 상담 기록 보관 기간"),Q("재위탁 표기","블로그페이 방침의 «(BGF네트웍스를 통한 재위탁)» 표기 방식 적용")]}}
shop_chapter={"id":"ch-shop","title":"블로그페이 쇼핑몰 (구매자 약관)","icon":"book","sheets":[shop_terms,shop_priv]}

spec={"title":"팬톡 AI 연동 약관 고지","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[{"title":"개정이력","kind":"revisions","open":True},{"title":"개요","kind":"html","htmlFile":"policy/ov-summary.html","open":True}]}]},
  {"id":"ch-bp","title":"블로그페이 관리자 (판매자 동의)","icon":"layout","sheets":[scr001,bp_terms]},
  shop_chapter,
  {"id":"ch-seller","title":"팬톡 상점 연결 (판매자)","icon":"link","sheets":[scr003]},
  {"id":"ch-buyer","title":"팬톡 웹챗 (구매자 상담)","icon":"phone","sheets":[scr008a,scr008b,scr008c]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
