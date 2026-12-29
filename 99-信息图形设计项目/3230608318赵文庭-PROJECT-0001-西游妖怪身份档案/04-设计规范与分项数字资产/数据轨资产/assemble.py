#!/usr/bin/env python3
"""Deterministic SVG assembly: data geometry + independent raster portrait atlas.
Run with Python 3 from any working directory. Inkscape exports the PNG.
No generated finished infographic is used as a background.
"""
from pathlib import Path
from collections import Counter
from xml.sax.saxutils import escape
import csv, math, base64

PROJECT = Path(__file__).resolve().parents[2]
D = PROJECT / "02-数据集与逻辑定稿"
ASSET = PROJECT / "04-设计规范与分项数字资产"
ART = ASSET / "画风轨资产"
WIRE = PROJECT / "03-视觉叙事、编码与线框"
FINAL = PROJECT / "06-最终完成稿"
with (D/"展示样本集-V1.0.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = sorted(csv.DictReader(f), key=lambda x:int(x["轮盘顺序"]))
groups = [("童子",3,"#214F83","#DBE4EF"),("坐骑",3,"#B77A17","#F2E2C5"),
          ("其他所属",2,"#376B51","#DDE9DD"),("拟制亲缘",1,"#B54F2B","#F1D9CC"),
          ("原所属未明",1,"#63725E","#E2E6DA")]
causes = [("安排试炼",2,"金角、银角"),("自行离开",2,"黄眉、玉兔"),
          ("外界契机",2,"灵感、赛太岁"),("待核／未明",4,"青牛、白鹿、大鹏、黑熊")]
fates = [("归还所属",8,"#213F57"),("收服任职",1,"#B27816"),("被如来收服",1,"#A9492F")]
assert len(rows)==10 and len({r["原始编号"] for r in rows})==10
assert [r["展示身份组"] for r in rows]==[v for v,n,*_ in groups for _ in range(n)]
assert Counter(r["展示动因组"] for r in rows)=={v:n for v,n,_ in causes}
assert Counter(r["展示归宿组"] for r in rows)=={v:n for v,n,_ in fates}
assert sum(n for _,n,*_ in groups)*36==360
P={a:(b,c) for a,n,b,c in groups}
INK, BG, LINE, MUTED = "#25292A","#FAF6EB","#C6C2B6","#5A625C"
CX,CY,R,S,I = 582,649,322,214,121
FONT="Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif"
NUM="Noto Sans Mono CJK SC, monospace"
def txt(x,y,s,size=18,weight=500,fill=INK,anchor="start",num=False):
    ff=f' font-family="{NUM}"' if num else ""
    return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}"{ff}>{escape(str(s))}</text>'
def rect(x,y,w,h,fill,stroke="none",sw=1,rx=0,attrs=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {attrs}/>'
def line(x1,y1,x2,y2,stroke=LINE,sw=1.2,dash=False):
    d=' stroke-dasharray="7 5"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
def path(d,fill="none",stroke=INK,sw=1.5):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def polar(rad,ang):
    a=math.radians(ang);return CX+rad*math.cos(a),CY+rad*math.sin(a)
def fmt(p):return f"{p[0]:.6f},{p[1]:.6f}"
def arc(ro,ri,a,b):
    large=int(b-a>180)
    return f"M {fmt(polar(ro,a))} A {ro},{ro} 0 {large} 1 {fmt(polar(ro,b))} L {fmt(polar(ri,b))} A {ri},{ri} 0 {large} 0 {fmt(polar(ri,a))} Z"
def circle(x,y,r,fill,stroke="none",sw=1):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

# Independent, original vector mascot motif: visual identity, not a data encoding.
eye = [
  path("M 610 8 L 1178 8 L 1151 60 L 1193 43 L 1158 110 L 1186 102 L 1108 204 L 1036 220 L 823 220 L 746 179 L 680 114 Z", "#E16D27","none"),
  path("M 653 7 L 823 7 L 774 63 L 896 20 L 1078 9 L 1002 77 L 1117 42 L 1062 101 L 907 168 L 804 205 L 744 174 Z","#F5B638","none"),
  path("M 706 5 L 802 6 Q 839 72 896 69 L 1117 10 Q 1033 115 925 151 Q 830 165 769 219 L 711 219 Q 774 178 792 143 Q 726 93 706 5 Z",BG,"none"),
  path("M 746 16 Q 812 105 871 100 Q 982 75 1138 11 L 1099 61 Q 960 130 877 137 Q 816 129 778 105 Z","#25292A","none"),
  path("M 842 116 Q 911 79 1046 68 Q 1000 143 918 153 Q 864 152 842 116 Z",BG,"none"),
  path("M 904 108 Q 932 90 971 89 Q 966 138 942 145 Q 916 142 904 108 Z","#E8AC2B","none"),
  path("M 930 97 Q 954 85 966 90 Q 960 120 948 128 Q 934 124 930 97 Z",INK,"none"),
  path("M 837 144 Q 906 171 1009 128 L 972 164 L 886 189 Q 851 181 837 144 Z","#AA482B","none"),
  path("M 608 90 Q 562 61 535 88 Q 525 110 559 113 Q 582 113 584 94 Q 611 122 649 111 Q 618 144 565 138 Q 510 142 503 111 Q 496 84 526 66 Q 569 41 608 90 Z","#E3A525","none"),
]
eye_svg='<svg xmlns="http://www.w3.org/2000/svg" width="720" height="230" viewBox="480 0 720 230">'+"".join(eye)+"</svg>"
(ART/"妖眼主视觉.svg").write_text(eye_svg,encoding="utf-8")

# image atlas positions: 5 columns x 2 rows, observed from approved asset test.
atlas_w,atlas_h=1983,793
atlas_b64=base64.b64encode((ART/"十角色头像图集.jpg").read_bytes()).decode()
def portrait(i,x,y,side):
    a=i%5*atlas_w/5; b=i//5*atlas_h/2
    # Explicit viewport clip: SVG renderers including Inkscape may ignore overflow
    # on nested svg elements. Crop the independent image object in vector markup.
    px,py=x-side/2,y-side/2
    sx,sy=side/(atlas_w/5),side/(atlas_h/2)
    uid=f"portrait-{i}-{int(x*100)}-{int(y*100)}-{side}"
    return (f'<defs><clipPath id="{uid}" clipPathUnits="userSpaceOnUse">'
            f'<circle cx="{x:.6f}" cy="{y:.6f}" r="{side/2:.6f}"/></clipPath></defs>'
            f'<g clip-path="url(#{uid})"><use xlink:href="#portrait-atlas" '
            f'transform="translate({px-a*sx:.6f},{py-b*sy:.6f}) scale({sx:.9f},{sy:.9f})"/></g>')
def module(x,y,title,edge):
    return txt(x,y,title,27,700)+line(x,y+12,edge,y+12,INK,1.8)

def build(wire=False):
    a=['<?xml version="1.0" encoding="UTF-8"?>',
       '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="1600" viewBox="0 0 1200 1600">',
       '<title>西游妖怪身份档案</title>',
       '<desc>10个代表角色目的性样本。外环10个36度扇区，身份分组3、3、2、1、1。动因2、2、2、4；归宿8、1、1。不代表全书统计。</desc>',
       f'<g font-family="{FONT}">',f'<rect id="paper" width="1200" height="1600" fill="{BG if not wire else "#FFFFFF"}"/>',
       '<defs>']
    if not wire:
        a.append(f'<image id="portrait-atlas" width="{atlas_w}" height="{atlas_h}" xlink:href="data:image/jpeg;base64,{atlas_b64}"/>')
    for j,r in enumerate(rows):
        a0=-144+j*36
        a.append(f'<clipPath id="wedge-clip-{j}"><path d="{arc(R,S,a0,a0+36)}"/></clipPath>')
    a+=['</defs>','<g id="header">']
    a += [txt(32,43,"JOURNEY TO THE WEST  /  MONSTER ARCHIVE",18,700,"#214F83" if not wire else INK),
          txt(30,126,"西游妖怪",86,900),txt(30,216,"身份档案",86,900)]
    if not wire:a+=eye
    else:a+=[rect(550,25,620,192,"#E6E6E6","#8C8C8C",1),txt(860,128,"主视觉占位",25,600,INK,"middle")]
    a+=[txt(32,251,"以《西游记》原著为据，探索10个代表角色的身份、下界情境与归宿。",19,500),
        line(30,269,1170,269,INK,2),'</g>','<g id="identity-legend">']
    a+=[module(30,312,"01  身份分类",243),txt(39,348,"神佛所属｜8个",18,700)]
    y=365
    descriptions=[("太上老君、弥勒","的童子"),("神佛的坐骑",""),("莲池饲养、","宫中职事"),("因尊称形成","的亲缘"),("原著未交代","原所属")]
    for j,(label,n,dark,light) in enumerate(groups):
        if j==3:y+=17
        k="#606060" if wire else dark
        a+=[rect(30,y,214,107,"#FFFFFF" if wire else BG,k,1,12),
            circle(53,y+31,13,k),txt(73,y+38,label,22 if j<4 else 19,700),
            txt(220,y+38,n,27,700,k,"end",True),
            txt(45,y+67,descriptions[j][0],16,400,MUTED),txt(45,y+88,descriptions[j][1],16,400,MUTED)]
        y+=121
    a+=['</g>','<g id="ring-data">']
    for j,r in enumerate(rows):
        aa=-144+j*36; ab=aa+36; m=(aa+ab)/2
        dark,light=P[r["展示身份组"]]
        a+=[f'<g id="role-{r["原始编号"]}" data-span="36" data-chapter="{r["证据回目"]}">',
            f'<path d="{arc(R,S,aa,ab)}" fill="{"#ECECEC" if wire else light}" stroke="{BG}" stroke-width="2"/>']
        px,py=polar(267,m)
        # Pictures and labels are kept separately editable; label on a light local plate.
        if not wire:a.append(f'<g clip-path="url(#wedge-clip-{j})">'+portrait(j,px,py-12,84)+'</g>')
        else:a.append(circle(px,py-9,37,"#D4D4D4","#777"))
        text_y=py+36
        a+=[rect(px-48,text_y-18,96,32,BG if not wire else "#FFFFFF","none",rx=5),
            txt(px,text_y-4,r["图面名称"],17,700,INK,"middle"),
            txt(px,text_y+13,"第"+r["证据回目"]+"回",12,650,dark if not wire else INK,"middle"),'</g>']
    pos=0
    for name,n,dark,light in groups:
        aa=-144+pos*36; ab=aa+n*36; m=(aa+ab)/2; pos+=n
        px,py=polar(168,m)
        a+=[f'<g data-category="{name}" data-count="{n}" data-span="{n*36}">',
            f'<path d="{arc(S,I,aa,ab)}" fill="{"#858585" if wire else dark}" stroke="{BG}" stroke-width="2"/>']
        if name=="原所属未明":a += [txt(px,py-9,"原所属",15,700,"#FFFFFF","middle"),txt(px,py+9,"未明 1",15,700,"#FFFFFF","middle")]
        else:a += [txt(px,py-5,name,20 if n>1 else 16,700,"#FFFFFF","middle"),txt(px,py+28,n,28,750,"#FFFFFF","middle",True)]
        a.append('</g>')
    a+=[circle(CX,CY,I-2,BG if not wire else "#FFFFFF",LINE,1),
        txt(CX,CY-27,"妖怪身份",30,850,INK,"middle"),txt(CX,CY+13,"图谱",30,850,INK,"middle"),
        txt(CX,CY+49,"10个代表角色",18,700,"#214F83" if not wire else INK,"middle"),'</g>',
        '<g id="cause-chart">',module(927,312,"02  下界动因",1170)]
    for j,(name,n,names) in enumerate(causes):
        yy=348+j*67
        a+=[txt(929,yy+17,name,19,700),txt(1165,yy+17,n,23,700,INK,"end",True)]
        if j==3:a+=[txt(929,yy+37,"青牛、白鹿、",14,400,MUTED),txt(929,yy+53,"大鹏、黑熊",14,400,MUTED)]
        else:a.append(txt(929,yy+42,names,15,400,MUTED))
        for k in range(n):a.append(rect(1082+k*21,yy+30,17,17,"#D4D6CE" if j==3 else ("#444444" if wire else "#214F83"),"#7D837C" if j==3 else "none",1,2,f'data-unit="1" data-cause="{name}"'))
        if j<3:a.append(line(927,yy+59,1170,yy+59))
    a+=[txt(927,632,"外界契机：离开时的情境。",14,500,MUTED),'</g>',
        '<g id="fate-chart">',module(927,688,"03  最终归宿",1170)]
    count=0
    for j,(name,n,color) in enumerate(fates):
        yy=735+j*58
        a+=[rect(927,yy-24,243,47,BG if not wire else "#FFFFFF",LINE,1,8),circle(947,yy-1,9,"#555555" if wire else color),
            txt(965,yy+5,name,19,700),txt(1158,yy+6,n,24,700,INK,"end",True)]
        count+=n
    k=0
    for name,n,color in fates:
        for _ in range(n):a.append(rect(927+k*24,915,21,21,"#666666" if wire else color,"none",1,2,f'data-unit="1" data-fate="{name}"'));k+=1
    a+=[txt(927,960,"1格＝1个角色（共10个）",14,500,MUTED),'</g>',
        line(30,1000,1170,1000,INK,2),'<g id="relation-trees">',module(30,1045,"04  典型关系图谱",575)]
    # Tree edges are explicit, not decorative arrows.
    for owner,start,children in [("太上老君",30,[(0,"金角","童子"),(1,"银角","童子"),(3,"青牛","坐骑")]),
                                 ("观音菩萨",362,[(6,"灵感大王","莲池金鱼"),(4,"赛太岁","坐骑")])]:
        width=310 if start==30 else 213
        root=start+width/2
        a+=[rect(root-61,1072,122,35,BG if not wire else "#FFFFFF",INK,1,11),txt(root,1097,owner,20,700,INK,"middle")]
        xcs=[start+(i+0.5)*width/len(children) for i in range(len(children))]
        a += [line(root,1107,root,1127,INK,1.5),line(xcs[0],1127,xcs[-1],1127,INK,1.5)]
        for xc,(idx,name,role) in zip(xcs,children):
            a.append(line(xc,1127,xc,1146,INK,1.5))
            a.append(circle(xc,1181,34,"#FFFFFF",LINE,1))
            a.append(circle(xc,1181,30,"#D6D6D6") if wire else portrait(idx,xc,1181,64))
            a += [txt(xc,1233,name,18,700,INK,"middle"),txt(xc,1255,role,14,500,MUTED,"middle")]
    a+=[txt(30,1290,"实线＝原所属或任职；关系以原著回目为据。",15,500,MUTED),'</g>',
        '<g id="special-relations">',module(610,1045,"05  特殊身份",1170)]
    for idx,yy,name,target,desc,dashed in [
        (9,1114,"黑熊精","守山大神","观音收服后任职，原所属未明。",False),
        (8,1227,"金翅大鹏","如来","经佛母孔雀形成拟制亲缘，并非血缘。",True)]:
        a+=[rect(610,yy-42,560,97,("#ECECEC" if wire else ("#E5E9DE" if idx==9 else "#F3E2D2")),rx=10),
            (circle(660,yy,29,"#D6D6D6") if wire else portrait(idx,660,yy,66)),
            txt(705,yy-5,name,22,750),line(806,yy-10,899,yy-10,INK,1.8,dashed),
            txt(918,yy-5,target,22,750),txt(705,yy+29,desc,16,500,MUTED)]
    a+=['</g>',line(30,1320,1170,1320,INK,1.8),
        '<g id="guide-and-notes">',module(30,1360,"阅读路径",550),module(600,1360,"图例与数据口径",1170)]
    for i,(xx,s) in enumerate([(32,"身份溯源"),(209,"下界动因"),(386,"最终归宿")]):
        a+=[circle(xx+49,1410,25,"#EEEEEE" if wire else ("#E0E6E0"),LINE),txt(xx+49,1418,i+1,22,700,INK,"middle",True),
            txt(xx+49,1463,s,20,700,INK,"middle")]
        if i<2:a.append(path(f"M {xx+94} 1410 h 46 m -8 -6 l 8 6 -8 6","none",INK,1.3))
    a+=[txt(603,1398,"外环每格＝1个角色 · 每扇区36°",17,600),
        txt(603,1427,"头像旁数字＝原著证据回目",17,500),
        line(606,1450,657,1450,INK,1.7),txt(669,1455,"所属／任职关系",16,500),
        line(606,1477,657,1477,INK,1.7,True),txt(669,1482,"拟制亲缘（非血缘）",16,500),
        line(30,1507,1170,1507,INK,1.4),
        txt(30,1535,"资料：《西游记》原著第17、35、49、52、66、71、77、79、95回。",16,500,MUTED),
        txt(30,1561,"口径：从30条候选事件中选录10个角色（非全书统计）；其余20条候选记录未作实体汇总。",15,500,MUTED),
        txt(1170,1585,"作者：赵文庭  3230608318",17,700,INK,"end"),'</g>','</g>','</svg>']
    if wire:
        # Directions are explicit but the wireframe never uses decorative style.
        a.insert(-2,txt(31,295,"①",16,700))
        a.insert(-2,txt(904,295,"②",16,700))
        a.insert(-2,txt(31,1019,"③",16,700))
    return "\n".join(a)+"\n"

(FINAL/"西游妖怪身份档案-可编辑装配源.svg").write_text(build(),encoding="utf-8")
(WIRE/"低保真线框稿.svg").write_text(build(True),encoding="utf-8")
print("Verified counts and 10 equal 36° wedges. Individual artwork, data paths, labels, lines and text are separate SVG objects.")
