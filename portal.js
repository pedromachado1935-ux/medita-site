'use strict';
(() => {
 const root=document.documentElement, theme=document.getElementById('theme');
 if(theme){
  let saved;try{saved=localStorage.getItem('medita-theme')}catch{}
  if(saved==='light'||saved==='dark')root.dataset.theme=saved;
  const update=()=>{const dark=root.dataset.theme==='dark'||(!root.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);theme.textContent=dark?'☀':'◐';theme.setAttribute('aria-label',dark?'Ativar tema claro':'Ativar tema escuro')};
  theme.hidden=false;update();theme.addEventListener('click',()=>{const dark=root.dataset.theme==='dark'||(!root.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);root.dataset.theme=dark?'light':'dark';try{localStorage.setItem('medita-theme',root.dataset.theme)}catch{}update()});
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change',update);
 }
 const search=document.getElementById('guide-search');
 if(search){const articles=[...document.querySelectorAll('[data-guide]')], status=document.getElementById('search-count');const normal=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();search.addEventListener('input',()=>{let n=0;for(const a of articles){const match=normal(a.textContent).includes(normal(search.value.trim()));a.closest('section').hidden=!match;if(match)n++}status.textContent=n+' tópico(s) encontrado(s).';});}
 const preview=document.getElementById('preview'),output=document.getElementById('output');
 if(preview&&output){const slides=['Bem-vindos ao nosso culto','Um tempo para silenciar o coração e orar.','Obrigado pela presença.'];let index=0;const status=document.getElementById('demo-status');const choices=[...document.querySelectorAll('[data-slide]')];
 choices.forEach(b=>b.addEventListener('click',()=>{index=Number(b.dataset.slide);preview.textContent=slides[index];choices.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));status.textContent='Prévia alterada. A saída permanece independente.'}));
 document.getElementById('present').addEventListener('click',()=>{output.textContent=slides[index];output.classList.remove('black');status.textContent='Slide apresentado.'});
 document.getElementById('black').addEventListener('click',()=>{output.textContent='Tela preta';output.classList.add('black');status.textContent='Saída em tela preta.'});
 }
 const canvas=document.getElementById('canvas');
 if(canvas){const ctx=canvas.getContext('2d'),color=document.getElementById('ink'),status=document.getElementById('board-status');let strokes=[],active=null;const draw=()=>{ctx.clearRect(0,0,canvas.width,canvas.height);for(const s of strokes){ctx.strokeStyle=s.color;ctx.lineWidth=5;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();ctx.moveTo(...s.points[0]);for(const p of s.points)ctx.lineTo(...p);if(s.points.length===1)ctx.lineTo(s.points[0][0]+.1,s.points[0][1]);ctx.stroke()}status.textContent=strokes.length?strokes.length+' traço(s) no quadro.':'Quadro vazio.'};
 const point=e=>{const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)*canvas.width/r.width,(e.clientY-r.top)*canvas.height/r.height]};
 canvas.addEventListener('pointerdown',e=>{if(active!==null||e.button!==0)return;active=e.pointerId;canvas.setPointerCapture(active);strokes.push({color:color.value,points:[point(e)]});draw()});
 canvas.addEventListener('pointermove',e=>{if(active!==e.pointerId)return;strokes.at(-1).points.push(point(e));draw()});
 const end=e=>{if(active===e.pointerId)active=null};canvas.addEventListener('pointerup',end);canvas.addEventListener('pointercancel',end);canvas.addEventListener('lostpointercapture',end);
 document.getElementById('add-stroke').addEventListener('click',()=>{if(active!==null)return;let y=70+(strokes.length%8)*50;strokes.push({color:color.value,points:[[100,y],[260,y-25],[420,y+10],[600,y-20]]});draw()});
 document.getElementById('undo').addEventListener('click',()=>{if(active!==null)return;strokes.pop();draw()});document.getElementById('clear').addEventListener('click',()=>{if(active!==null)return;strokes=[];draw()});draw();
 }
})();
