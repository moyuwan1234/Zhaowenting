#!/usr/bin/env python3
"""STYLE-001 v2.0 deterministic experiment. Python 3 standard library only."""
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
S=json.loads((ROOT/'风格证据与参数.json').read_text(encoding='utf-8'))
P=S['render']
NS='{http://www.w3.org/2000/svg}'
checks=[]
def check(name,condition):
    checks.append({'check':name,'pass':bool(condition)})
    if not condition: raise AssertionError(name)
def fingerprint(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fmt(v):
    return str(int(v)) if float(v).is_integer() else f'{v:.6f}'.rstrip('0').rstrip('.')
def elem(tag,attrs,body=None):
    s='<'+tag+''.join(' '+k+'='+quoteattr(str(v)) for k,v in attrs.items())
    return s+'/>' if body is None else s+'>'+body+'</'+tag+'>'
def rect(x,y,w,h,fill,rx=0,**a):
    return elem('rect',{'x':fmt(x),'y':fmt(y),'width':fmt(w),'height':fmt(h),'rx':fmt(rx),'fill':fill,**a})
def path(d,fill,stroke=None,sw=None,**a):
    b={'d':d,'fill':fill,**a}
    if stroke: b.update({'stroke':stroke,'stroke-width':sw or P['detail_stroke'],'stroke-linecap':'round','stroke-linejoin':'round'})
    return elem('path',b)
def circle(x,y,r,fill):
    return elem('circle',{'cx':x,'cy':y,'r':r,'fill':fill})
def ellipse(x,y,rx,ry,fill):
    return elem('ellipse',{'cx':x,'cy':y,'rx':rx,'ry':ry,'fill':fill})
def label(x,y,s,size=23,weight=500,anchor='start',fill=None,**a):
    return elem('text',{'x':fmt(x),'y':fmt(y),'font-size':size,'font-weight':weight,'text-anchor':anchor,'fill':fill or P['ink'],**a},escape(s))
def icon(k,c):
    # Unit icon box 140x140, centered at (0,0); independent semantic paths.
    d=P['detail']; ink=P['ink']
    if k=='pencil':
        return path('M-12 -56 H12 V32 L0 57 L-12 32 Z',c)+rect(-12,-56,24,17,d,3)+path('M-12 32 H12 L0 57Z',d)+path('M-5 47 H5 L0 57Z',ink)+path('M0 -36V31','none',d)
    if k=='pen':
        return rect(-16,-57,32,83,c,8)+rect(-14,18,28,13,d,3)+path('M-14 31 L-21 43 L0 60 L21 43 L14 31Z',c)+circle(0,41,3,d)+path('M0 44 V58 M6 -48 V-17','none',d)
    if k=='ruler':
        return rect(-60,-16,120,32,c,5)+''.join(path(f'M{x} -16 V{y}','none',d) for x,y in [(-45,-1),(-30,-7),(-15,-1),(0,-7),(15,-1),(30,-7),(45,-1)])
    if k=='butterfly':
        return path('M-5 -7 C-22 -57 -62 -62 -64 -27 C-65 -3 -37 10 -13 13 C-57 6 -66 44 -41 53 C-22 60 -8 38 -5 18Z',c)+path('M5 -7 C22 -57 62 -62 64 -27 C65 -3 37 10 13 13 C57 6 66 44 41 53 C22 60 8 38 5 18Z',c)+ellipse(0,4,6,30,c)+circle(0,-30,7,c)+path('M-3 -34 Q-13 -49 -22 -50 M3 -34 Q13 -49 22 -50','none',c)+ellipse(-35,-22,11,5,d)+ellipse(35,-22,11,5,d)+circle(-35,29,5,d)+circle(35,29,5,d)
    if k=='beetle':
        return path('M-21 -21L-47 -37 M21 -21L47 -37 M-29 0L-56 0 M29 0L56 0 M-23 27L-48 50 M23 27L48 50','none',c,5)+ellipse(0,5,34,49,c)+circle(0,-48,15,c)+path('M-7 -58L-20 -68 M7 -58L20 -68','none',c)+path('M0 -31V49 M-28 -20 Q0 -7 28 -20','none',d)
    if k=='dragonfly':
        return path('M-5 -12 Q-33 -49 -65 -33 Q-61 -4 -4 0 M5 -12 Q33 -49 65 -33 Q61 -4 4 0 M-4 3 Q-44 0 -62 29 Q-27 38 -4 14 M4 3 Q44 0 62 29 Q27 38 4 14','none',c)+ellipse(0,16,8,38,c)+circle(-6,-25,8,c)+circle(6,-25,8,c)+path('M-6 12H6 M-6 23H6 M-5 34H5','none',d)
    if k=='lighthouse':
        return path('M-32 51H32 L21 -20H-21Z',c)+rect(-45,51,90,9,c,2)+rect(-27,-32,54,11,c,2)+rect(-17,-53,34,22,c,2)+path('M-23 -53L0 -68L23 -53Z',c)+rect(-10,-48,20,11,d,1)+path('M-25 7 H25 M-28 26H28','none',d,5)+rect(-6,34,12,17,d,2)
    if k=='water_tower':
        return path('M-21 8L-35 59 M21 8L35 59 M-24 39L27 13 M24 39L-27 13','none',c,6)+rect(-36,-35,72,45,c,11)+path('M-41 -34 Q0 -66 41 -34Z',c)+path('M-31 -17H31 M-30 2H30','none',d)+rect(-40,57,13,5,c,1)+rect(27,57,13,5,c,1)
    if k=='cabin':
        return path('M-62 50L0 -60L62 50Z',c)+path('M-49 42L0 -43L49 42','none',d)+rect(-10,17,20,33,d,1)+rect(-8,-11,16,16,d,2)+path('M0 -11V5 M-8 -3H8','none',c)+rect(30,-18,10,24,c,2)
    raise ValueError(k)
def svg(w,h,body,bg):
    return elem('svg',{'xmlns':'http://www.w3.org/2000/svg','viewBox':f'0 0 {w} {h}','width':w,'height':h},rect(0,0,w,h,bg)+elem('g',{'font-family':'Noto Sans CJK SC, Microsoft YaHei, sans-serif'},body))+'\n'
def render_theme(case,orientation):
    w,h=P[orientation]; m=P['margin']; g=P['gap']; top=124
    body=label(m,66,case['theme']+'图鉴',36,700)+label(w-m,63,'STYLE-001 / '+case['id'],16,500,'end')+label(m,97,'同级物象 · 非统计示意',17,400)
    landscape=orientation=='landscape'
    cw=(w-2*m-2*g)/3 if landscape else w-2*m
    ch=h-top-m if landscape else (h-top-m-2*g)/3
    for i,(key,cn,en) in enumerate(case['items']):
        x=m+i*(cw+g) if landscape else m
        y=top if landscape else top+i*(ch+g)
        color=P['accent'] if i==1 else P['primary']
        cx=x+cw/2 if landscape else x+cw*.33
        cy=y+ch*.47 if landscape else y+ch/2
        box=P['peer_icon_box']; k=box/140
        card=rect(x,y,cw,ch,P['panel'],P['panel_radius'],**{'data-role':'card','data-index':i})
        subject=elem('g',{'data-subject':key,'data-color-role':'accent' if i==1 else 'primary','data-box':box,'transform':f'translate({fmt(cx)} {fmt(cy)}) scale({fmt(k)})'},icon(key,color))
        if landscape: txt=label(cx,y+ch*.8,cn,28,600,'middle')+label(cx,y+ch*.8+28,en,14,400,'middle')
        else: txt=label(x+cw*.56,cy,cn,27,600)+label(x+cw*.56,cy+28,en,15)
        body+=card+subject+txt
    return svg(w,h,body,P['ground'])
def render_chart(mode):
    D=S['chart_data']; w,h=900,600
    bg,ink,bar,grid=('#FFFFFF','#333333','#858585','#DDDDDD') if mode=='neutral' else (P['ground'],P['ink'],P['primary'],'#D0D9CC')
    body=label(44,65,D['title'],36,700,fill=ink)+label(44,98,'构造教学数据 · 单位：'+D['unit'],18,400,fill=ink)
    x0=180; usable=620; axis_y=484; ticks=range(0,D['axis_max']+1,2)
    for v in ticks:
        x=x0+usable*v/D['axis_max']
        body+=path(f'M{fmt(x)} 137 V{axis_y}','none',grid,1)+label(x,513,str(v),18,400,'middle',ink,**{'data-tick':v})
    body+=path(f'M{x0} 137V{axis_y}H{x0+usable}','none',ink,2)
    for i,(name,value) in enumerate(zip(D['labels'],D['values'])):
        y=160+i*100
        bar_w=usable*value/D['axis_max']
        body+=label(x0-18,y+34,name,24,500,'end',ink,**{'data-name':name})+rect(x0,y,bar_w,56,bar,0,**{'data-role':'bar','data-value':value,'data-label':name})+label(x0+bar_w+14,y+35,str(value),24,700,fill=ink,**{'data-value-label':value})
    body+=label(44,565,'只变颜色；相同零点、数值、单位、图形长度和字体',17,400,fill=ink)
    return svg(w,h,body,bg)
def keys_and_types(obj,path=''):
    if isinstance(obj,dict): return {path:'object'}|{k:v for n,x in obj.items() for k,v in keys_and_types(x,path+'/'+n).items()}
    if isinstance(obj,list): return {path:'array',**{path+'/'+str(i):type(x).__name__ for i,x in enumerate(obj)}}
    return {path:type(obj).__name__}
def parse(xml): return ET.fromstring(xml)
def format_sig(root):
    return [(c.tag,tuple(sorted((k,v) for k,v in c.attrib.items() if k not in {'fill','stroke'})),c.text or '') for c in root.iter()]
def main():
    zh=json.loads((ROOT/'02-同源母版'/'zh.json').read_text()); en=json.loads((ROOT/'02-同源母版'/'en.json').read_text())
    check('four top-level sections',list(zh)==['metadata','fixed_style','adaptation','theme'])
    check('bilingual key/type paths',keys_and_types(zh)==keys_and_types(en))
    check('all 16 canonical style fields',list(zh['fixed_style'])==[f['key'] for f in S['fields']] and len(S['fields'])==16)
    check('both style projections match canonical source',all(zh['fixed_style'][f['key']]==f['zh'] and en['fixed_style'][f['key']]==f['en'] for f in S['fields']))
    check('all placeholders and language-independent metadata align',zh['theme']==en['theme'] and zh['metadata']['style_id']==en['metadata']['style_id']==S['id'] and zh['metadata']['version']==en['metadata']['version']==S['version'])
    reports=[]; fixed=fingerprint({'fields':S['fields'],'render':P,'locked_data':S['locked_data']})
    for case in S['themes']:
        for orientation in ('landscape','portrait'):
            name=case['id']+'-'+orientation+'.svg'
            xml=render_theme(case,orientation); (OUT/name).write_text(xml,encoding='utf-8');r=parse(xml)
            cards=[n for n in r.iter(NS+'rect') if n.get('data-role')=='card'];subjects=[n for n in r.iter(NS+'g') if n.get('data-subject')]
            check(name+': three equal cards',len(cards)==3 and len({(x.get('width'),x.get('height'),x.get('rx')) for x in cards})==1)
            check(name+': target slots exactly match', [n.get('data-subject') for n in subjects]==[x[0] for x in case['items']])
            check(name+': accent role fixed', [n.get('data-color-role') for n in subjects]==['primary','accent','primary'])
            check(name+': equal icon slots',all(float(n.get('data-box'))==P['peer_icon_box'] for n in subjects) and len(subjects)==3)
            check(name+': exact source palette subset', {v.upper() for n in r.iter() for k,v in n.attrib.items() if k in ('fill','stroke') and v.startswith('#')} <= {v.upper() for v in P.values() if isinstance(v,str) and v.startswith('#')})
            w,h=P[orientation];check(name+': viewbox',r.attrib['viewBox']==f'0 0 {w} {h}')
            check(name+': cards in bounds',all(float(x.get('x'))>=0 and float(x.get('y'))>=0 and float(x.get('x'))+float(x.get('width'))<=w+1e-5 and float(x.get('y'))+float(x.get('height'))<=h+1e-5 for x in cards))
            if case['id']!='D01': check(name+': no old subject identifiers',not ({n.get('data-subject') for n in subjects}&set(S['forbidden_source_subjects'])))
            reports.append({'file':name,'format':orientation,'style_contract_sha256':fixed,'theme_ids':[n.get('data-subject') for n in subjects],'cards':3})
    D=S['chart_data'];charts=[]
    for mode in ('neutral','styled'):
        name='DATA-'+mode+'.svg';xml=render_chart(mode); (OUT/name).write_text(xml,encoding='utf-8');r=parse(xml);charts.append(r)
        bars=[n for n in r.iter(NS+'rect') if n.get('data-role')=='bar']
        check(name+': source order and category', [n.get('data-label') for n in bars]==D['labels'])
        check(name+': recover exact values from bar lengths', all(math.isclose(float(n.get('width'))/620*D['axis_max'],v,rel_tol=0,abs_tol=1e-5) and int(n.get('data-value'))==v for n,v in zip(bars,D['values'])) and len(bars)==len(D['values']))
        check(name+': common zero',all(float(n.get('x'))==180 for n in bars))
        check(name+': ticks unchanged',[int(n.get('data-tick')) for n in r.iter(NS+'text') if n.get('data-tick') is not None]==list(range(0,D['axis_max']+1,2)))
        check(name+': visible labels equal source',[int(n.text) for n in r.iter(NS+'text') if n.get('data-value-label') is not None]==D['values'])
        check(name+': unit visible',any((D['unit'] in (n.text or '')) and '单位' in (n.text or '') for n in r.iter(NS+'text')))
    check('DATA paired full SVG signature identical except fill/stroke',format_sig(charts[0])==format_sig(charts[1]))
    result={'validation':'deterministic structural checks, not human or model scores','style_contract_sha256':fixed,'source_chart_sha256':fingerprint(D),'passed':len(checks),'checks':checks,'outputs':reports}
    (OUT/'验证报告.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(checks)} structural assertions passed; 8 SVG files.')
if __name__=='__main__': main()
