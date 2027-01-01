import json,pathlib,tarfile
from playwright.sync_api import sync_playwright
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import getSampleStyleSheet
H=pathlib.Path(__file__).resolve().parents[1];(H/'tests/out').mkdir(exist_ok=True);s=getSampleStyleSheet()
A="Virtual private networks encrypt traffic between two endpoints over a shared network such as the public internet [1]. The latency rose by 12.5% in our tests, as Kumar et al. reported earlier. We measured throughput on three routers during the same afternoon and repeated each run five times to reduce noise in the results."
def foot(c,d): c.drawString(200,20,f"Journal of Nets page {d.page}")
SimpleDocTemplate(str(H/'tests/out/a.pdf')).build([x for i in range(12) for x in (Paragraph(f"Section {i} overview",s['Heading2']),Paragraph(A.replace('three',f'{i+3}'),s['Normal']),Spacer(1,10))]+[Paragraph("References",s['Heading2']),Paragraph("[1] A. Author, Some paper, 2020.",s['Normal'])],onFirstPage=foot,onLaterPages=foot)
def rd(t,p): return tarfile.open(H/t).extractfile('package/'+p).read()
L={'pdf.min.js':rd('pdfjs-dist-3.11.174.tgz','build/pdf.min.js'),'pdf.worker.min.js':rd('pdfjs-dist-3.11.174.tgz','build/pdf.worker.min.js'),'index.umd.js':rd('docx-8.5.0.tgz','build/index.umd.js'),'mammoth.browser.min.js':rd('mammoth-1.8.0.tgz','mammoth.browser.min.js')}
MOCK='''(()=>{const nums=p=>[...p.split('<draft>').pop().matchAll(/^(\\d+)\\. (.*)$/gm)].map(m=>[+m[1],m[2]]);window.calls=0;
const s=async(p)=>{calls++;if(calls==4&&!window.lim){window.lim=1;throw{code:'rate_limited'}}const N=nums(p),a=N[0];return{text:'Found {x}:\\n'+JSON.stringify({checked:N.map(x=>x[0]),matches:[{n:a[0],url:'https://ex.org/p',title:'<img src=x onerror=alert(1)>',quote:a[1]}]}),sources:[{url:'https://ex.org/p',title:'x'}]}};
s.json=async p=>nums(p).map(([n,t])=>p.startsWith('Judge')?{n,score:n%4?80:20,why:'first'}:p.startsWith('You review')?{n,score:n%3?30:85,why:'second'}:{n,text:'New '+t.replace('12.5%','some')});
s.limits=async()=>({webSearch:{maxSearches:5}});
window.claude={use:async n=>n=='sample'?s:n=='downloads'?{save:async r=>{window.saved=[r.filename,r.data.size]}}:null}})()'''
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844});g=c.new_page();err=[]
    g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:m.type=='error' and err.append(m.text))
    def route(r):
        n=r.request.url.split('/')[-1]
        if n in L:r.fulfill(body=L[n],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif r.request.url.startswith('http://app'):r.fulfill(body=(H/'index.html').read_text(),content_type='text/html')
        else:r.abort()
    g.route('**/*',route);g.add_init_script(MOCK);g.goto('http://app/')
    g.screenshot(path=str(H/'tests/out/1.png'),full_page=True)
    g.set_input_files('#file',str(H/'tests/out/a.pdf'));g.wait_for_function("/Ready/.test(msg.textContent)",timeout=20000)
    print(g.inner_text('#msg'),g.inner_text('#est'))
    pathlib.Path(H/'tests/out/old report.txt').write_text('My earlier report. Nothing else here matches at all. We measured throughput on 3 routers during the same afternoon, then left.')
    g.set_input_files('#mine',[str(H/'tests/out/old report.txt')]);g.wait_for_function("/Compared/.test(mMsg.textContent)");print(g.inner_text('#mOut'),'| marks',g.locator('#doc mark').all_inner_texts()[:3],'calls',g.evaluate('calls'))
    g.click('#run');g.wait_for_function("/limit/.test(msg.textContent)");print(g.inner_text('#sCopy'));g.click('#more');g.wait_for_function("msg.textContent=='Done.'");print('more visible',g.is_visible('#more'));g.click('#tabI');g.screenshot(path=str(H/'tests/out/3.png'));g.click('#tabR');print('kept',g.inner_text('#mOut')[:60]);g.locator('#mine').evaluate('e=>e.parentNode.scrollIntoView()');g.screenshot(path=str(H/'tests/out/4.png'))
    print(g.inner_text('.scores'));print(g.inner_text('#doc')[:900]);print(g.inner_text('#doc')[-120:]);
    g.click('#tabH');g.click('#hum');g.wait_for_function("msg.textContent=='Done.'");g.wait_for_timeout(300)
    print(g.locator('.warn').first.inner_text());g.click('#dl');g.wait_for_function('window.saved');print(g.evaluate('saved'),g.evaluate('document.documentElement.scrollWidth'))
    g.screenshot(path=str(H/'tests/out/2.png'));g.reload();print(g.inner_text('#tag'));print(err)
