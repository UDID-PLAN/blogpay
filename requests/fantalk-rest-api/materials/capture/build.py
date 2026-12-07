# 팬톡 화면정의서(PDF, 2026.12.03) 화면 이미지 → 기획서용 webp + 마커(%). 실행 위치: requests/fantalk-rest-api
# scr001/002/003/008.png = PDF 안의 화면 이미지 원본(수정 없음). 웹챗 제안 화면은 webchat.py가 만든 f-chat-*.png.
import json, os
from PIL import Image
C='materials/capture'; OUT='v1.0/screens'
for f in os.listdir(OUT): os.remove(os.path.join(OUT,f))
O=lambda n: Image.open(f'{C}/{n}.png').convert('RGB')
M={}
def save(name, im, marks):
    im.save(f'{OUT}/{name}.webp','WEBP',quality=90); W,H=im.size
    M[name]=[{"n":n,"x":round(a/W*100,2),"y":round(b/H*100,2),"w":round((c-a)/W*100,2),"h":round((d-b)/H*100,2)} for n,(a,b,c,d) in marks]
def pad169(im):  # PC 화면은 16:9 높이까지 맨 아래 행을 이어 붙임(내용 변경 없음)
    W,H=im.size; h=round(W*9/16)
    if H>=h: return im
    cv=Image.new('RGB',(W,h)); cv.paste(im,(0,0)); row=im.crop((0,H-1,W,H))
    for y in range(H,h): cv.paste(row,(0,y))
    return cv
# SCR-001 팬톡 AI 연동 설정 (1440x640) / SCR-002 동의 창 (1440x720)
save('a-scr001', pad169(O('scr001')), [(1,(396,222,490,252)),(2,(757,297,842,326))])
save('a-scr002', pad169(O('scr002')), [(1,(452,455,634,477)),(2,(445,511,716,533)),(3,(964,511,1022,533)),(4,(964,550,1022,572))])
# SCR-003 블로그페이 상점 연결 (모바일 390)
save('f-scr003', O('scr003'), [(1,(14,426,372,454)),(2,(14,1346,376,1398))])
# SCR-008 고객 대화·본인 확인 (모바일 390) : 케이스 A는 본인 확인 카드, 케이스 B는 하단 고지
save('f-scr008-a', O('scr008'), [(1,(16,272,295,470))])
save('f-scr008-b', O('scr008'), [(1,(8,774,382,816))])
# 웹챗 제안 화면
R=json.load(open(f'{C}/f-chat-rects.json')); pad=lambda r,p=3:(r[0]-p,r[1]-p,r[2]+p,r[3]+p)
save('f-chat-otp', O('f-chat-otp'), [(1,pad(R['otp']['c'])),(2,pad(R['otp']['m'],2))])
save('f-chat-popup', O('f-chat-popup'), [(1,pad(R['popup']['s1'],0)),(2,pad(R['popup']['s2'],0))])
save('f-chat-confirm', O('f-chat-confirm'), [(1,pad(R['confirm']['k'],0))])
save('f-chat-foot', O('f-chat-foot'), [(1,pad(R['foot']['f'],0)),(2,pad(R['foot']['l'],2))])
save('f-chat-notice', O('f-chat-notice'), [(i,pad(R['notice'][f's{i}'],0)) for i in range(1,7)])
json.dump(M,open(f'{C}/marks.json','w'),ensure_ascii=False,indent=1)
for k in M: print(k, Image.open(f'{OUT}/{k}.webp').size)
