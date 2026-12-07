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
    # LNB 하단 버튼(쇼핑몰 주소 복사) 잘린 부분 이어 그리기 : 마지막 행 색을 반복 + 아래 모서리 라운드
    from PIL import ImageDraw
    row=[px[x,H-2] for x in range(W)]
    xs=[x for x in range(0,179) if row[x][2]>190 and row[x][0]<40]
    x0,x1=min(xs),max(xs); y1=H+10
    m=Image.new('L',(x1-x0+1,y1-H+1),0); ImageDraw.Draw(m).rounded_rectangle((0,-12,x1-x0,y1-H),radius=8,fill=255)
    for yy in range(H,y1+1):
        for xx in range(x0,x1+1):
            if m.getpixel((xx-x0,yy-H))>127: px[xx,yy]=row[xx]
    return cv
A1=ext(pair('a1L','a1R'))
save('a-scr001', A1, [(1,(454,334,1888,414)),(2,(910,346,976,378))])
# 동의 창 : 배경은 어둡게(오버레이), 창은 뷰포트 세로 중앙
import numpy as np
A3=pair('a3L','a3R'); MB=(577,31,1335,720); dy=(PCH-(MB[3]-MB[1]))//2-MB[1]
bg=np.array(A1).astype(float)*0.48+3
cv=Image.fromarray(np.clip(bg,0,255).astype('uint8'))
box=A3.crop(MB); mk=Image.new('L',box.size,0)
from PIL import ImageDraw
ImageDraw.Draw(mk).rounded_rectangle((0,0,box.size[0]-1,box.size[1]-1),radius=12,fill=255)
cv.paste(box,(MB[0],MB[1]+dy),mk)
save('a-scr002', cv, [(n,(a,b+dy,c,d+dy)) for n,(a,b,c,d) in [(1,(601,161,1311,317)),(2,(601,327,1311,528)),(3,(601,543,1311,585)),(4,(601,585,1311,626)),(5,(601,667,676,697))]])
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
