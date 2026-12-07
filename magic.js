// BINV motion layer — vanilla adaptations of Magic UI patterns (magicui.design, MIT).
// Content stays readable without this file: hidden states exist only under html.mu,
// and every animation has a timer fallback so nothing can stay hidden or at zero.
(function(){
 const root=document.documentElement;
 root.classList.add('mu-on');
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;

 // Blur Fade
 const fadeTargets='.home-hero .eyebrow,.home-hero h1,.hero-aside,.art-word,.art-caption,.kicker,.home-section h2,.now-intro,.music-description,.update-label,.focus-item,.note-row,.release,.flow-stage,.idea-layout .text-link,.music-listening';
 const seen=new WeakSet(),pending=new Set(),onView=[];
 const inView=el=>{const r=el.getBoundingClientRect();return r.top<innerHeight*0.92&&r.bottom>0;};
 function reveal(){
  pending.forEach(el=>{if(inView(el)){el.classList.add('mu-in');pending.delete(el);}});
  for(let i=onView.length-1;i>=0;i--){if(inView(onView[i].el)){onView[i].run();onView.splice(i,1);}}
 }
 function scan(){
  document.querySelectorAll(fadeTargets).forEach(el=>{
   if(seen.has(el))return;seen.add(el);
   const group=el.parentElement?Array.from(el.parentElement.children).filter(c=>c.matches(fadeTargets)):[el];
   el.style.setProperty('--mu-delay',Math.min(group.indexOf(el),5)*0.08+'s');
   el.classList.add('mu-fade');
   if(still)el.classList.add('mu-in');else pending.add(el);
  });
  // Let the hidden state paint once so the first screen still fades in.
  setTimeout(reveal,30);
 }
 let last=0;
 const throttled=()=>{const now=Date.now();if(now-last>80){last=now;reveal();}else setTimeout(reveal,100);};
 addEventListener('scroll',throttled,{passive:true});
 addEventListener('resize',throttled,{passive:true});

 // Number Ticker: count up once the stage is visible and the data has arrived.
 let dataReady=false;const waiting=[];
 function tick(el){
  const target=parseInt(el.textContent,10);
  if(!Number.isFinite(target)||still)return;
  const start=performance.now(),dur=900+target*120;
  el.textContent='0';
  (function step(now){
   const p=Math.min((now-start)/dur,1),eased=1-Math.pow(1-p,4);
   el.textContent=String(Math.round(target*eased));
   if(p<1)requestAnimationFrame(step);
  })(start);
  setTimeout(()=>{el.textContent=String(target);},dur+300);
 }
 const flow=document.querySelector('.idea-flow');
 if(flow)onView.push({el:flow,run(){
  const go=()=>flow.querySelectorAll('.flow-stage b').forEach(tick);
  dataReady?go():waiting.push(go);
 }});
 function onData(){if(dataReady)return;dataReady=true;scan();waiting.splice(0).forEach(f=>f());}
 document.addEventListener('binv:data',onData);
 setTimeout(onData,2000);

 // Magic Card: track the pointer for the border light.
 document.addEventListener('pointermove',e=>{
  const card=e.target.closest&&e.target.closest('.release');if(!card)return;
  const r=card.getBoundingClientRect();
  card.style.setProperty('--mx',(e.clientX-r.left)+'px');card.style.setProperty('--my',(e.clientY-r.top)+'px');
 },{passive:true});

 scan();
 addEventListener('load',scan);
})();
