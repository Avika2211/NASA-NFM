"""Generate the editable graph and publication PNG from the same node list."""
import xml.etree.ElementTree as E
from pathlib import Path
import subprocess,os
os.chdir(Path(__file__).parent)
W,H=1200,490
svg=E.Element('svg',xmlns='http://www.w3.org/2000/svg',width='120mm',height='49mm',viewBox='0 0 1200 490')
doc=E.Element('mxfile');r=E.SubElement(E.SubElement(E.SubElement(doc,'diagram',name='Checkpoint synthesis'),'mxGraphModel',pageWidth='1200',pageHeight='490'),'root')
E.SubElement(r,'mxCell',id='0');E.SubElement(r,'mxCell',id='1',parent='0')
navy='#163653';teal='#006B64';rust='#92391F';blue='#EAF2F9';green='#E4F5EF';sand='#FFF1E5'
def cell(x,y,w,h,style,v=''):
 c=E.SubElement(r,'mxCell',id=str(len(r)),parent='1',vertex='1',style=style,value=v)
 E.SubElement(c,'mxGeometry',{'x':str(x),'y':str(y),'width':str(w),'height':str(h),'as':'geometry'})
def text(x,y,v,c=navy,s=29,w=340):
 t=E.SubElement(svg,'text',{'x':str(x),'y':str(y),'font-family':'Liberation Sans','font-size':str(s),'text-anchor':'middle','fill':c});t.text=v
 cell(x-w/2,y-s,w,s*1.25,'text;html=0;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=%s;fontColor=%s;strokeColor=none;fillColor=none;'%(s,c),v)
def box(x,y,w,h,c=navy,b=blue):
 E.SubElement(svg,'rect',x=str(x),y=str(y),width=str(w),height=str(h),rx='15',fill=b,stroke=c,**{'stroke-width':'3'})
 cell(x,y,w,h,'rounded=1;arcSize=12;fillColor='+b+';strokeColor='+c+';strokeWidth=3;')
def path(points,c=navy,arrow=False):
 a,b=points[0],points[-1]
 E.SubElement(svg,'polyline',points=' '.join('%s,%s'%i for i in points),fill='none',stroke=c,**{'stroke-width':'4','stroke-linejoin':'round'})
 if arrow:
  u,v=points[-2];x,y=b;dx,dy=(x-u)/max(abs(x-u),abs(y-v)),(y-v)/max(abs(x-u),abs(y-v))
  E.SubElement(svg,'polygon',points=f'{x},{y} {x-16*dx-9*dy},{y-16*dy+9*dx} {x-16*dx+9*dy},{y-16*dy-9*dx}',fill=c)
 e=E.SubElement(r,'mxCell',id=str(len(r)),edge='1',parent='1',style='rounded=0;strokeWidth=4;strokeColor='+c+';endArrow='+('block' if arrow else 'none')+';')
 g=E.SubElement(e,'mxGeometry',{'relative':'1','as':'geometry'})
 for p,k in [(a,'sourcePoint'),(b,'targetPoint')]:E.SubElement(g,'mxPoint',{'x':str(p[0]),'y':str(p[1]),'as':k})
 arr=E.SubElement(g,'Array',{'as':'points'})
 for x,y in points[1:-1]:E.SubElement(arr,'mxPoint',x=str(x),y=str(y))
def node(x,y,w,t1,t2,c=navy,b=blue):
 box(x,y,w,134,c,b);text(x+w/2,y+51,t1,c,31,w);text(x+w/2,y+98,t2,c,27,w)
def mark(x,y,c,kind):
 box(x-33,y-18,66,36,c,'#FFFFFF')
 if kind=='data':
  for dy in [-8,0,8]:path([(x-16,y+dy),(x+16,y+dy)],c)
 elif kind=='probe':
  path([(x-18,y+7),(x-9,y+7),(x-3,y-9),(x+6,y+9),(x+11,y-2),(x+19,y-2)],c)
 elif kind=='check':path([(x-13,y-1),(x-3,y+8),(x+14,y-9)],c)
 elif kind=='stop':
  for v in [-1,1]:path([(x-9,y-9*v),(x+9,y+9*v)],c)
 else:text(x,y+9,'01',c,25,56)
node(5,15,290,'Histories','Outcomes + deadline')
node(354,15,364,'Test each policy','Keep safe histories')
path([(295,82),(353,82)],arrow=True);path([(718,82),(787,82)],arrow=True)
path([(789,82),(988,4),(1186,82),(988,163),(789,82)])
text(988,74,'All histories',navy,28);text(988,108,'covered?',navy,28)
path([(988,163),(988,300)],rust,True);text(1041,235,'No',rust,28,80)
node(814,301,380,'Infeasible','Return a failing history',rust,sand)
path([(862,112),(862,216),(611,216),(611,300)],teal,True);text(739,205,'Yes',teal,28,90)
node(427,301,356,'Minimum cover','Select shared policies',teal,green)
node(5,301,351,'Encode and verify','Replay + Z3 lower bound',teal,green)
path([(427,368),(357,368)],teal,True)
path([(536,149),(536,179),(181,179),(181,299)],navy,True)
text(341,225,'Policy masks',navy,27,240)
mark(150,149,navy,'data')
mark(437,149,navy,'probe')
mark(178,435,teal,'check')
mark(605,435,teal,'bits')
mark(1004,435,rust,'stop')
E.ElementTree(doc).write('method.drawio',encoding='utf-8')
E.ElementTree(svg).write('method.svg',encoding='utf-8')
subprocess.run(['inkscape','method.svg','--export-dpi=600','--export-filename=../method.png'],check=True)
