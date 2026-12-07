# 실제 화면 캡처(Chrome, 원본 해상도) → 기획서용 webp + 마커(%). 실행 위치: requests/fantalk-rest-api
import json, os
from PIL import Image
C='materials/capture'; OUT='v1.0/screens'
for f in os.listdir(OUT): os.remove(os.path.join(OUT,f))
O=lambda n: Image.open(f'{C}/{n}.png').convert('RGB')
M={}
def save(name, im, marks):
    im.save(f'{OUT}/{name}.webp','WEBP',quality=90); W,H=im.size
    M[name]=[{"n":n,"x":round(a/W*100,2),"y":round(b/H*100,2),"w":round((c-a)/W*100,2),"h":round((d-b)/H*100,2)} for n,(a,b,c,d) in marks]
def pair(l,r):  # 좌우 절반 캡처 → 1920 폭
    L,R=O(l),O(r); cv=Image.new('RGB',(1920,L.height)); cv.paste(L,(0,0)); cv.paste(R,(960,0)); return cv
# PC 화면 기준 크기 1920x1080 : 캡처(1920x735) 아래를 같은 레이아웃 배경으로 이어 붙임 (LNB 흰 배경 + 구분선, 본문 배경)
PCH=1080
def ext(im):
    W,H=im.size; cv=Image.new('RGB',(W,PCH),(241,245,249)); cv.paste(im,(0,0))
    px=cv.load()
    for y in range(H,PCH):
        for x in range(0,179): px[x,y]=(248,250,252)
        px[179,y]=(226,232,240)
    return cv
A1=ext(pair('a1L','a1R'))
# 블로그페이 관리자(malltest) 실제 화면에 팬톡 문구를 얹어 캡처 (뷰포트 1920x855) → 1920x1080로 확장
save('a-scr001', A1, [(1,(466,272,622,312)),(2,(815,360,907,394))])
# 동의 창 : 배경은 어둡게(오버레이), 창은 뷰포트 세로 중앙. a3M = 뷰포트 x 480~1440 캡처 → 창 x 640~1280
import numpy as np
from PIL import ImageDraw
A3=O('a3M'); MB=(160,101,800,754); X0=480; dy=(PCH-(MB[3]-MB[1]))//2-MB[1]
bg=np.array(A1).astype(float)*0.48+3
cv=Image.fromarray(np.clip(bg,0,255).astype('uint8'))
box=A3.crop(MB); mk=Image.new('L',box.size,0)
ImageDraw.Draw(mk).rounded_rectangle((0,0,box.size[0]-1,box.size[1]-1),radius=12,fill=255)
cv.paste(box,(MB[0]+X0,MB[1]+dy),mk)
R2=[(1,(222,526,406,550)),(2,(184,588,474,610)),(3,(714,589,780,609)),(4,(714,631,780,651))]
save('a-scr002', cv, [(n,(a+X0,b+dy,c+X0,d+dy)) for n,(a,b,c,d) in R2])
# 팬톡 상점 연결 : 원점 x 685.7, 스크롤 0 / 762
ox=560/ (1568/1920); a,b=O('f1'),O('f2'); cv=Image.new('RGB',(a.width,762+b.height),'white'); cv.paste(a.crop((0,0,a.width,762)),(0,0)); cv.paste(b,(0,762))
f=lambda r:(r[0]-ox,r[1],r[2]-ox,r[3])
save('f-scr003', cv, [(1,f((717,480,1189,520))),(2,f((717,1413,1189,1497)))])
# 웹챗 : 원점 (710.2, 17.1)
ox,oy=580/(1568/1920),14/(1568/1920); g=lambda r:(r[0]-ox,r[1]-oy,r[2]-ox,r[3]-oy)
save('f-scr008', O('w1'), [(1,g((731,816,1189,847))),(2,g((946,832,999,845)))])
N={1:(739,498,1181,536),2:(739,544,1181,602),3:(739,610,1181,706),4:(739,714,1181,772),5:(739,780,1181,818),6:(739,826,1181,865)}
save('f-scr008-notice', O('w2'), [(n,g(r)) for n,r in N.items()])
# 웹챗 본부장 제안안 UI (webchat.py 산출, 502x787) : 마커 = f-chat-rects.json
R=json.load(open(f'{C}/f-chat-rects.json'))
for nm,key,ks in [('f-chat-otp','otp',['c','m']),('f-chat-popup','popup',['s1','s2']),('f-chat-confirm','confirm',['k'])]:
    save(nm, O(nm), [(i+1,(R[key][k][0],R[key][k][1],458,R[key][k][3]) if k=='m' else tuple(R[key][k])) for i,k in enumerate(ks)])
json.dump(M,open(f'{C}/marks.json','w'),ensure_ascii=False,indent=1)
for k in M: print(k, Image.open(f'{OUT}/{k}.webp').size)
