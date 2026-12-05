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

call('Page.enable');call('Runtime.enable')
axe=(Q/'axe/package/axe.min.js').read_text()
pages=sorted(p.name for p in Path('.').glob('*.html') if not p.name.startswith('google'))
checks=[];violations=[]
for width,height,theme,subset in [(1366,900,'light',pages),(320,800,'dark',pages)]:
 call('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False})
 for p in subset:
  navigate(p);evaluate("document.documentElement.dataset.theme="+json.dumps(theme))
  evaluate(axe)
  r=evaluate("axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>({violations:r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:r.incomplete.length}))")
  d=evaluate("({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
  checks.append({'page':p,'width':width,'theme':theme,'incomplete':r['incomplete']})
  if r['violations'] or d['scroll']>d['width']+1:violations.append({'page':p,'theme':theme,'violations':r['violations'],'dimensions':d})
  print(p,width,theme,'violations',len(r['violations']),'overflow',d['scroll']-d['width'],flush=True)
(Q/'accessibility-results.json').write_text(json.dumps({'checks':checks,'violations':violations},indent=2,ensure_ascii=False))
print('AXE CHECKS',len(checks),'ISSUES',json.dumps(violations,ensure_ascii=False)[:12000],flush=True)
sys.exit(bool(violations))
