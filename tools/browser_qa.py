import base64,json,os,sys,time,urllib.request
from pathlib import Path
import websocket
Q=Path(sys.argv[1]);base=Path.cwd().as_uri()+'/'
target=next(x for x in json.load(urllib.request.urlopen('http://127.0.0.1:9227/json')) if x['type']=='page')
ws=websocket.create_connection(target['webSocketDebuggerUrl'],timeout=20,suppress_origin=True)
seq=0;events=[]
def call(method,params=None):
 global seq
 seq+=1;id=seq;ws.send(json.dumps({'id':id,'method':method,'params':params or {}}))
 while True:
  m=json.loads(ws.recv())
  if m.get('id')==id:
   if 'error' in m:raise RuntimeError(m['error'])
   return m.get('result',{})
  events.append(m)
def evaluate(js):
 r=call('Runtime.evaluate',{'expression':js,'returnByValue':True,'awaitPromise':True})
 if r.get('exceptionDetails'):raise RuntimeError(r['exceptionDetails'])
 return r['result'].get('value')
def navigate(p):
 r=call('Page.navigate',{'url':base+p})
 if r.get('errorText'):raise RuntimeError(r)
 for _ in range(70):
  time.sleep(.12)
  if evaluate("document.readyState==='complete' && location.href.startsWith("+json.dumps(base+p)+")"):break
 else:raise RuntimeError('navigation timeout '+p+' '+str(evaluate('location.href+" | "+document.readyState+" | "+document.title')))
def shot(name):
 r=call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False,'fromSurface':True})
 (Q/name).write_bytes(base64.b64decode(r['data']))
call('Page.enable');call('Runtime.enable');call('Log.enable')
pages=sorted(p.name for p in Path('.').glob('*.html') if not p.name.startswith('google'))
results=[];fail=[]
for width,height in [(1366,900),(360,800),(768,900)]:
 call('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False})
 for p in pages:
  events.clear();navigate(p)
  if p=='index.html':
   evaluate('Promise.all([...document.images].filter(x=>x.loading!=="lazy").map(x=>x.decode().catch(()=>{})))');shot(f'home-{width}.png')
  if p=='experience.html' and width==360:shot('experience-mobile.png')
  if p=='presenter.html' and width==1366:shot('presenter-desktop.png')
  d=evaluate("""(()=>({w:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,broken:[...document.images].filter(x=>x.complete&&!x.naturalWidth).map(x=>x.src),h1:document.querySelector('h1')?.textContent,theme:!!document.querySelector('#theme')&&!document.querySelector('#theme').hidden}))()""")
  errs=[m.get('params',{}) for m in events if m.get('method')=='Runtime.exceptionThrown' or m.get('method')=='Log.entryAdded' and m.get('params',{}).get('entry',{}).get('level')=='error']
  if d['scroll']>d['w']+1 or d['broken'] or errs or not d['theme']:fail.append({'page':p,'width':width,'data':d,'errors':errs[:4]})
  results.append({'page':p,'width':width,'data':d})
  print(p,width,'OK' if d['scroll']<=d['w']+1 and not d['broken'] and not errs else 'FAIL',flush=True)
call('Emulation.setDeviceMetricsOverride',{'width':360,'height':800,'deviceScaleFactor':1,'mobile':False})
navigate('experience.html')
assert evaluate("document.querySelector('[data-slide=\"1\"]').click();document.querySelector('#preview').textContent.includes('silenciar')&&document.querySelector('#output').textContent==='Saída em espera'")
assert evaluate("document.querySelector('#present').click();document.querySelector('#output').textContent.includes('silenciar')")
assert evaluate("document.querySelector('#black').click();document.querySelector('#output').classList.contains('black')")
assert evaluate("document.querySelector('#add-stroke').click();document.querySelector('#board-status').textContent.includes('1 traço')")
assert evaluate("document.querySelector('#undo').click();document.querySelector('#board-status').textContent==='Quadro vazio.'")
assert evaluate("document.querySelector('#add-stroke').click();document.querySelector('#clear').click();document.querySelector('#board-status').textContent==='Quadro vazio.'")
navigate('guia.html')
assert evaluate("let x=document.querySelector('#guide-search');x.value='telas';x.dispatchEvent(new Event('input'));document.querySelector('#telas').closest('section').hidden===false&&document.querySelector('#android').closest('section').hidden===true")
assert evaluate("x=document.querySelector('#guide-search');x.value='';x.dispatchEvent(new Event('input'));[...document.querySelectorAll('[data-guide]')].every(a=>!a.closest('section').hidden)")
navigate('index.html')
assert evaluate("let a=document.querySelector('#theme');a.click();!!document.documentElement.dataset.theme")
assert evaluate("document.querySelector('.mobile summary').click();document.querySelector('.mobile').open")
evaluate("document.querySelector('.mobile summary').click();localStorage.removeItem('medita-theme')")
print('10 functional assertions passed: independent preview, present, black, draw, undo, clear, search/filter reset, theme, mobile menu',flush=True)
(Q/'browser-results.json').write_text(json.dumps({'viewports':len(results),'functional_assertions':10,'failures':fail,'results':results},indent=2,ensure_ascii=False))
print('VIEWPORT_CHECKS',len(results),'FAILURES',json.dumps(fail,ensure_ascii=False)[:4000])
sys.exit(bool(fail))
