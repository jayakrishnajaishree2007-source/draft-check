"""Runs the page in Chromium with stand-in Claude replies. See README for setup."""
import io,pathlib,tarfile,zipfile
from playwright.sync_api import sync_playwright
from reportlab.platypus import BaseDocTemplate,SimpleDocTemplate,PageTemplate,Frame,Paragraph,Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PIL import Image,ImageDraw,ImageFont
import docx
H=pathlib.Path(__file__).resolve().parents[1];O=H/'tests/out';O.mkdir(exist_ok=True);st=getSampleStyleSheet()
A="Virtual private networks encrypt traffic between two endpoints over a shared network such as the public internet [1]. The latency rose by 12.5% in our tests, as Kumar et al. reported earlier. We measured throughput on {n} routers during the same afternoon and repeated each run five times to reduce noise in the results."
def body(k): return [x for i in range(k) for x in (Paragraph(f"Section {i} overview",st['Heading2']),Paragraph(A.format(n=i+3),st['Normal']),Spacer(1,10))]+[Paragraph("References",st['Heading2']),Paragraph("[1] A. Author, Some paper, 2020.",st['Normal'])]
SimpleDocTemplate(str(O/'a.pdf')).build(body(12))
d=BaseDocTemplate(str(O/'two.pdf'),pagesize=A4);d.addPageTemplates(PageTemplate(frames=[Frame(40,40,250,760),Frame(305,40,250,760)]));d.build(body(16))
im=Image.new('RGB',(1240,1754),'white');g=ImageDraw.Draw(im);f=ImageFont.load_default(30)
for i,l in enumerate(["This page is a scan of a printed report.","The router dropped packets when the","buffer reached its limit at noon, and","we repeated the run on a second device."]): g.text((120,200+i*50),l,'black',font=f)
im.save(O/'s.png');c=canvas.Canvas(str(O/'scan.pdf'),pagesize=A4);c.drawImage(str(O/'s.png'),0,0,*A4);c.save()
D=docx.Document();D.add_heading('My paper',0);p=D.add_paragraph();p.add_run(A.format(n=3)[:60]).bold=True;p.add_run(A.format(n=3)[60:]);t=D.add_table(1,2);t.cell(0,0).text='Router';D.add_picture(str(O/'s.png'),width=docx.shared.Inches(2));D.save(O/'w.docx')
def rd(t,p): return tarfile.open(H/t).extractfile('package/'+p).read()
L={'pdf.min.js':('pdfjs-dist-3.11.174.tgz','build/pdf.min.js'),'pdf.worker.min.js':('pdfjs-dist-3.11.174.tgz','build/pdf.worker.min.js'),'index.umd.js':('docx-8.5.0.tgz','build/index.umd.js'),'mammoth.browser.min.js':('mammoth-1.8.0.tgz','mammoth.browser.min.js'),'jszip.min.js':('jszip-3.10.1.tgz','dist/jszip.min.js'),'tesseract.min.js':('tesseract.js-5.1.1.tgz','dist/tesseract.min.js'),'worker.min.js':('tesseract.js-5.1.1.tgz','dist/worker.min.js')}
MOCK='''(()=>{const nums=p=>[...p.split('<draft>').pop().matchAll(/^(\\d+)\\. (.*)$/gm)].map(m=>[+m[1],m[2]]);window.calls=0;const DB=window.DB={};
const s=async(p)=>{calls++;if(calls==2&&!window.lim){window.lim=1;throw{code:'rate_limited'}}const N=nums(p),a=N[0],deep=p.startsWith('Find out');return{text:'Found {x}:\\n'+JSON.stringify({checked:N.map(x=>x[0]),matches:[{n:a[0],url:'https://ex.org/p',title:'<img src=x onerror=alert(1)>',quote:deep?'entirely other wording':a[1]}]}),sources:[{url:'https://ex.org/p',title:'x'}]}};
s.json=async p=>{calls++;return nums(p).map(([n,t])=>p.startsWith('Judge')||p.startsWith('You review')?{n,score:/delve/.test(t)?90:20,why:'why'}:p.startsWith('Compare')?{n,change:'the latency figure was dropped'}:{n,text:'New '+t.replace('12.5%','some')})};
s.limits=async()=>({webSearch:{maxSearches:5}});
const snap=k=>({id:k.split('/').pop(),exists:!!DB[k],data:()=>DB[k]});
const db={doc:k=>({set:async v=>{DB[k]=v},delete:async()=>{delete DB[k]}}),collection:c=>{const q={orderBy:()=>q,limit:()=>q,get:async()=>({docs:Object.keys(DB).filter(k=>k.startsWith(c+'/')).map(snap)})};return q}};
const mcp={callTool:async(s,t,a)=>{window.oa=(window.oa||0)+1;const u=new URL(a.url),one=u.searchParams.get('per_page')==='1',q=u.searchParams.get('filter').slice(16).split('|');if(window.noKey)return{payload:{rawHtml:'{}',metadata:{statusCode:429}}};
 const hit=q.some(x=>/measured throughput on/.test(x)||/encrypt traffic|lab window/.test(x));const body={meta:{count:hit?2:0},results:hit&&!one?[{id:'https://openalex.org/W1',doi:'https://doi.org/10.1/x',title:'VPN study',publication_year:2019,abstract_inverted_index:{Virtual:[0]}}]:[]};
 return{payload:null,content:[{type:'text',text:JSON.stringify({rawHtml:JSON.stringify(body),metadata:{statusCode:200}})}]}}};
window.claude={use:async n=>({mcp:window.useMcp?mcp:null,sample:s,db,user:{id:async()=>'u1'},downloads:{save:async r=>{window.saved=[...new Uint8Array(await r.data.arrayBuffer())]}}})[n]||null}})()'''
def wait(q,rx):
    # no wait_for_function here: the site's own rules block eval
    import re,time
    for _ in range(450):
        if re.search(rx,q.inner_text('#msg')): return
        time.sleep(.2)
    raise AssertionError(q.inner_text('#msg'))
def mode(g,m):
    if g.is_visible('#new'): g.click('#new')
    if m in('deep','30') and not g.is_visible(f'[data-mode="{m}"]'): g.click('#mm summary')
    g.click(f'[data-mode="{m}"]')
def done(g): g.wait_for_function("/^Done|limit/.test(msg.textContent)")
with sync_playwright() as p:
    b=p.chromium.launch();x=b.new_context(viewport={'width':390,'height':844});g=x.new_page();err=[]
    g.on('pageerror',lambda e:err.append(str(e)))
    def route(r):
        u=r.request.url;n=u.split('/')[-1];h={'access-control-allow-origin':'*'}
        if '/vendor/' not in u and n in L:r.fulfill(body=rd(*L[n]),content_type='text/javascript',headers=h)
        elif '/vendor/' not in u and n.startswith('tesseract-core'):r.fulfill(body=rd('tesseract.js-core-5.1.1.tgz',n),content_type='text/javascript',headers=h)
        elif '/vendor/' in u: r.fulfill(body=(H/'vendor'/n).read_bytes(),content_type='text/javascript')
        elif u.startswith('http://localhost'):r.fulfill(body=(H/(n or 'index.html')).read_bytes(),content_type='application/json' if n.endswith('json') else 'text/html')
        else:r.abort()
    x.route('**/*',route);g.add_init_script(MOCK);g.goto('http://localhost/')
    def up(f):
        if g.is_visible('#new'): g.click('#new')
        g.set_input_files('#file',str(O/f));g.wait_for_function("/Ready to check|could not|No readable/.test(msg.textContent)",timeout=90000);return g.inner_text('#msg')
    g.screenshot(path=str(O/'start.png'))
    # private mode: text order, no calls
    mode(g,'private');print('two:',up('two.pdf'));g.click('#run');t=g.inner_text('#doc');assert t.count('repeated each run five times to reduce noise in the results.')==16,t[:600];assert g.evaluate('calls')==0
    print('scan:',up('scan.pdf'));g.click('#run');t=g.inner_text('#doc');print(t);assert 'buffer reached its limit' in t
    # full check, limit, resume, cache
    mode(g,'deep');up('a.pdf');g.click('#run');done(g);assert g.is_visible('#more');g.click('#more');done(g);g.wait_for_function("more.hidden");print(g.inner_text('.scores'));assert g.locator('mark.soft').count()
    n=g.evaluate('calls');s1=g.inner_text('.scores');up('a.pdf');print(g.inner_text('#est'));g.click('#run');g.wait_for_function("/saved results/.test(msg.textContent)");assert g.evaluate('calls')==n and g.inner_text('.scores')==s1
    print('history:',g.is_visible('#hOpen'),g.evaluate('Object.keys(DB)'))
    g.wait_for_function("!document.querySelector('#stop').offsetParent");g.screenshot(path=str(O/'report.png'),full_page=False);g.click('#next');assert '1 of' in g.inner_text('#pos');g.locator('#doc mark').first.click();assert g.is_visible('#dIss');g.wait_for_timeout(300);g.screenshot(path=str(O/'sheet.png'));g.click('#dIss .x');g.check('#only');assert g.evaluate("[...document.querySelectorAll('#doc>*')].some(e=>!e.offsetParent)");g.uncheck('#only')
    # Word round trip
    up('w.docx');g.click('#run');done(g);g.click('#tabH');g.click('#humAll');g.wait_for_selector('.warn:not(:empty)');print(g.locator('.warn').first.inner_text())
    done(g);g.click('#dl');g.wait_for_function('window.saved');g.wait_for_timeout(200);print(g.inner_text('#dMsg'));z=docx.Document(io.BytesIO(bytes(g.evaluate('saved'))));print([q.text[:40] for q in z.paragraphs],len(z.tables),len(z.inline_shapes));assert z.paragraphs[1].text.startswith('New ') and len(z.tables)==1 and len(z.inline_shapes)==1 and z.paragraphs[1].runs[0].bold
    # paper search, in its own page
    h=x.new_page();h.on('pageerror',lambda e:err.append(str(e)));h.add_init_script('window.useMcp=1;window.noKey=1;');h.add_init_script(MOCK);h.goto('http://localhost/');h.evaluate('localStorage.clear()');h.reload();h.wait_for_function("!document.getElementById('oaD').hidden")
    mode(h,'papers');h.set_input_files('#file',str(O/'a.pdf'));h.wait_for_function("/Ready to check/.test(msg.textContent)");print(h.inner_text('#est'));h.click('#run');h.wait_for_function("/daily searches/.test(msg.textContent)")
    h.evaluate('noKey=0');assert h.is_visible('#fix');h.click('#new');h.click('#run');h.wait_for_function("/^Done. Searched/.test(msg.textContent)");print('papers',h.evaluate('[oa,calls]'),h.inner_text('.scores'),h.inner_text('#srcs')[:260],h.locator('#doc mark').all_inner_texts()[:3]);assert h.evaluate('calls')==0
    txt=' '.join(('We measured throughput on router number %s beside the old lab window today.' if i in(3,4,47) else 'Nobody at stall %s sold fresh mango juice to the tired bus drivers today.')%(chr(65+i//26)+chr(97+i%26)+'x') for i in range(60))
    h.click('#new');h.click('#pd summary');h.fill('#paste',txt);h.evaluate("()=>{document.getElementById('fresh').checked=true}");h.evaluate('()=>{window.oa=0}');h.click('#run');h.wait_for_function("/^Done. Searched/.test(msg.textContent)");n=h.evaluate('()=>window.oa');got=h.inner_text('#tCopy');print('60 sentences, 3 copied:',n,'searches;',got);assert '3 matched' in got and '60 of 60' in got and n<30
    h.screenshot(path=str(O/'papers.png'));h.close()
    # plain website, no Claude
    q=x.new_page();q.on('pageerror',lambda e:err.append(str(e)));seen=[]
    def oa(r): seen.append(r.request.url);r.fulfill(json={'meta':{'count':0},'results':[]},headers={'access-control-allow-origin':'*'})
    def api(r):
        if r.request.method=='OPTIONS':r.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*'});return
        assert r.request.headers['x-api-key']=='k';m=r.request.post_data_json['messages'][0]['content'];N=__import__('re').findall(r'^(\d+)\. ',m.split('<draft>')[-1],8)
        import json as J
        o={'checked':[int(n) for n in N],'matches':[]} if 'web_search' in r.request.post_data else [{'n':int(n),'score':10,'why':'ok','text':'x','change':''} for n in N]
        r.fulfill(json={'content':[{'type':'text','text':'Here:\n'+J.dumps(o)}],'stop_reason':'end_turn'},headers={'access-control-allow-origin':'*'})
    out=[];q.on('request',lambda r:out.append(r.url));csp=[];q.on('console',lambda m:'Content Security' in m.text and csp.append(m.text))
    q.route('https://api.openalex.org/**',oa);q.route('https://api.anthropic.com/**',api)
    q.add_init_script("Object.defineProperty(window,'claude',{writable:true,configurable:true,value:undefined})");q.goto('http://localhost/');q.evaluate('localStorage.clear()');q.reload();q.wait_for_timeout(300)
    q.set_input_files('#file',str(O/'a.pdf'));wait(q,r"Ready to check");print('web:',q.inner_text('#est'));q.screenshot(path=str(O/'web.png'));q.click('#run');wait(q,r"^Done. Searched");assert len(seen)
    mode(q,'full');q.click('#run');print(q.inner_text('#msg'));q.fill('#apiKey','k');q.click('#run');wait(q,r"^Done|limit|failed|not ");print(q.inner_text('#msg'),q.inner_text('.scores'));assert q.evaluate("!JSON.stringify(localStorage).includes('\"k\"')")
    q.set_input_files('#file',str(O/'scan.pdf'));wait(q,r"Ready to check|could not|No readable");assert '30 words' in q.inner_text('#msg'),q.inner_text('#msg')
    q.set_input_files('#file',str(O/'w.docx'));wait(q,r"Ready to check");q.evaluate("()=>{const s=document.createElement('script');s.textContent=\"try{eval('1');window.ev=1}catch{window.ev=0}\";setTimeout(()=>document.head.append(s),50)}");q.wait_for_timeout(300);assert q.evaluate('()=>window.ev')==0
    hosts={__import__('urllib.parse').parse.urlparse(u).netloc for u in out if u.startswith('http')};print('hosts',hosts,'csp',csp);assert hosts<={'localhost','api.openalex.org','api.anthropic.com','fonts.googleapis.com','fonts.gstatic.com'};q.close()
    # website with the infini-gram relay switched on
    R='https://relay.example';v=x.new_page();v.on('pageerror',lambda e:err.append(str(e)));v.on('console',lambda m:'Content Security' in m.text and err.append(m.text));sent=[]
    def rel(r):
        h={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
        if r.request.method=='OPTIONS':r.fulfill(status=204,headers=h);return
        Q=r.request.post_data_json['q'];sent.append(Q);assert len(Q)<=20
        r.fulfill(json={'r':[{'n':3,'s':['https://blog.example/vpn']} if 'encrypt traffic' in z else {'n':-1,'s':[]} if 'seven umbrellas' in z else {'n':0,'s':[]} for z in Q]},headers=h)
    v.route(R+'/**',rel);v.route('http://localhost/',lambda r:r.fulfill(body=(H/'index.html').read_text().replace("const RELAY='';","const RELAY='"+R+"';") if "const RELAY='';" in (H/'index.html').read_text() else __import__('re').sub("const RELAY='[^']*'","const RELAY='"+R+"'",(H/'index.html').read_text()),content_type='text/html'))
    v.route('https://api.openalex.org/**',lambda r:err.append('OpenAlex was called'))
    v.add_init_script("Object.defineProperty(window,'claude',{writable:true,configurable:true,value:undefined})");v.goto('http://localhost/');v.evaluate('()=>localStorage.clear()');v.reload();v.wait_for_timeout(300)
    v.set_input_files('#file',str(O/'a.pdf'));wait(v,'Ready to check');print('relay:',v.inner_text('#est'));v.screenshot(path=str(O/'relay.png'));v.click('#run');wait(v,'^Done');print(v.inner_text('#msg'),v.inner_text('#tCopy'),v.inner_text('#srcs')[:120],len(sent));assert '12 matched' in v.inner_text('#tCopy')
    v.click('#new');v.click('#pd summary');v.fill('#paste','Somebody left seven umbrellas beside the gate during rain. Nobody came back to collect any of them later that week.');v.click('#run');wait(v,'could not be searched|steps failed');print(v.inner_text('#msg'));v.close()
    # accuracy test
    g.click('#tabT');w=' '.join(['plain human words about routers']*9)+'.';g.fill('#qH',w);g.fill('#qA','We delve '+w);g.fill('#qC',w);g.click('#qRun');g.wait_for_function("/^Done|could not/.test(qMsg.textContent)");print(g.inner_text('#qMsg'),g.inner_text('#qOut'))
    g.screenshot(path=str(O/'test.png'));g.click('#tabI');g.screenshot(path=str(O/'ieee.png'))
    g.click('#new');g.click('#pd summary');g.fill('#paste','As shown before (Kumar et al., 2020), the tunnel is slower than a direct link in most cases.\n\nReferences\n\nSmith J. Another paper. 2019.');mode(g,'private');g.click('#run');g.click('#tabI');print(g.inner_text('#ieee'))
    w=g.evaluate('document.documentElement.scrollWidth');assert w==390,w;assert not err,err;print('ALL OK')
