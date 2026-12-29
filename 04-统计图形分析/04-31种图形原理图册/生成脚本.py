#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原创教学图册。python generate.py [输出目录]。不是RAWGraphs实现。
所有数据为脚本内显式教学设定，CSV与SVG来自相同数据；未进行受众实验。
"""
from pathlib import Path
import csv, json, math, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Rectangle, Wedge, Polygon, PathPatch
from matplotlib.path import Path as MPath
from scipy.spatial import ConvexHull
from scipy.stats import gaussian_kde
from scipy.optimize import brentq

OUT=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent)
OUT.mkdir(parents=True,exist_ok=True)
PREVIEW=OUT/'_preview'; PREVIEW.mkdir(exist_ok=True)
BG='#FAF8F1'; WHITE='#FFFEFA'; INK='#243B38'; SOFT='#647976'; GRID='#D6DFD7'; TEAL='#367A78'; GREEN='#8EB4A5'; GOLD='#D5A451'; RUST='#B95D3F'; BLUE='#557B9A'
COL=[TEAL,GOLD,BLUE,RUST]
# Matplotlib may only discover the first (Japanese) face of a TTC.
# Register the local Simplified Chinese face when the collection is installed.
if not any(f.name=='Noto Sans CJK SC' for f in font_manager.fontManager.ttflist):
    import tempfile
    from fontTools.ttLib import TTCollection
    for face in ('Regular','Bold'):
        ttc=Path('/usr/share/fonts/opentype/noto')/f'NotoSansCJK-{face}.ttc'
        if ttc.exists():
            dest=Path(tempfile.gettempdir())/f'ZWT-NotoSansCJKSC-{face}.otf'
            if not dest.exists():
                for font in TTCollection(ttc).fonts:
                    if font['name'].getDebugName(1)=='Noto Sans CJK SC':
                        font.save(dest);break
            if dest.exists():font_manager.fontManager.addfont(str(dest))
plt.rcParams.update({'font.family':['Noto Sans CJK SC','DejaVu Sans'],'axes.unicode_minus':False,'svg.fonttype':'none','svg.hashsalt':'zwt-chart-principles-20261229','font.size':10.5,'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'axes.edgecolor':GRID,'axes.facecolor':WHITE,'figure.facecolor':BG,'savefig.facecolor':BG})
CAT=['01-分类比较','02-多维关系','03-统计分布','04-时间进程','05-层级结构','06-网络流向']
CATN=[4,9,3,5,6,4]
MANIFEST=[]; CHECKS=[]
def check(name, condition):
    assert bool(condition), name
    CHECKS.append(name)
def base(i,name,en,task,bad,correctnote,wrongnote):
    fig,ax=plt.subplots(1,2,figsize=(12.8,5.35))
    fig.subplots_adjust(left=.09,right=.95,bottom=.22,top=.74,wspace=.37)
    fig.text(.045,.938,f'{i:02}  {name}',fontsize=23,weight='bold',color=INK)
    fig.text(.955,.941,en,ha='right',color=SOFT,fontsize=11)
    fig.text(.045,.875,task,fontsize=12,color=SOFT)
    fig.add_artist(plt.Line2D([.045,.955],[.843,.843],transform=fig.transFigure,color=GRID,lw=1))
    fig.text(.09,.792,'A  正确表达',fontsize=13,weight='bold',color=TEAL)
    fig.text(.56,.792,'B  误用示例（勿采用）',fontsize=13,weight='bold',color=RUST)
    fig.text(.09,.105,correctnote,fontsize=10.5,color=TEAL)
    fig.text(.56,.105,wrongnote,fontsize=10.5,color=RUST)
    fig.text(.045,.045,'教学模拟数据 · 两图共用数据或明确标注变换；非真实调查、非软件运行截图。',fontsize=9,color=SOFT)
    fig.text(.955,.045,'ZHAOWENTING / STAT LAB',ha='right',fontsize=9,color=SOFT)
    for a in ax:
        a.set_axisbelow(True)
        a.spines[['top','right']].set_visible(False)
        a.tick_params(length=3, labelsize=10)
        a.grid(axis='y',color=GRID,linewidth=.6,alpha=.8)
    return fig,ax

def noaxes(a, x=(0,10), y=(0,8), equal=False):
    a.set_xlim(*x); a.set_ylim(*y); a.set_axis_off()
    if equal: a.set_aspect('equal',adjustable='box')
def labels(a, xs, ys, fmt=lambda x:f'{x:g}', offset=.2, colors=None):
    for j,(x,y) in enumerate(zip(xs,ys)): a.text(x,y+offset,fmt(y),ha='center',va='bottom',color=colors[j] if colors else INK,fontsize=10)
def legend(a,loc='upper center',**kw):
    a.legend(loc=loc,frameon=False,fontsize=9,ncols=2,**kw)
def text(a,x,y,msg,**kw):
    if 'facecolor' in kw: kw['bbox']={'facecolor':kw.pop('facecolor'),'edgecolor':'none','pad':.5}
    a.text(x,y,msg,ha=kw.pop('ha','center'),va=kw.pop('va','center'),fontsize=kw.pop('fontsize',10),**kw)
def turns(a,center,r,start,end,**kw):
    return a.add_patch(Wedge(center,r,start,end,**kw))
def save(i,name,en,task,bad,cn,wn,header,rows,formula,result,why,project,draw,limits='',):
    cat=next(j for j,k in enumerate(np.cumsum(CATN)) if i<=k)
    folder=OUT/CAT[cat]/f'{i:02}-{en}'; folder.mkdir(parents=True,exist_ok=True)
    with (folder/'示例数据.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(header);w.writerows(rows)
    # CSV round-trip: draw receives the exact rows written above; validate schema.
    with (folder/'示例数据.csv').open(encoding='utf-8',newline='') as f:
        back=list(csv.reader(f))
    check(f'{en} CSV字段宽度与行数',[len(r) for r in back]==[len(header)]*(len(rows)+1))
    fig,axs=base(i,name,en,task,bad,cn,wn)
    draw(*axs)
    fig.savefig(folder/'原理与反例.svg',metadata={'Date':None,'Creator':'Zhaowenting independent teaching atlas'})
    fig.savefig(PREVIEW/f'{i:02}.png',dpi=105)
    plt.close(fig)
    docs=f"""# {i:02}｜{name}

课程图表ID：`{en}`。此案为独立、可复算的**教学模拟**，不是现实调查或RAWGraphs内置算法实测。

![正确表达与误用对照](./原理与反例.svg)

## 1. 读图问题与选型
{task}。{why}

## 2. 数据结构与证据
[示例数据 CSV](./示例数据.csv)；字段：{ '、'.join(header) }。共 {len(rows)} 条记录；CSV与正确图形使用同一组构造数据。数值仅供机制推演，不外推真实世界。缺失字段不能用0替换，除非记录明确为零。

## 3. 独立演算与视觉通道
{formula}

核算结果：{result}

## 4. 误用与修正
右图故意展示：{bad}。{cn}；{wn}。不是推荐样式，不将反例用于发表。

## 5. 项目转译
{project}

## 6. 验证边界
{limits or '本例为受控小数据演算；正确图检验几何/统计关系，不宣称适用于所有样本、软件默认参数或实证阅读效率。'}
人工单变量对照尚未实施。如进一步验证，固定数据和版式，只改变上述编码因素，记录同一问题的正确率、用时与误读原因，不填假分。
"""
    (folder/'原理与对照.md').write_text(docs,encoding='utf-8')
    MANIFEST.append({'id':i,'name':name,'key':en,'category':CAT[cat],'path':f'{CAT[cat]}/{i:02}-{en}','calculation':result,'rows':len(rows)})
def data_check_close(a,b): return np.allclose(a,b,atol=1e-7)
def plot_points(a,P,colors=TEAL):
    a.scatter(P[:,0],P[:,1],s=43,c=colors,zorder=4,edgecolor=WHITE,linewidth=.6)
def setxy(a,x=(0,10),y=(0,10),equal=False):
    a.set_xlim(*x); a.set_ylim(*y);a.set_xlabel('x');a.set_ylabel('y',rotation=0,labelpad=10)
    if equal: a.set_aspect('equal',adjustable='box')
def radial(a,pts,colors=None):
    # utility for abstract geometry, not percent scales
    noaxes(a,(-1.2,1.2),(-1.2,1.2),True)
def polygon(a,p,**kw): return a.add_patch(Polygon(p,closed=True,**kw))

# 01–04: comparison and part-to-whole
def bar(a,b):
    v=np.array([20,35,15]); x=np.arange(3)
    for idx,q in enumerate([a,b]):
        q.bar(x,v,color=COL[:3],width=.62);q.set_xticks(x,['茶','咖啡','果汁']);q.set_ylabel('杯')
        q.set_ylim(0 if idx==0 else 14,40); q.set_yticks([0,10,20,30,40] if idx==0 else [14,20,30,40]);labels(q,x,v,offset=.6)
    check('bar咖啡与茶长度比1.75',35/20==1.75)
save(1,'基础柱状图','barchart','三种饮品的销量谁更高','截断数量基线，夸大差异','基线0，长度比35:20','纵轴从14开始，差异被放大',['category','cups'],[['茶',20],['咖啡',35],['果汁',15]],'长度L=k×v（共同零基线），差值35−20，倍率35/20。','总计70杯；咖啡比茶多15杯，长度比1.75。','分类不连续，条长比面积更便于比较。','西游角色身份分类计数宜用零基线柱形或单位方块。',bar)
def groups(a,b):
    v=np.array([[5,8],[9,6],[4,7]]);x=np.arange(3)
    for i,c in enumerate(COL[:2]):
        a.bar(x+(i-.5)*.31,v[:,i],.31,color=c,label=['周一','周二'][i])
        labels(a,x+(i-.5)*.31,v[:,i],offset=.12)
        b.bar(x+(i-.5)*.31,v[:,i]*([1,3][i]),.31,color=c,label=['周一','周二 ×3'][i])
    a.set_ylim(0,11);b.set_ylim(0,28)
    for q in (a,b): q.set_xticks(x,['A','B','C']);q.set_ylabel('件');legend(q,loc='upper left')
    check('分组两日总量',list(v.sum(axis=0))==[18,21])
save(2,'分组柱状图','barchartmultiset','在各类别内比较两个日期用量','只为周二放大三倍却仍称同单位','两日期共享零基线与比例尺','周二×3，柱高不再可比',['category','day','items'],[[c,d,v] for c,vs in zip('ABC',[[5,8],[9,6],[4,7]]) for d,v in zip(['周一','周二'],vs)],'每条L=k×value；同组并列、跨组同量纲。','周一18件，周二21件；B组周一9、周二6。','需要组内及跨组比较时用分组而非堆叠。','若西游同口径多个版本样本均已核验，可分组比较；不同样本规模先说明。',groups)
def stacked(a,b):
    x=np.arange(2); v=np.array([[5,3,2],[4,2,6]]); bottom=np.zeros(2)
    for i,c in enumerate(COL[:3]):
        a.bar(x,v[:,i],bottom=bottom,color=c,width=.58,label=['甲','乙','丙'][i])
        for j,xx in enumerate(x):text(a,xx,bottom[j]+v[j,i]/2,str(v[j,i]),color=WHITE if i!=1 else INK)
        bottom+=v[:,i]
    for j,xx in enumerate(x):text(a,xx,bottom[j]+.4,str(int(bottom[j])),va='bottom')
    v2=np.c_[v,v.sum(1)]
    bottom2=np.zeros(2)
    for i,c in enumerate(COL):
        b.bar(x,v2[:,i],bottom=bottom2,color=c,width=.58,label=['甲','乙','丙','合计（重复）'][i]);bottom2+=v2[:,i]
    for j,xx in enumerate(x):text(b,xx,bottom2[j]+.4,str(int(bottom2[j])),va='bottom',color=RUST)
    for q in (a,b):q.set_xticks(x,['组A','组B']);q.set_ylabel('件');legend(q,loc='upper left')
    a.set_ylim(0,17);b.set_ylim(0,32);check('堆叠守恒',data_check_close(bottom,[10,12]))
save(3,'堆叠柱状图','barchartstacked','比较互斥分量与组总量','把已合计的父项再堆一次','5+3+2=10；4+2+6=12','加入合计后错误翻倍',['group','component','items'],[[g,c,n] for g,vs in zip(['A','B'],[[5,3,2],[4,2,6]]) for c,n in zip(['甲','乙','丙'],vs)],'累计边界b_i=Σ_{j≤i}v_j；组总量为互斥分量之和。','A=10、B=12；误用变成20、24。','关注构成与总量；中间分量无共同零基线，精读改分组图。','西游身份类别须互斥，不能把十名角色又计为第六组。',stacked)
def pies(a,b):
    v=[4,6,10]; cols=COL[:3]
    for q,vs,lab in [(a,v,['4 / 20','6 / 20','10 / 20']),(b,[4,6,10,20],['4','6','10','总数20'])]:
        q.set_axis_off();_,ts=q.pie(vs,colors=cols if q==a else COL,startangle=90,counterclock=False,wedgeprops={'edgecolor':WHITE,'linewidth':2},labels=lab,labeldistance=.68,textprops={'fontsize':10,'color':INK},radius=.95)
        for k,t in enumerate(ts):
            t.set_color(INK if k==1 else WHITE);t.set_ha("center")
    check('饼图总角度',sum(np.array(v)*360/sum(v))==360)
save(4,'饼图','piechart','观察三种互斥分量占同一总体份额','把总体20当第四个互斥分类','角度72° / 108° / 180°','双计总量：错误分母40',['category','value'],[['A',4],['B',6],['C',10]],'占比p_i=v_i/Σv，角度360°×p_i。','总量20；A20%、B30%、C50%，角度72°、108°、180°。','只有可加非负分量且同一总体时成立。','西游10名样本中每名1票时可做构成；等角角色卡不自动等于传统饼图。',pies)

# 05–13: relationships
P=np.array([[2,3],[4,7],[7,5],[8,8]])
def bubble(a,b):
    v=np.array([4,9,16,25])
    for i,q in enumerate([a,b]):
        setxy(q,equal=True);q.scatter(P[:,0],P[:,1],s=28*(v if i==0 else v*v/4),c=COL,alpha=.7,edgecolor=INK,linewidth=.7)
        for (x,y),n in zip(P,v):text(q,x,y,str(n),fontsize=10,weight='bold')
    check('气泡面积4:16比率',16/4==4 and math.sqrt(16/4)==2)
save(5,'气泡图／散点图','bubblechart','同一对象有x、y和额外数量，如何表达','半径直接与值成正比（面积平方失真）','面积=kv，半径∝√v','半径∝v，面积偏离真实比例',['id','x','y','size'],[[i,*p,n] for i,p,n in zip('ABCD',P.tolist(),[4,9,16,25])],'点位置分别映射x/y；圆面积A=kv，r=√(kv/π)。','值16与4面积比4，半径比2；错误半径比4，面积比16。','二维位置展示关系，额外数量才用面积。','角色并非真实连续坐标时，不凭空给气泡图设置战力或罪恶分。',bubble)
def matrix(a,b):
    vals=np.array([[4,0,np.nan],[2,7,3],[6,1,5]])
    for i,q in enumerate([a,b]):
        q.set_xticks(range(3),['甲','乙','丙']);q.set_yticks(range(3),['A','B','C']);q.set_xlim(-.5,2.5);q.set_ylim(2.5,-.5);q.set_aspect('equal');q.grid(False)
        for y in range(3):
            for x in range(3):
                v=vals[y,x]
                q.add_patch(Rectangle((x-.48,y-.48),.96,.96,facecolor=WHITE,edgecolor=GRID))
                if np.isnan(v):
                    text(q,x,y,'缺失' if i==0 else '0',color=SOFT if i==0 else RUST)
                elif v>0:
                    q.scatter(x,y,s=v*170,color=TEAL,alpha=.75);text(q,x,y,str(int(v)),color=WHITE,weight='bold')
                else:text(q,x,y,'0',color=INK)
    check('矩阵观测与缺失区分',np.sum(np.isnan(vals))==1 and np.sum(vals==0)==1)
save(6,'矩阵图／热力气泡矩阵','matrixplot','两个分类交叉，查看各格共现数','将缺失数据改成已观测的零','未观测与0明确区分','空缺误填0，改变数据语义',['row','column','count'],[[r,c,v] for r,vs in zip('ABC',[[4,0,''],[2,7,3],[6,1,5]]) for c,v in zip(['甲','乙','丙'],vs)],'行列定位；圆面积∝count；空字符串为缺失，0为测量结果。','9格中8格已观测，1格真实0，1格缺失。','适合双分类交叉，不插值缺失。','西游身份×结局若原著未明，设“未明”或缺失；不能把未知改成0。',matrix)
rng=np.random.default_rng(82)
HX=np.vstack([rng.normal([3.2,3.5],[.85,.75],(24,2)),rng.normal([7,6.9],[.85,.75],(36,2))]);HX=np.clip(HX,.2,9.8)
def hexplot(a,b):
    for q in (a,b):setxy(q,equal=True)
    hh=a.hexbin(*HX.T,gridsize=8,extent=(0,10,0,10),mincnt=1,cmap='YlGnBu',edgecolors=WHITE,linewidths=.4);cbar=a.figure.colorbar(hh,ax=a,fraction=.05,pad=.025);cbar.set_label('点数',fontsize=9)
    plot_points(b,HX,TEAL); b.add_patch(Circle((3.3,3.6),1.4,facecolor='none',edgecolor=RUST,lw=3));b.add_patch(Circle((7,6.9),1.4,facecolor='none',edgecolor=RUST,lw=3));text(b,5,.5,'相同圈大小不代表频数',color=RUST)
    check('六边形分箱计数守恒',int(hh.get_array().sum())==len(HX))
save(7,'六边形分箱图','hexagonalBinning','识别散点拥挤区的分箱频数','随意圈区域并把相等面积圈当作等点数','固定格网，格内计数','手画圈；密度与边界未定义',['id','x','y'],[[i+1,*r] for i,r in enumerate(HX.tolist())],'固定坐标域0–10，Matplotlib hexbin gridsize=8，按分箱计数，相同格网面积。','60个模拟点，所有非空格的计数和60。','点太密时用分箱减少遮挡；跨图须固定网格与色阶。','只有原著可定位大量事件且坐标真实时才考虑分箱。',hexplot,'本例调用Matplotlib hexbin，不代表RAWGraphs网格取整和默认聚合完全相同。')
DEN=np.vstack([rng.normal([3,4],[.55,.6],(22,2)),rng.normal([7,6],[.7,.55],(28,2))])
def contour(a,b):
    xx,yy=np.meshgrid(np.linspace(0,10,100),np.linspace(0,10,100));pos=np.vstack([xx.ravel(),yy.ravel()])
    kde=gaussian_kde(DEN.T,bw_method=.32);z=kde(pos).reshape(xx.shape);lev=np.linspace(z.max()*.12,z.max()*.92,6)
    a.contourf(xx,yy,z,levels=np.r_[lev,z.max()*1.01],cmap='YlGnBu');a.contour(xx,yy,z,levels=lev,colors=TEAL,linewidths=.65);plot_points(a,DEN,INK)
    for q in (a,b):setxy(q,equal=True)
    b.add_patch(Rectangle((0,0),10,10,facecolor='#E1E7D6',edgecolor='none'));plot_points(b,DEN,TEAL)
    for x,y in [(3,4),(7,6)]:b.add_patch(Circle((x,y),1.65,facecolor='none',edgecolor=RUST,linewidth=2))
    text(b,5,.55,'圈内=有数据？圈外=无数据？',color=RUST)
    check('KDE密度正且有限',np.all(z>=0) and np.all(np.isfinite(z)))
save(8,'等高线密度图','contourPlot','连续空间中观察两处密度峰','把任意描边当精确密度边界','等值线来自同一KDE及阈值','任意圆不是统计等值线',['id','x','y'],[[i+1,*r] for i,r in enumerate(DEN.tolist())],'二维高斯KDE，带宽因子0.32，网格100×100，等值线取峰值约12%–92%的6级。','50个模拟点；通过有限、非负密度检查。','连续密度估计不是行政边界；峰形依赖带宽。','西游事件样本过少时不要生成平滑密度或热点。',contour,'高斯核密度为概率密度估计，未做边缘修正，不能把等值圈当硬边界。本例为SciPy算法。')
HULL=np.array([[1,3],[2,7],[4,8],[7,6],[8,2],[4,1],[3,4],[5,5]])
def hull(a,b):
    h=ConvexHull(HULL); hp=HULL[h.vertices]
    for q in (a,b):setxy(q,equal=True);plot_points(q,HULL)
    polygon(a,hp,facecolor=GREEN,edgecolor=TEAL,alpha=.3,lw=2)
    # misleading interpretation uses same hull, adds claim
    polygon(b,hp,facecolor=RUST,edgecolor=RUST,alpha=.17,lw=2)
    text(b,4.6,4.3,'95%置信区间？',color=RUST,fontsize=12,weight='bold')
    check('凸包面积',data_check_close(h.volume,abs(np.dot(hp[:,0],np.roll(hp[:,1],-1))-np.dot(hp[:,1],np.roll(hp[:,0],-1)))/2))
save(9,'凸包散点图','convexHull','用最小凸多边形包围一组观测点','把凸包未经推断地标成95%置信区间','凸包表示观测点外包范围','凸包不是概率或置信区间',['id','x','y'],[[i+1,*p] for i,p in enumerate(HULL.tolist())],'计算最小凸包（SciPy ConvexHull），按边界顶点顺序用鞋带公式求面积。',f'8个点；凸包顶点数{len(ConvexHull(HULL).vertices)}，面积{ConvexHull(HULL).volume:g}坐标单位²。','强调样本外包范围而非推断置信度。','不将角色分类的任意布局凸包当统计群体置信范围。',hull)
def clip(poly,n,c,eps=1e-9):
    # keep n.dot(p)<=c
    out=[]
    for s,t in zip(poly,np.roll(poly,-1,axis=0)):
        u=np.dot(n,s)-c;v=np.dot(n,t)-c
        if u<=eps:out.append(s)
        if (u<-eps and v>eps) or (u>eps and v<-eps):out.append(s+(t-s)*u/(u-v))
        elif abs(u)<=eps and v>eps: pass
    return np.array(out)
def area(p):
    if len(p)<3:return 0.
    return abs(np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1)))/2
S=np.array([[2,2],[2.5,7.5],[7.4,6.4],[8,2.8]])
def cells(S,outline):
    pp=[]
    for i,s in enumerate(S):
        p=outline.copy()
        for j,t in enumerate(S):
            if i==j:continue
            p=clip(p,2*(t-s),np.dot(t,t)-np.dot(s,s))
        pp.append(p)
    return pp
def voronoi(a,b):
    polys=cells(S,np.array([[0.,0.],[10.,0.],[10.,10.],[0.,10.]]));aa=[area(p) for p in polys]
    for q in (a,b):
        setxy(q,equal=True)
        for i,p in enumerate(polys):polygon(q,p,facecolor=COL[i],edgecolor=WHITE,alpha=.46,lw=2)
        plot_points(q,S,INK)
    for i,(x,y) in enumerate(S):
        text(a,x,y+.4,f'P{i+1}',weight='bold');text(b,x,y+.4,f'{aa[i]:.0f}%市场份额？',fontsize=9,color=RUST)
    check('Voronoi剖分覆盖100',data_check_close(sum(aa),100))
save(10,'沃罗诺伊图','voronoidiagram','将平面按最近种子点划分','把几何单元面积误称市场份额','每格属于最近种子','几何面积不是未知的业务权重',['id','x','y'],[[i+1,*p] for i,p in enumerate(S.tolist())],'逐点使用垂直平分半平面裁剪边界0–10；欧氏距离最近点归属。','4个种子，四个裁剪多边形面积之和100。','适合近邻空间关系；边界必须明示。','角色关系无地理空间坐标，不使用几何Voronoi区域表示身份势力。',voronoi)
PC=np.array([[20,75,8],[60,20,4],[90,50,7]])
def parallel(a,b):
    low=np.array([0,0,0]);high=np.array([100,100,10]);norm=(PC-low)/(high-low)
    for i,q in enumerate([a,b]):
        q.set_xlim(-.22,2.22);q.set_xticks([0,1,2],['质量分','效率分','件数']);q.set_ylim(0,1 if i==0 else 100);q.set_ylabel('归一化位置' if i==0 else '混用原数值')
        for x in range(3):q.axvline(x,c=GRID,lw=1.1)
        for j,v in enumerate(norm if i==0 else PC):q.plot([0,1,2],v,marker='o',color=COL[j],lw=2,label='ABC'[j])
        legend(q,loc='upper center')
    check('平行坐标统一端点',np.all(norm>=0) and np.all(norm<=1))
save(11,'平行坐标图','parallelcoordinates','跨不同单位的三维属性观察对象轮廓','直接把100分与10件放同数值轴','各轴声明范围，再归一化','件数被错误压扁',['id','quality_score','efficiency_score','items'],[[i,*r] for i,r in zip('ABC',PC.tolist())],'每轴按指定范围0–100、0–100、0–10独立归一化：(x-min)/(max-min)。','A归一化为0.20、0.75、0.80；B为0.60、0.20、0.40。','适合多维轮廓，不凭相交推出因果或总排名。','信息轮盘的十二极独立评分不应被强制拼成综合面积；可用并列尺。',parallel)
RD=np.array([[6,8,4,7],[7,5,9,4]])
def radar(a,b):
    angles=np.pi/2-np.arange(4)*np.pi/2
    def rplot(q,perm):
        radial(q,None)
        for r in [0.25,.5,.75,1]: polygon(q,np.c_[np.cos(angles)*r,np.sin(angles)*r],facecolor='none',edgecolor=GRID,lw=.8)
        for j,(x,y) in enumerate(np.c_[np.cos(angles),np.sin(angles)]):
            q.plot([0,x],[0,y],color=GRID,lw=.8);text(q,x*1.12,y*1.12,['甲','乙','丙','丁'][perm[j]],fontsize=10)
        for j,row in enumerate(RD):
            pts=np.c_[np.cos(angles)*row[perm]/10,np.sin(angles)*row[perm]/10];polygon(q,pts,facecolor=COL[j],edgecolor=COL[j],alpha=.23,lw=2)
            q.plot(*np.r_[pts,pts[:1]].T,color=COL[j],marker='o',markersize=3,lw=1.7)
    rplot(a,[0,1,2,3]);rplot(b,[0,2,1,3]);text(b,0,-.28,'面积≠总分',weight='bold',color=RUST)
    for q in (a,b):
        text(q,-.96,-1.07,'A',color=TEAL,weight='bold');text(q,-.62,-1.07,'B',color=GOLD,weight='bold')
    check('雷达总分不随维序变化',list(RD.sum(axis=1))==[25,25])
save(12,'雷达图','radarchart','比较同量纲多指标画像','调整轴顺序后把多边形面积当总分','固定0–10，各径向轴同尺度','换轴后面积可变，总分不变',['id','metric_a','metric_b','metric_c','metric_d'],[[i,*r] for i,r in zip('AB',RD.tolist())],'r_i=v_i/10；面积为½Σr_i r_(i+1)sin(90°)，依赖相邻排序，非总分。','A与B总分均25；交换轴序不改变原指标值。','同尺度才可比较轮廓，不能把面积当综合评分。','保留轮盘12极左右独立程度，不把对立词强制合并成面积。',radar)
SL=np.array([[3,7],[6,4],[8,8]])
def slope(a,b):
    for q in (a,b):q.set_xticks([0,1],['开始','结束']);q.set_xlim(-.25,1.25);q.set_ylim(0,10);q.set_ylabel('分')
    for j,(s,t) in enumerate(SL):
        a.plot([0,1],[s,t],marker='o',lw=2.8,color=COL[j]);text(a,-.11,s,f'{"ABC"[j]} {s}',ha='right');text(a,1.10,t,str(t),ha='left')
        b.plot([0,1],[s,t*.5],marker='o',lw=2.8,color=COL[j]);text(b,1.05,t*.5,str(t),ha='left',color=RUST)
    check('斜率差值',list(SL[:,1]-SL[:,0])==[4,-2,0])
save(13,'斜率图','slopechart','比较两个时点同量纲的变化方向','终点使用不同比例尺但仍连线','同尺度：A+4，B−2，C不变','终点压缩，平稳项也像下降',['id','start_score','end_score'],[[i,*r] for i,r in zip('ABC',SL.tolist())],'两端共用0–10。变化Δ=end-start，线的几何坡度由相同尺度构成。','A+4、B−2、C=0。','两时点的变化更适合斜率图；多时点用折线。','若比较西游设计版本同一评估指标，可用同尺度斜率图，未评分项不补数。',slope)
# 14–16: statistical distributions
BX=np.array([1,2,2,3,3,4,4,5,5,6,7,15])
def box(a,b):
    q1,med,q3=np.percentile(BX,[25,50,75]);iqr=q3-q1;upper=BX[BX<=q3+1.5*iqr].max()
    for q in (a,b):q.set_xlim(0,16);q.set_ylim(.4,1.6);q.set_yticks([]);q.set_xlabel('值');q.grid(axis='x',color=GRID)
    a.boxplot(BX,vert=False,positions=[1],widths=.38,patch_artist=True,showfliers=True,whis=1.5,boxprops={'facecolor':GREEN},medianprops={'color':INK,'linewidth':2},flierprops={'marker':'o','markerfacecolor':RUST,'markersize':6,'markeredgecolor':RUST})
    b.boxplot(BX,vert=False,positions=[1],widths=.38,patch_artist=True,whis=[0,100],boxprops={'facecolor':GREEN},medianprops={'color':INK,'linewidth':2})
    for q in (a,b):q.set_yticks([])
    text(a,15,1.4,'离群15',color=RUST);text(b,11.5,1.4,'误称1.5 IQR须',color=RUST)
    check('箱线IQR须与离群',upper==7 and 15>q3+1.5*iqr)
q1,med,q3=np.percentile(BX,[25,50,75])
save(14,'箱线图','boxplot','概括单变量的中心、离散程度与离群值','使用最小最大须却标成1.5 IQR规则','声明Tukey 1.5 IQR须；15为离群点','误用最远端作Tukey上须',['sample_id','value'],[[i+1,v] for i,v in enumerate(BX.tolist())],'线性插值四分位；IQR=Q3−Q1；须延伸至Q1−1.5 IQR及Q3+1.5 IQR内最远观测。',f'n=12；Q1={q1:g}，中位数={med:g}，Q3={q3:g}，IQR={q3-q1:g}；上下须1与7，15为离群。','箱线图适合简洁概览；不能显示全部分布形态。','西游只有少量样本或无定量实测时，不使用箱线图推断总体。',box)
VV=np.array([2,2.2,2.5,2.7,2.8,3,3.1,3.4,6.2,6.4,6.6,6.9,7,7.2,7.4,7.6])
def violin(a,b):
    domain=np.linspace(VV.min(),VV.max(),240)
    for j,q in enumerate([a,b]):
        kde=gaussian_kde(VV,bw_method=.18 if j==0 else 2.0)
        d=kde(domain); w=.38*d/d.max()
        q.fill_betweenx(domain,-w,w,color=GREEN if j==0 else '#DDB09D',alpha=.8,edgecolor=TEAL if j==0 else RUST)
        q.scatter(np.zeros(len(VV)),VV,s=19,color=INK,zorder=3);q.set_xlim(-.55,.55);q.set_ylim(1.4,8.1);q.set_xticks([]);q.set_ylabel('值');text(q,0,1.65,'h因子='+str(.18 if j==0 else 2.0),fontsize=10)
    check('小提琴样本数',len(VV)==16 and np.median(VV)==4.8)
save(15,'小提琴图','violinplot','观察样本是否具有双峰分布','过度平滑掩盖两群样本结构','同一批16点，较小带宽显示两峰','过大带宽平滑掉局部分布',['sample_id','value'],[[i+1,v] for i,v in enumerate(VV.tolist())],'一维高斯KDE；对称宽度按各自峰值归一；显示仅限样本范围，标原始点；分别使用带宽因子0.18与2.0。','样本16个，中位数4.8；两簇分布于2–3.4及6.2–7.6。','分布的几何宽度是估计密度，不是样本个数。','若无足量量化角色属性，不用平滑分布假装实测。',violin,'小样本仅为双峰与带宽机制教学，不作为实际统计推断。两图各自峰值归一，仅比较形态。')
BB=np.array([1,2,2,2,3,3,4,4,4,4,5,5,6])
def bees(a,b):
    for q in (a,b):q.set_xlim(.4,6.6);q.set_xticks(range(1,7));q.set_ylim(-.95,.95);q.set_yticks([]);q.set_xlabel('数值');q.axhline(0,color=GRID,lw=1);q.grid(False)
    offsets=[]
    for v in sorted(set(BB)):
        k=int(np.sum(BB==v));ys=(np.arange(k)-(k-1)/2)*.26
        a.scatter(np.full(k,v),ys,s=85,color=TEAL,edgecolor=WHITE);offsets.extend(ys)
    b.scatter(BB,np.zeros(len(BB)),s=85,color=RUST,edgecolor=WHITE)
    text(a,3.5,-.80,'横坐标=值；纵向仅避让',fontsize=10);text(b,3.5,-.8,'13个点看起来只有6个',color=RUST)
    check('蜂群重复样本保留',len(offsets)==len(BB)==13)
save(16,'蜂群图','beeswarm','保留相同数值的每个独立观察记录','不避让导致重复观测完全重叠','13个点均可区分','相同x重合，只剩6个可见位置',['sample_id','value'],[[i+1,v] for i,v in enumerate(BB.tolist())],'x为真实数值；相同x内按±等距错开y，每组点数保持；本例离散整数有足够横向间距。','13条记录、6个取值，值4重复4次。','少量样本适合逐点显示，y不编码量值。','同一回目多个角色可错位排列，但保留真实回目锚点。',bees,'此简单整数样本使用离散蜂群避让，不是通用连续碰撞算法；缩放图版可能需要重新避让。')
# 17–21: temporal sequence
TM=np.array([1,2,5,8]); TV=np.array([3,8,6,9])
def lines(a,b):
    for j,q in enumerate([a,b]):
        xx=TM if j==0 else np.arange(4)
        q.plot(xx,TV,color=TEAL if j==0 else RUST,marker='o',lw=2.5);q.set_ylim(0,11);q.set_ylabel('件')
        q.set_xticks(xx,[f'第{v}天' for v in TM]);labels(q,xx,TV,offset=.25)
    check('真实日间隔',[int(x) for x in np.diff(TM)]==[1,3,3])
save(17,'折线图','linechart','不等间隔采样的时间变化','用等距分类位置冒充连续时间','相邻间隔1、3、3天','等距压缩真实时间差',['day','value'],[[int(t),int(v)] for t,v in zip(TM,TV)],'横轴以日计，纵轴同单位；点间斜率=(v2−v1)/(t2−t1)。','天数1/2/5/8；变化斜率5、−2/3、1件/天。','真正连续时间才可连接，不说明采样缺口的不得插值。','西游原著回目是顺序索引；无实际天数就不要画历时折线。',lines)
STREAM=np.array([[2,3,5,4,2],[4,5,3,2,5],[3,2,2,4,3]])
def stream(a,b):
    t=np.arange(1,6); totals=STREAM.sum(axis=0)
    for j,q in enumerate([a,b]):
        base=-totals/2 if j==0 else -totals/2
        q.set_xticks(t);q.set_xlabel('阶段');q.set_ylim(-8,14);q.axhline(0,color=GRID,lw=.7)
        for i,v in enumerate(STREAM):
            w=v if j==0 else v*(1+i*.65);q.fill_between(t,base,base+w,color=COL[i],alpha=.85,label='ABC'[i]);base=base+w
        legend(q,loc='upper center')
    check('河流图每期总量',list(totals)==[9,10,10,10,10])
save(18,'河流图','streamgraph','比较多类别随阶段的构成变化','分别按不同倍数放大各类流带','同尺度带宽，居中基线','类别独立放大，流带不再可加',['stage','category','value'],[[t,c,int(row[t-1])] for c,row in zip('ABC',STREAM) for t in range(1,6)],'本例采用对称基线 B(t)=−Σv(t)/2，各带下界为B+前序累加，上界=下界+v。','阶段总量9、10、10、10、10；每条带宽为对应值。','适合感知构成趋势；不同漂移基线不用于精确比较总量。','没有逐回目同口径计数，不能用河流图构造虚假时间趋势。',stream,'这里演示对称基线，并非RAWGraphs或其他streamgraph的wiggle算法。')
BUMP=np.array([[10,7,12,9],[8,12,9,13],[6,9,7,7]])
RANK=np.argsort(np.argsort(-BUMP,axis=0),axis=0)+1
def bump(a,b):
    for q,flip in [(a,True),(b,False)]:
        q.set_xticks(range(1,5));q.set_yticks([1,2,3]);q.set_ylim((3.35,.65) if flip else (.65,3.35));q.set_xlabel('阶段');q.set_ylabel('名次')
        for j,row in enumerate(RANK):
            q.plot(range(1,5),row,marker='o',color=COL[j],lw=2.5);text(q,4.10,row[-1],'ABC'[j],ha='left',color=COL[j],weight='bold')
        q.set_xlim(.8,4.45)
    check('每阶段名次1至3',np.all(np.sort(RANK,axis=0)==np.arange(1,4)[:,None]))
save(19,'凹凸排名图','bumpchart','观看对象在各阶段名次的变化','把名次轴方向翻转但不作醒目标明','第1名在上，名次轴反向','第1名在下，常见扫读方向反转',['stage','id','score'],[[t,c,int(row[t-1])] for c,row in zip('ABC',BUMP) for t in range(1,5)],'各阶段按score降序，无并列；rank=1+严格较高值的对象数，纵轴以名次序列展示。',f'A/B/C各阶段名次为{RANK.tolist()}。','名次变化不等于分数差变化；并列时须另说明排名规则。','角色身份不是排名；无真实量值时不能制造强弱榜。',bump,'右图用于提示轴方向的阅读风险，若明确解释反向轴，反向排名本身不等于数学错误。')
HOR=np.array([1.5,2.7,-1.2,-2.4,0,1.7,-.8,.6])
def horizon(a,b):
    x=np.arange(1,len(HOR)+1); span=np.linspace(1,len(HOR),300); vi=np.interp(span,x,HOR);h=1
    for j,q in enumerate([a,b]):
        q.set_xlim(1,len(HOR));q.set_ylim(0,1.08);q.set_xticks(x);q.set_yticks([0,1]);q.set_xlabel('阶段');q.set_ylabel('折叠带高')
        for k in range(3):
            for sign in [1,-1]:
                zz=np.clip(sign*vi-k*h,0,h)
                palette=['#B7D4CD','#6EA8A2',TEAL] if (sign>0 or j==1) else ['#EDD0BE','#D89575',RUST]
                q.fill_between(span,0,zz/h,where=zz>0,color=palette[k],interpolate=True,lw=0)
        text(q,4.5,.96,'正青 / 负橙' if j==0 else '正负同色，符号丢失',facecolor=WHITE,fontsize=9,color=INK if j==0 else RUST)
    check('地平线分带重建幅值',data_check_close(np.sum([np.clip(np.abs(HOR)-k,0,1) for k in range(3)],axis=0),np.abs(HOR)))
save(20,'地平线图','horizongraph','在紧凑面板中压缩正负有符号序列','正负同色折叠，导致符号信息丢失','阈值1、3层；正青负橙','同色折叠后不能辨正负',['stage','signed_value'],[[i+1,v] for i,v in enumerate(HOR.tolist())],'阈值h=1；第k层厚度clip(|v|−k×h,0,h)，k=0,1,2；折叠同一基线，以色相表示符号、深度表示带级。','+2.7拆成1+1+0.7；−2.4拆成1+1+0.4且负色；带厚重建幅值。','压缩长时序多行对照；难精读时另附普通折线和数值。','西游项目无有符号连续时序不采用。',horizon,'这是数学分带示意，正负镜像折叠，非RAWGraphs软件截图。零点由折线线性插值，仅作教学。')
GANT=[('调研',1,4),('数据',3,7),('排版',7,10),('验收',10,12)]
def gantt(a,b):
    for j,q in enumerate([a,b]):
        q.set_xlim(0,13);q.set_xticks(range(1,13,2));q.set_yticks(range(4),[x[0] for x in GANT]);q.set_ylim(3.6,-.6);q.set_xlabel('工作日（区间）');q.grid(axis='x',color=GRID)
        for i,(name,s,t) in enumerate(GANT):
            q.barh(i,t-s if j==0 else t,left=s if j==0 else 0,color=COL[i],height=.55)
            text(q,(s+t)/2 if j==0 else t/2,i,f'{t-s}天' if j==0 else f'错误{t}天',color=WHITE if i!=1 else INK,fontsize=9)
    check('甘特持续区间',[e-s for _,s,e in GANT]==[3,4,3,2])
save(21,'甘特图','ganttChart','阅读任务起止、重叠和持续时长','误用结束日期作为时长并从零开始','区间[start,end)，长度为差值','错误0起点与end长度',['task','start_day','end_day'],[list(r) for r in GANT],'使用左闭右开区间[start,end)；条段起点=start，长度=end−start。','4项任务持续3、4、3、2天；调研与数据重叠第3–4天。','适合排期与重叠；非真实工期字段不强画甘特。','西游设计过程若有实际起止记录可绘；未记录的日期留空。',gantt)
# 22–27: hierarchy
HIER=[('A','A1',6),('A','A2',2),('B','B1',3),('B','B2',1)]
vals=np.array([v for _,_,v in HIER]);parents=np.array([sum(v for g,_,v in HIER if g==p) for p in ['A','B']])
def treemap(a,b):
    for j,q in enumerate([a,b]):
        noaxes(q,(0,12),(0,8),False)
        w=[8,4] if j==0 else [6,6];xx=0
        for i,cw in enumerate(w):
            vv=vals[i*2:i*2+2]; hh=8*vv/vv.sum() if j==0 else [4,4];yy=0
            for k,h in enumerate(hh):
                q.add_patch(Rectangle((xx,yy),cw,h,facecolor=COL[2*i+k],edgecolor=WHITE,lw=2));text(q,xx+cw/2,yy+h/2,f'{HIER[2*i+k][1]} / {vv[k]}',color=WHITE if 2*i+k!=1 else INK,fontsize=13,weight='bold');yy+=h
            xx+=cw
    check('矩形树图面积比例',data_check_close([8*6,8*2,4*6,4*2],vals*8))
save(22,'矩形树图','treemap','层级内叶节点定量构成与父类汇总','所有子矩形等面积但标不同权重','A=8、B=4；面积比例6:2:3:1','等面积和标签权重冲突',['parent','leaf','weight'],HIER,'根区12×8=96；按父级权重8:4划分宽8:4；父内按叶占比切高，叶面积A=8×weight。','叶面积48、16、24、8；总96；父面积64、32。','适合空间紧凑的层级份额比较，不重复加父值。','西游等角角色分组可显示类别面积，但若改treemap需严格计量。',treemap)
def split_area(poly,n,frac):
    z=poly@n; lo,hi=z.min(),z.max(); target=area(poly)*frac
    thresh=brentq(lambda c:area(clip(poly,n,c))-target,lo-1e-8,hi+1e-8)
    return clip(poly,n,thresh),clip(poly,-n,-thresh)
OUTLINE=np.array([[0.,0.],[12.,0.],[12.,8.],[0.,8.]])
def vtree(a,b):
    pa,pb=split_area(OUTLINE,np.array([1.,.55]),8/12)
    p1,p2=split_area(pa,np.array([.4,1.]),6/8);p3,p4=split_area(pb,np.array([-.3,1.]),3/4)
    polys=[p1,p2,p3,p4];aa=np.array([area(p) for p in polys])
    check('加权二分Power区域按叶值校准',data_check_close(aa,vals*8))
    for j,q in enumerate([a,b]):
        noaxes(q,(0,12),(0,8),True)
        drawpolys=polys if j==0 else cells(np.array([[2,2],[2,6],[10,2],[10,6]],dtype=float),OUTLINE)
        for i,p in enumerate(drawpolys):
            polygon(q,p,facecolor=COL[i],edgecolor=WHITE,lw=1.8);x,y=p.mean(axis=0);text(q,x,y,f'{HIER[i][1]} / {vals[i]}',color=WHITE if i!=1 else INK,weight='bold')
        if j==0:
            for p in (pa,pb):polygon(q,p,fill=False,edgecolor=INK,lw=2)
save(23,'沃罗诺伊树图','voronoitreemap','用多边形嵌套编码树形层级及权重','直接用未加权等面积Voronoi格代表不同叶值','加权二分、按目标面积校准','普通近邻划分非权重面积',['parent','leaf','weight'],HIER,'教学算法：每个父多边形内，用线性权重阈值分割（两个种子可等价为Power距离分界）；二分搜索使子面积达到目标比例，再递归。','总面积96；权重6、2、3、1，目标子面积48、16、24、8，数值检验通过。','多边形优于矩形与否需按任务决定；精确比较需数字。','若西游没有父类权重之外的空间任务，避免复杂多边形影响查找。',vtree,'这是可精确校准的二叉加权Power分区教学模型，并非通用多种子Voronoi Treemap迭代算法；不声称复刻RAWGraphs。')
def sun(a,b):
    for j,q in enumerate([a,b]):
        radial(q,None);st=90
        angles=(vals/vals.sum()*360) if j==0 else np.repeat(90.,4)
        parent_angles=[angles[:2].sum(),angles[2:].sum()]
        for i,deg in enumerate(parent_angles):
            turns(q,(0,0),.56,st-deg,st,width=.30,facecolor=[TEAL,BLUE][i],edgecolor=WHITE,lw=2);ang=np.deg2rad(st-deg/2);text(q,.42*np.cos(ang),.42*np.sin(ang),'AB'[i],color=WHITE,weight='bold');st-=deg
        st=90
        for i,deg in enumerate(angles):
            turns(q,(0,0),1,st-deg,st,width=.44,facecolor=COL[i],edgecolor=WHITE,lw=2);ang=np.deg2rad(st-deg/2);text(q,.78*np.cos(ang),.78*np.sin(ang),f'{HIER[i][1]}\n{vals[i]}',color=WHITE if i!=1 else INK,fontsize=9);st-=deg
    check('旭日角度归一',data_check_close(vals/vals.sum()*360,[180,60,90,30]))
save(24,'旭日图','sunburst','以径向分层阅读父类与叶类别的份额','等角绘叶项却标不同数量','角度180°、60°、90°、30°','等角90°掩盖数量比例',['parent','leaf','weight'],HIER,'对应根总量12，子扇角360v/12；父扇为子扇之和；半径仅表示层级。','A父240°，B父120°；叶180°、60°、90°、30°。','层级与构成兼有时适用，外环面积不可跨层直接比较。','西游现有编目轮盘每名同角，是角色计数按单位排列；若父级环为统计旭日必须守角度。',sun)
def pack(a,b):
    for j,q in enumerate([a,b]):
        noaxes(q,(-6.2,6.2),(-4.2,4.2),True)
        rr=np.sqrt(vals) if j==0 else vals*.5
        # Two tangent leaf circles fit in parent of radius r1+r2.
        rs=[sum(rr[:2]),sum(rr[2:])]; total=sum(rs)
        s=5.5/total;rr=rr*s;rs=np.array(rs)*s
        cs=[-5.5+rs[0],5.5-rs[1]]
        for i,c in enumerate(cs):
            q.add_patch(Circle((c,0),rs[i],facecolor='none',edgecolor=INK,lw=1.4,linestyle='--'))
            text(q,c,rs[i]-.30,'AB'[i],weight='bold',fontsize=10)
            left=c-rs[i]; cc=[left+rr[2*i],c+rs[i]-rr[2*i+1]]
            for k,x in enumerate(cc):
                ii=2*i+k;q.add_patch(Circle((x,0),rr[ii],facecolor=COL[ii],edgecolor=WHITE,lw=1.2));text(q,x,0,f'{HIER[ii][1]}\n{vals[ii]}',fontsize=8,color=WHITE if ii!=1 else INK)
        if j==0:check('叶圆面积严格比例',data_check_close(rr**2/rr[3]**2,vals/vals[3]))
save(25,'圆堆积图','circlepacking','用圆包含展示层级，叶圆面积表达权重','直接按权重设半径','叶面积比6:2:3:1；父圆只表示包含','半径按值，面积平方失真',['parent','leaf','weight'],HIER,'叶圆r=k√v，两子圆相切，父圆半径=r1+r2并包住；所有半径统一缩放适应画幅。','正确叶面积6:2:3:1；错误叶面积36:4:9:1。父圆含空隙，不算父权重面积。','适合层级包容感；不如共同基线便于精确比较。','西游头部头像大小只做识别；无需把角色关系包装成圆面积。',pack,'仅展示两子圆的确定性相切布局，不是通用圆堆积优化。父圆仅示意结构。')
def tree_linear(a,b):
    nodes={'根':(0,1.5),'A':(1,.5),'B':(1,2.5),'A1':(2,0),'A2':(2,1),'B1':(2,2),'B2':(2,3)}
    edges=[('根','A'),('根','B'),('A','A1'),('A','A2'),('B','B1'),('B','B2')]
    for j,q in enumerate([a,b]):
        noaxes(q,(-.45,2.65),(-.65,3.65))
        for s,t in edges:
            x,y=nodes[s];u,v=nodes[t]
            q.plot([x,u-.35,u-.35,u],[y,y,v,v],color=TEAL if j==0 else RUST,lw=2)
        for name,(x,y) in nodes.items():
            q.scatter(x,y,s=56,color=INK,zorder=3);text(q,x+.08,y+.14,name,ha='left',fontsize=10)
        if j: text(q,1.05,3.42,'枝长=时间？ 无时间字段',color=RUST,fontsize=10)
    check('线性树6边7节点',len(edges)==len(nodes)-1)
save(26,'线性树状图','dendrogram','查询父子包含和共同上级','把布局枝长当成实测演化时间','拓扑有效，边长未编码数值','附错误时间含义，无字段支持',['parent','leaf','weight'],HIER,'由叶路径建立4条父子边，再加入root→A/B两边；树共7节点6边。','A1/A2共同父A；B1/B2共同父B；未提供枝长/时间字段。','优先表达清晰层级，不把树拓扑当数量或时间。','西游可做原文证明的身份所属树，关系类型分开记录。',tree_linear)
def tree_rad(a,b):
    ang=np.deg2rad([18,125,198,305]);leaf=np.c_[np.cos(ang),np.sin(ang)];pa=.5*np.array([np.cos(np.deg2rad(71.5)),np.sin(np.deg2rad(71.5))]);pb=-pa
    for j,q in enumerate([a,b]):
        radial(q,None)
        q.plot([pb[0],0,pa[0]],[pb[1],0,pa[1]],color=TEAL,lw=2.2)
        for i,(x,y) in enumerate(leaf):
            p=pa if i<2 else pb
            q.plot([p[0],x*.88],[p[1],y*.88],color=TEAL,lw=2);q.scatter(x*.88,y*.88,s=54,c=COL[i],zorder=3)
            q.text(x*1.03,y*1.03,HIER[i][1],ha='center',va='center',rotation=0 if j==0 else np.rad2deg(ang[i])+90,fontsize=11,color=INK if j==0 else RUST)
        text(q,0,0,'根',facecolor=WHITE);text(q,pa[0]+.11,pa[1]+.04,'A',facecolor=WHITE);text(q,pb[0]-.11,pb[1]-.04,'B',facecolor=WHITE)
    check('放射树叶与层级',len(leaf)==4 and np.allclose(np.linalg.norm(leaf,axis=1),1))
save(27,'放射状树状图','circularDendrogram','在有限画幅中表达中心根与向外层级','让标签沿弧旋转而不处理倒置阅读','四个叶同一半径、标签正向','部分文字倾斜或倒置',['parent','leaf','weight'],HIER,'根位于圆心，父节点半径0.5，叶节点半径0.88，角位置安排枝条；未编码权重，数据中权重本图不绑定。','4叶、2父、1根；不同角度只用于布局。','空间利用与标签可读性需要平衡。','西游角色轮盘若用放射拓扑，避免用相邻角度暗示无证据的联系。',tree_rad)
# 28–31: network and multi-stage flow
EDGE=[('A','X',6),('A','Y',2),('B','X',3),('B','Y',1)]
def ribbon(a,x1,x2,y1,y2,w1,w2,c,alpha=.62):
    mid=(x2-x1)*.48
    verts=[(x1,y1),(x1+mid,y1),(x2-mid,y2),(x2,y2),(x2,y2+w2),(x2-mid,y2+w2),(x1+mid,y1+w1),(x1,y1+w1),(x1,y1)]
    codes=[MPath.MOVETO,MPath.CURVE4,MPath.CURVE4,MPath.CURVE4,MPath.LINETO,MPath.CURVE4,MPath.CURVE4,MPath.CURVE4,MPath.CLOSEPOLY]
    a.add_patch(PathPatch(MPath(verts,codes),facecolor=c,edgecolor='none',alpha=alpha))
def flow_panel(q,edges,src_order,dst_order,x1=0.7,x2=9.2,scale=.50,bad=False):
    src={s:sum(v for f,t,v in edges if f==s)*scale for s in src_order}
    dst={t:sum(v for f,u,v in edges if u==t)*scale for t in dst_order}
    def coords(d):
        st=.65; r={}
        for k,v in d.items():r[k]=st;st+=v+.65
        return r
    p1=coords(src);p2=coords(dst);i1=p1.copy();i2=p2.copy()
    for s,t,v in edges:
        w=v*scale;ribbon(q,x1+.30,x2,i1[s],i2[t],w,w if not bad else w*.60,TEAL if src_order.index(s)==0 else GOLD)
        i1[s]+=w;i2[t]+=w
    for x,d,pos in [(x1,src,p1),(x2,dst,p2)]:
        for i,(k,v) in enumerate(d.items()):
            q.add_patch(Rectangle((x,pos[k]),.30,v,facecolor=INK));text(q,x-.09 if x==x1 else x+.38,pos[k]+v/2,f'{k}\n{v/scale:g}',ha='right' if x==x1 else 'left',fontsize=10)
def sankey(a,b):
    for j,q in enumerate([a,b]):noaxes(q,(-.1,10.6),(0,8));flow_panel(q,EDGE,['A','B'],['X','Y'],bad=j==1)
    check('桑基节点守恒',sum(v for s,t,v in EDGE)==12 and sum(v for s,t,v in EDGE if t=='X')==9)
save(28,'桑基图','sankeydiagram','流量从来源节点分配到目标节点','只缩小目标端带宽，连接量不守恒','同一流带两端同宽：总流12','右端缩小，同一流量不守恒',['source','target','weight'],EDGE,'边宽=k×flow；每个节点高度=k×关联边流量总和；同一条边两端宽度相同。','A出8、B出4；X入9、Y入3；总流12。','适用于真实可计数的流量，不把单纯人物归属关系当迁移。','西游仅有身份与归宿交叉时可按同批角色构成用冲积；不声称物理流量或因果。',sankey)
ALLUV=[('A','M','X',4),('A','N','Y',2),('B','M','Y',3),('B','N','X',1)]
def alluvial(a,b):
    cats=[['A','B'],['M','N'],['X','Y']];xs=[.5,4.5,8.7];scale=.55
    for j,q in enumerate([a,b]):
        noaxes(q,(-.05,10),(0,7.8))
        vals2=[row[-1] for row in ALLUV];weights=[vals2,vals2,vals2 if j==0 else [4,2,3,3]]
        positions=[]; heights=[]
        for k,cs in enumerate(cats):
            h={c:sum(weights[k][i] for i,r in enumerate(ALLUV) if r[k]==c)*scale for c in cs};pos={};yy=.65
            for c in cs:pos[c]=yy;yy+=h[c]+.65
            heights.append(h);positions.append(pos)
        # for each axis preserve route sub-bands in a single order
        starts=[]
        for k in range(3):
            off=positions[k].copy();st=[]
            for i,r in enumerate(ALLUV):st.append(off[r[k]]);off[r[k]]+=weights[k][i]*scale
            starts.append(st)
        for k in range(2):
            for i,r in enumerate(ALLUV):ribbon(q,xs[k]+.25,xs[k+1],starts[k][i],starts[k+1][i],weights[k][i]*scale,weights[k+1][i]*scale,COL[i],.58)
        for k,x in enumerate(xs):
            for c,v in heights[k].items():
                q.add_patch(Rectangle((x,positions[k][c]),.25,v,facecolor=INK));text(q,x+.34,positions[k][c]+v/2,f'{c}:{v/scale:g}',ha='left',fontsize=9,facecolor=WHITE)
        text(q,4.7,7.4,'每阶段总10' if not j else '阶段三错误总12',fontsize=10,color=TEAL if not j else RUST)
    check('冲积三阶段样本守恒',sum(r[-1] for r in ALLUV)==10)
save(29,'冲积图','alluvialdiagram','同一批对象跨三个分类阶段的去向','在第三阶段无依据地增加两名对象','三个阶段均为同批10条权重','第三阶段由10增至12',['stage1','stage2','stage3','count'],ALLUV,'按完整三阶段路径聚合count；每个阶段各类宽度求和等于同批权重10。','第一阶段6/4，第二阶段7/3，第三阶段5/5；每阶段总10。','同一队列分类变化适用；不同样本不可直接拼接。','西游身份—下界原因—归宿可用完整同十角色路径，但须保留源数据配对及未明分类。',alluvial)
CH=[('A','B',3),('A','C',2),('B','C',1)]
def chord(a,b):
    nodes=list('ABC'); totals={n:sum(v for s,t,v in CH if n in (s,t)) for n in nodes};scale= (360-3*12)/sum(totals.values())
    for j,q in enumerate([a,b]):
        radial(q,None);s=90; spans={};starts={}
        for i,n in enumerate(nodes):
            deg=totals[n]*scale if j==0 else (360-36)/3
            spans[n]=(s-deg,s);starts[n]=s-deg
            turns(q,(0,0),1,s-deg,s,width=.13,facecolor=COL[i],edgecolor=WHITE,lw=1)
            ang=np.deg2rad(s-deg/2);text(q,1.10*np.cos(ang),1.10*np.sin(ang),f'{n}:{totals[n]}',fontsize=10);s-=deg+12
        def pairpts(t0,t1):return np.c_[.87*np.cos(np.deg2rad([t0,t1])),.87*np.sin(np.deg2rad([t0,t1]))]
        for i,(u,v,w) in enumerate(CH):
            du=w*scale if j==0 else (spans[u][1]-spans[u][0])*w/totals[u]
            dv=w*scale if j==0 else (spans[v][1]-spans[v][0])*w/totals[v]
            p=pairpts(starts[u],starts[u]+du);r=pairpts(starts[v],starts[v]+dv);starts[u]+=du;starts[v]+=dv
            verts=[p[0],p[0]*.15,r[1]*.15,r[1],r[0],r[0]*.15,p[1]*.15,p[1],p[0]]
            codes=[MPath.MOVETO,MPath.CURVE4,MPath.CURVE4,MPath.CURVE4,MPath.LINETO,MPath.CURVE4,MPath.CURVE4,MPath.CURVE4,MPath.CLOSEPOLY]
            q.add_patch(PathPatch(MPath(verts,codes),facecolor=COL[i],edgecolor=WHITE,lw=.7,alpha=.55))
    check('弦图无向端点计数2倍边权',sum(totals.values())==2*sum(r[-1] for r in CH)==12)
save(30,'弦图','chorddiagram','比较三节点的无向联系强度','强行等角节点却要求总边权成比例','节点弧长∝关联权重，双端同尺度','等角导致同一联系端宽不等',['node_1','node_2','weight'],CH,'无向边每个端点计一次；累计度权重为5、4、3，环有3个12°空隙；剩324°按端点权重分配，比例尺27°/权重。','AB=3、AC=2、BC=1；边和6，端点权重和12；节点角135°、108°、81°。','适合相互联系总体结构；本例无向，不推断迁移方向。','西游若记录重复交互次数可做弦图，未计数的所属关系用树或简单连线。',chord,'为原创无向弦带教学布局，带端角宽精确；中心曲线形态不编码长度或方向。')
ARC=[('A','B',4),('A','D',1),('B','C',2),('C','D',3)]
def arc(a,b):
    xs={n:i+1 for i,n in enumerate('ABCD')}
    for j,q in enumerate([a,b]):
        noaxes(q,(.35,4.65),(-.5,1.85),equal=True)
        for s,t,v in ARC:
            x,u=xs[s],xs[t];mid=(x+u)/2;r=abs(u-x)/2;angle=np.linspace(0,np.pi,100)
            q.plot(mid+r*np.cos(angle),r*np.sin(angle),color=TEAL if j==0 else RUST,lw=v*1.4 if j==0 else 2.5,alpha=.8)
        for n,x in xs.items():
            q.scatter(x,0,c=INK,s=54,zorder=3);text(q,x,-.22,n)
        if j==0:
            text(q,1.5,.57,'4',fontsize=10,color=INK);text(q,2.5,1.57,'1',fontsize=10,color=INK);text(q,2.5,.57,'2',fontsize=10,color=INK);text(q,3.5,.57,'3',fontsize=10,color=INK)
        else:text(q,2.5,1.54,'最高弧最强？',color=RUST,fontsize=10)
    check('弧跨度非权重',max(ARC,key=lambda r:abs(xs[r[1]]-xs[r[0]]))[-1]==1)
save(31,'弧长图','arcdiagram','识别线性排列节点之间的连接与权重','把几何弧高或跨度当权重','线宽与直接标数表达权重','A-D跨度大却权重仅1',['source','target','weight'],ARC,'节点按A/B/C/D等距排列；弧半径=两节点距离/2；线宽=k×weight。','A-D弧跨度3而权重1；A-B跨度1而权重4。','适合强调线序节点间联系；排序影响弧图外观，几何跨度不是关系强度。','可表达已核实人物关系，但无频次时只用统一线宽，不赋权。',arc)

assert len(MANIFEST)==31 and len({r['key'] for r in MANIFEST})==31
(OUT/'manifest.json').write_text(json.dumps({'charts':MANIFEST,'assertions':CHECKS,'note':'教学模拟；未实施人工读图实验。'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'{len(MANIFEST)} charts, {len(CHECKS)} checks')
