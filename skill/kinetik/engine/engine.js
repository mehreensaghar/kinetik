import {THEMES} from './themes.js';import {TEXT_IN,ITEM_IN,HOLD,OUT,TRANS,tornPoly,rng} from './presets.js';
const R=await(await fetch('/p/build/reel.build.json')).json(),M=R.meta,FPS=M.fps,W=M.width,H=M.height;
const TH={...THEMES[M.theme],...(M.themeOverrides||{})};
const el=(c,p,s)=>{const d=document.createElement('div');if(c)d.className=c;if(s)d.style.cssText=s;p&&p.append(d);return d};
const stage=document.getElementById('stage');stage.style.width=W+'px';stage.style.height=H+'px';
const fam=f=>`'${f}','Inter Tight',sans-serif`;
Object.entries({'--ink':TH.ink,'--accent':TH.accent,'--glowc':TH.accent,'--mark':TH.mark,'--paper':TH.paper,'--chip':TH.chip,'--chipink':TH.chipink,'--sans':fam(TH.sans),'--serif':fam(TH.serif),'--serif-w':TH.serifw||800,'--serif-s':TH.serifw?'1.12em':'1em'}).forEach(([k,v])=>stage.style.setProperty(k,v));
const css=document.createElement('style');css.textContent=R.fontFaces;document.head.append(css);
await Promise.all([...document.fonts].map(f=>f.load().catch(()=>console.error('font failed: '+f.family))));
gsap.ticker.lagSmoothing(0);const tl=gsap.timeline({paused:true});
const media=[],events=[],waits=[];const ev=(t,k)=>k&&events.push({t:+t.toFixed(3),k});
const col=c=>({accent:TH.accent,accent2:TH.accent2,accent3:TH.accent3,ink:TH.ink,paper:TH.paper,bg:TH.bg}[c]||c);

function backdrop(p,s){const k=s.background??TH.backdrop,b=el('bg',p),base=col(s.bgColor)||TH.bg;b.style.background=base;
 if(k==='none'){b.style.background='transparent';return b}
 if(k==='grid')b.style.background=`linear-gradient(${TH.gridc||'rgba(0,0,0,.075)'} 2px,transparent 2px) 0 0/90px 90px,linear-gradient(90deg,${TH.gridc||'rgba(0,0,0,.075)'} 2px,transparent 2px) 0 0/90px 90px,radial-gradient(circle at 50% 42%,#ffffffb0,transparent 70%),${base}`;
 else if(k==='dots')b.style.background=`radial-gradient(circle,rgba(255,255,255,.10) 3px,transparent 3.6px) 0 0/22px 22px,radial-gradient(circle at 50% 40%,rgba(255,255,255,.16),transparent 65%),${base}`;
 else if(k==='spot')b.style.background=`radial-gradient(circle at 50% 38%,color-mix(in srgb,${TH.accent2} 34%,transparent),transparent 58%),${base}`;
 else if(k==='rays'){b.style.background=base;const q=el('',b,`position:absolute;left:50%;top:44%;width:3200px;height:3200px;margin:-1600px;background:repeating-conic-gradient(${col(s.rayColor||'accent')} 0 9deg,transparent 9deg 18deg);opacity:.9`);tl.to(q,{rotation:s.dur*9,duration:s.dur+1,ease:'none'},s.start-.5)}
 else if(k==='image'&&s.bgAsset){b.style.background=base;const i=new Image();i.src='/p/'+s.bgAsset;i.style.cssText='width:100%;height:100%;object-fit:cover';waits.push(i.decode());b.append(i);tl.fromTo(i,{scale:1.02},{scale:1.12,duration:s.dur+1,ease:'none'},s.start-.5)}
 if(k==='grid')tl.fromTo(b,{backgroundPosition:'0px 0px,0px 0px,0px 0px'},{backgroundPosition:'0px -50px,0px -50px,0px 0px',duration:s.dur+1,ease:'none'},s.start-.5);
 return b}

// markup: *accent*  _italic serif_  ==marker==  | = new line
function words(box,str){let mode='';str.split('|').forEach(line=>{const L=el('ln',box);const parts=line.trim().split(/\s+/);parts.forEach((raw,i)=>{
  let s=raw,cls=mode,end=false;const m={'*':'a','_':'i','=':'m'};let g;
  while((g=/^(==|\*|_)/.exec(s))){mode+=' '+m[g[0][0]];cls=mode;s=s.slice(g[0].length)}
  let tail='';const pm=/^(.*?)(==|\*|_)+([.,!?:;]*)$/.exec(s);if(pm){tail=pm[3];s=s.replace(/(==|\*|_)+([.,!?:;]*)$/,'');s+=tail;end=true}
  const w=document.createElement('span');w.className='w '+cls;if(cls.includes('m')){const k=document.createElement('span');k.className='mk';w.append(k)}
  [...s].forEach(c=>{const h=document.createElement('span');h.className='ch';h.textContent=c;w.append(h)});
  L.append(w);if(i<parts.length-1)L.append(' ');if(end)mode=''});const mk=[...L.querySelectorAll('.w')];mk.forEach((w,i)=>{if(w.classList.contains('m')&&mk[i+1]?.classList.contains('m')&&!/[.,!?]$/.test(w.textContent))w.querySelector('.mk').style.right='-.34em'})})}

function frameLayer(img,clip,startAt,srcStart,rate=1,loop=false){media.push({img,url(t){const k=srcStart+(t-startAt)*rate;let n=Math.floor(k*clip.fps+1e-4);n=loop?((n%clip.count)+clip.count)%clip.count:Math.min(clip.count-1,Math.max(0,n));return`/p/${clip.dir}/${String(n+1).padStart(5,'0')}.${clip.ext}`},vis:null})}

let RAP=null;async function rapier(){if(!RAP){RAP=(await import('/n/@dimforge/rapier2d-compat/dist/rapier.mjs')).default;await RAP.init()}return RAP}

const BUILD={
 text(box,l,s){box.classList.add('txt');box.style.fontSize=(l.size||110)+'px';if(l.font)box.style.fontFamily=fam(l.font);if(l.weight)box.style.fontWeight=l.weight;if(l.color)box.style.color=col(l.color);if(l.align)box.style.textAlign=l.align;if(l.lineHeight)box.style.lineHeight=l.lineHeight;if(l.glow)box.classList.add('glow');
  let host=box;if(l.slab){box.classList.add('slab');box.style.color=TH.slabink||TH.ink;const f=el('fib',box),p=el('pap',box),cp=tornPoly((l.seed||l.text.length)*3+1);f.style.clipPath=cp;p.style.clipPath=cp;host=el('tx',box)}
  words(host,l.text);const mw=l.fit||l.maxW||W-120,cw=box.offsetWidth;if(l.fit||cw>mw)box.style.fontSize=(l.size||110)*mw/cw+'px';
  if(l.shadow??(s.onFootage&&!l.slab))box.style.textShadow='0 4px 18px rgba(0,0,0,.55),0 0 4px rgba(0,0,0,.35)';return host},
 counter(box,l,s,t){box.classList.add('txt','num');if(l.glow!==false)box.classList.add('glow');box.style.fontSize=(l.size||190)+'px';box.style.color=col(l.color||'accent');const o={v:l.from||0},dp=l.decimals||0,yr=l.grouping===false||(l.grouping==null&&!dp&&l.to>=1000&&l.to<=2200&&(l.from||0)>=1000),f=v=>(l.prefix||'')+v.toLocaleString('en-US',{minimumFractionDigits:dp,maximumFractionDigits:dp,useGrouping:!yr})+(l.suffix||'');
  const up=()=>{box.textContent=f(o.v)};up();const d=l.countDur||1;tl.to(o,{v:l.to,duration:d,ease:'power3.out',onUpdate:up},t);media.push({fn:up});ev(t+d*.92,'tick');return box},
 image(box,l){const i=new Image();i.src='/p/'+l.asset;const w=l.w||600;box.style.width=w+'px';if(l.flip)i.style.transform='scaleX(-1)';box.append(i);waits.push(i.decode());
  const f=l.frame||'none',sh='0 18px 40px rgba(0,0,0,.28),0 3px 8px rgba(0,0,0,.18)';
  if(f==='polaroid')Object.assign(box.style,{background:'#FBFAF6',padding:`${w*.045}px ${w*.045}px ${w*.16}px`,boxShadow:sh});
  if(f==='card'){i.style.borderRadius=w*.06+'px';box.style.borderRadius=w*.06+'px';box.style.boxShadow=sh}
  if(f==='circle'){i.style.cssText+=`;aspect-ratio:1;object-fit:cover;border-radius:50%;object-position:${l.focus||'50% 35%'}`;box.style.borderRadius='50%';box.style.boxShadow=sh;box.style.border=`${w*.025}px solid ${TH.paper}`}
  if(f==='tape'){box.style.boxShadow=sh;for(const [x,r] of [['8%',-14],['72%',11]])el('',box,`position:absolute;top:-${w*.035}px;left:${x};width:${w*.22}px;height:${w*.075}px;background:rgba(240,232,200,.82);transform:rotate(${r}deg);box-shadow:0 2px 4px rgba(0,0,0,.15)`)}
  return box},
 clip(box,l,s,t){const i=new Image();box.style.width=(l.w||600)+'px';box.append(i);if(l.radius){i.style.borderRadius=l.radius+'px'}frameLayer(i,l.clip,t,l.from||0,l.rate||1,l.loop??true);return box},
 presenter(box,l,s){const i=new Image();const w=l.w||W;box.style.width=w+'px';box.append(i);const c=l.cutout?R.source.matte:R.source.frames;frameLayer(i,c,s.start,s.src?s.src[0]:0);
  if(l.fit==='cover'){i.style.cssText=`width:${w}px;height:${l.h||H}px;object-fit:cover;object-position:${l.focus||'50% 30%'}`}if(l.popout){const h=w*H/W,r=l.popout.r,cx=w/2+((l.popout.x??W/2)-(l.x??W/2)),cy=h/2+(l.popout.y-(l.y??H/2));i.style.clipPath=`path('M ${cx-r} -400 L ${cx-r} ${cy} A ${r} ${r} 0 0 0 ${cx+r} ${cy} L ${cx+r} -400 Z')`}if(l.dim)i.style.filter=`brightness(${1-l.dim})`;return box},
 shape(box,l){const w=l.w||400,h=l.h||w;box.style.cssText+=`width:${w}px;height:${h}px;background:${col(l.color||'accent')};border-radius:${l.shape==='rect'?(l.radius||0)+'px':l.shape==='blob'?'38% 62% 55% 45%/48% 40% 60% 52%':'50%'};`;if(l.shape==='star')box.style.cssText+='border-radius:0;clip-path:polygon(50% 0,57% 40%,100% 50%,57% 60%,50% 100%,43% 60%,0 50%,43% 40%);';if(l.shape==='torn')box.style.cssText+=`border-radius:0;clip-path:${tornPoly(l.seed||5)};`;if(l.blur)box.style.filter=`blur(${l.blur}px)`;return box},
 ring(box,l,s,t){const w=l.w||600,r=w/2-6;box.style.width=box.style.height=w+'px';const id='r'+Math.random().toString().slice(2);const uid='m'+(BUILD._n=(BUILD._n||0)+1);
  box.innerHTML=`<svg width="${w}" height="${w}" style="overflow:visible"><mask id="${uid}"><circle class="d" cx="${w/2}" cy="${w/2}" r="${r}" fill="none" stroke="#fff" stroke-width="20" pathLength="1" stroke-dasharray="1" transform="rotate(-90 ${w/2} ${w/2})"/></mask><circle cx="${w/2}" cy="${w/2}" r="${r}" fill="none" stroke="${col(l.color||'ink')}" stroke-width="${l.stroke||5}" stroke-dasharray="${l.solid?'none':'15 11'}" mask="url(#${uid})"/></svg>`;
  tl.fromTo(box.querySelector('.d'),{strokeDashoffset:1},{strokeDashoffset:0,duration:l.drawDur||.9,ease:'power2.inOut'},t);return box},
 circletext(box,l,s,t){const w=l.w||900,r=w/2-60,uid='c'+(BUILD._n=(BUILD._n||0)+1);box.style.width=box.style.height=w+'px';const ws=l.text.split(' '),tot=ws.reduce((q,x)=>q+x.length+2.2,0);let acc=0;
  ws.forEach((x,i)=>{const k0=x.length+2.2,a=(l.startAngle??-90)+(acc+k0/2)/tot*(l.sweep||360);acc+=k0;const h=el('',box,`position:absolute;left:50%;top:50%;transform:rotate(${a+90}deg) translateY(${-r}px)`);const up=((a%360)+360)%360,flip=up>0&&up<180;const k=el('txt cwd',h,`position:absolute;transform:translate(-50%,-50%)${flip?' rotate(180deg)':''};font-size:${l.size||104}px;color:${col(l.color||'ink')}`);k.textContent=x;
   const at=l.wordTimes?.[i]??t+i*.14;tl.fromTo(h,{opacity:0,scale:.7,filter:'blur(12px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:.4,ease:'back.out(1.6)'},at)});return box},
 draw(box,l,s,t){const w=l.w||400;box.style.width=w+'px';box.innerHTML=l.svg||`<svg viewBox="${l.viewBox||'0 0 400 200'}" width="${w}" style="overflow:visible;display:block"><path d="${l.d}" fill="none" stroke="${col(l.color||'accent')}" stroke-width="${l.stroke||12}" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const g=box.querySelector('svg');if(l.svg){g.style.width='100%';g.style.height='auto'}
  const ps=[...box.querySelectorAll('path,line,polyline,circle,rect,ellipse')],d=l.drawDur||.6;ps.forEach((p,i)=>{if(getComputedStyle(p).stroke==='none')return;p.setAttribute('pathLength',1);p.style.strokeDasharray='1 1';tl.fromTo(p,{strokeDashoffset:1.02},{strokeDashoffset:0,duration:l.svg?.7:d,ease:'power2.inOut'},t+(l.svg?i*d*2/ps.length:i*d*.8))});return box},
 callout(box,l,s,t){ // UI-style pointer: dot on the object, line, label chip. x,y = the point; dx,dy = chip offset
  const dx=l.dx??260,dy=l.dy??-180,X=Math.abs(dx),Y=Math.abs(dy);const c=col(l.color||'ink');
  const g=el('',box,`position:absolute;left:0;top:0`);g.innerHTML=`<svg width="1" height="1" style="overflow:visible;position:absolute"><polyline points="0,0 ${dx*.45},${dy} ${dx},${dy}" fill="none" stroke="${c}" stroke-width="5" pathLength="1" stroke-dasharray="1 1"/></svg>`;
  const d=el('',box,`position:absolute;width:26px;height:26px;margin:-13px;border-radius:50%;background:${col('accent')};border:5px solid ${TH.chipink}`);
  const p=el('pill',box,`position:absolute;left:${dx}px;top:${dy}px;font-size:${l.size||38}px`);p.textContent=l.text;gsap.set(p,{xPercent:dx<0?-100:0,yPercent:-50});
  tl.fromTo(d,{scale:0},{scale:1,duration:.3,ease:'back.out(3)'},t).fromTo(g.querySelector('polyline'),{strokeDashoffset:1.01},{strokeDashoffset:0,duration:.35,ease:'power2.inOut'},t+.12).fromTo(p,{opacity:0,scaleX:.3,transformOrigin:dx<0?'100% 50%':'0% 50%'},{opacity:1,scaleX:1,duration:.4,ease:'back.out(1.6)'},t+.36);ev(t,'pop');return box},
 bars(box,l,s,t){const w=l.w||840,mx=l.max||Math.max(...l.items.map(i=>i.value));box.style.width=w+'px';l.items.forEach((it,i)=>{const r=el('',box,`margin:0 0 ${l.gap||34}px;font-size:${l.size||44}px;font-weight:700;letter-spacing:-.02em`);const a=el('',r,'display:flex;justify-content:space-between;margin-bottom:10px');const n=el('',a);n.textContent=it.label;const v=el('num',a);const b=el('',r,`height:${l.barH||54}px;border-radius:12px;background:${col(it.color||(it.hero?'accent':'accent2'))};width:${it.value/mx*100}%;transform-origin:0 50%`);
   const o={v:0},up=()=>{v.textContent=(l.prefix||'')+Math.round(o.v).toLocaleString('en-US')+(l.suffix||'')};up();media.push({fn:up});tl.fromTo(b,{scaleX:0},{scaleX:1,duration:.8,ease:'expo.out'},t+i*.14).to(o,{v:it.value,duration:.8,ease:'expo.out'},t+i*.14).fromTo(a,{opacity:0,x:-30},{opacity:1,x:0,duration:.4,ease:'power3.out'},t+i*.14)});return box},
 async pile(box,l,s,t){ // cutouts or words fall and stack with real physics (Rapier), baked to keyframes
  const X=await rapier(),w=new X.World({x:0,y:28}),K=100,floor=(l.floor??600)/K,half=(l.w||1000)/2/K,rn=rng(l.seed||7);
  const wall=(x,y,a,b)=>w.createCollider(X.ColliderDesc.cuboid(a,b).setTranslation(x,y).setFriction(.8));wall(0,floor+1,30,1);wall(-half-1,0,1,60);wall(half+1,0,1,60);
  const n=Math.round((l.sim||Math.max(2,s.end-t+.6))*FPS),bodies=[];
  for(let i=0;i<l.items.length;i++){const it=l.items[i],e=el('box',box);let bw,bh;if(it.asset){const im=new Image();im.src='/p/'+it.asset;await im.decode();bw=it.w||260;bh=bw*im.naturalHeight/im.naturalWidth;e.style.width=bw+'px';e.append(im)}else{e.className='box pill';e.style.fontSize=(it.size||54)+'px';e.style.background=col(it.color||'accent');e.style.color=col(it.ink||'paper');e.textContent=it.text;bw=e.offsetWidth;bh=e.offsetHeight}
   const bd=X.RigidBodyDesc.dynamic().setTranslation((rn()-.5)*half*1.2,-(11+i*2)).setRotation((rn()-.5)*(it.asset?1.4:.35));if(!it.asset&&!l.tumble)bd.lockRotations();const b=w.createRigidBody(bd);const pw=it.asset?1:.45,q=it.asset?.9:1,pts=[];for(let z=0;z<24;z++){const g=z/24*6.28318,cx=Math.cos(g),sy=Math.sin(g);pts.push(Math.sign(cx)*Math.abs(cx)**pw*bw/2/K*q,Math.sign(sy)*Math.abs(sy)**pw*bh/2/K*q)}w.createCollider(X.ColliderDesc.convexHull(new Float32Array(pts)).setRestitution(.28).setFriction(.7),b);bodies.push({e,b,f:[]})}
  w.timestep=1/FPS;for(let k=0;k<n;k++){w.step();bodies.forEach(o=>{const p=o.b.translation();o.f.push([p.x*K,p.y*K,o.b.rotation()*57.2958])})}
  media.push({fn(T){const k=Math.max(0,Math.min(n-1,Math.round((T-t)*FPS)));bodies.forEach(o=>{const f=o.f[k];o.e.style.transform=`translate(-50%,-50%) translate(${f[0]}px,${f[1]}px) rotate(${f[2]}deg)`})}});ev(t+.75,'thud');return box},
};
const NOIN=new Set(['ring','circletext','draw','callout','bars','pile']);

const fxTop=el('fill',null,'pointer-events:none;overflow:hidden');
const scenes=[];
for(const s of R.scenes){s.onFootage=s.layers.some(l=>l.type==='presenter'&&!l.cutout);const d=el('scene',stage);s.el=d;scenes.push(s);backdrop(d,s);const cam=el('cam',d);
 const c=s.camera||'push';const T0=s.start-.4,D=s.dur+.8;
 if(c==='push')tl.fromTo(cam,{scale:1},{scale:1.055,duration:D,ease:'none'},T0);else if(c==='pull')tl.fromTo(cam,{scale:1.09},{scale:1,duration:D,ease:'none'},T0);else if(c==='drift')tl.fromTo(cam,{x:-22,scale:1.04},{x:22,scale:1.04,duration:D,ease:'none'},T0);
 for(const p of s.punch||[]){tl.fromTo(d,{scale:1},{scale:1.07,duration:.09,ease:'power3.out',immediateRender:false},p).to(d,{scale:1,duration:.4,ease:'power3.out'},p+.09);ev(p,'thud')}
 for(const l of s.layers){const pos=el('pos',cam,`left:${l.x??W/2}px;top:${l.y??H/2}px;transform:rotate(${l.rotate||0}deg)${l.opacity!=null?`;opacity:${l.opacity}`:''}`),par=el('par',pos),hold=el('hold',par),an=el('anim',hold),box=el('box',an);
  box.dataset.type=l.type;box.dataset.id=l.id||l.type;l.scene=s.id;const o={twos:l.twos??TH.twos,...l};const t=l.t;
  const host=await BUILD[l.type](box,l,s,t);let d0=.4;
  const persistent=l.type==='presenter';
  if(l.type==='text'){const k=l.in||'blur-words';d0=TEXT_IN[k](tl,host,t,o);if(l.slab){ITEM_IN['stamp'](tl,an,t-.05,o);tl.set(pos,{visibility:'hidden'},0).set(pos,{visibility:'visible'},t-.05)}
   box.querySelectorAll('.mk').forEach((m,i)=>tl.fromTo(m,{scaleX:0},{scaleX:1,duration:.35,ease:'power3.inOut'},t+Math.min(d0,.5)+i*.1));ev(t,k==='slam'?'thud':k==='typewriter'?'type':l.quiet?null:'soft')}
  else if(!NOIN.has(l.type)&&!(persistent&&!l.in)){const k=l.in||'pop';ITEM_IN[k](tl,an,t,o);tl.set(pos,{visibility:'hidden'},0).set(pos,{visibility:'visible'},t);if(l.type!=='shape'&&k!=='none')ev(t+(k==='drop'?.28:0),'sfx' in l?l.sfx:(k==='stamp'||k==='drop'?'thud':/slide|rise/.test(k)?'whoosh':'pop'))}
  else if(l.type==='ring')ev(t,'soft');
  const te=l.tEnd??s.end+.6;const hk=l.hold||(['image','clip'].includes(l.type)?(TH.twos?'wobble':'float'):'none');if(!persistent)HOLD[hk](tl,hold,t+(TH.twos?0:.5),Math.max(.5,te-t));
  if(l.depth)tl.fromTo(par,{y:l.depth*30},{y:-l.depth*30,duration:D,ease:'none'},T0);
  if(l.tEnd!=null){OUT[l.out||'blur'](tl,an,l.tEnd);tl.set(pos,{visibility:'hidden'},l.tEnd+.6)}}
}
stage.append(fxTop);
scenes.forEach((s,i)=>{const n=scenes[i+1],tr=i?TRANS[s.transition?.type||'cut']:null,trn=n?TRANS[n.transition?.type||'cut']:null;const d=i?(s.transition?.dur||tr.d):0,dn=n?(n.transition?.dur||trn.d):0;
 const on=i?s.start-d/2:0;tl.set(s.el,{visibility:'visible'},on);if(n)tl.set(s.el,{visibility:'hidden'},n.start+dn/2+.02);s.on=on;s.off=n?n.start+dn/2:1e9;
 if(i){tr.f(tl,scenes[i-1].el,s.el,s.start,d,fxTop,TH,s.transition||{});ev(s.start-d/2,{cut:null,flash:'flash',tear:'paper',dots:'soft'}[s.transition?.type||'cut']===undefined?'whoosh':{cut:null,flash:'flash',tear:'paper',dots:'soft'}[s.transition?.type||'cut'])}});
// captions
const cap=R.captions;if(cap&&cap.style!=='none')for(const c of cap.chunks){const e=el('cap',stage,`top:${c.y??cap.y}px;font-size:${cap.size}px;color:${cap.color||(c.foot?'#fff':TH.ink)};visibility:hidden;transform:translateY(-50%)${(cap.shadow??c.foot)?';text-shadow:0 3px 14px rgba(0,0,0,.65),0 0 3px rgba(0,0,0,.6)':''}`);e.dataset.cap=1;
  c.words.forEach(w=>{const q=document.createElement('span');q.className='cw';q.textContent=w.w;if(w.e){q.style.color=TH.accent;q.style.fontFamily='var(--serif)';q.style.fontStyle='italic';q.style.fontSize='1.16em'}e.append(q);e.append(' ');
   if(cap.style==='pop')tl.fromTo(q,{opacity:0,scale:.6,y:18},{opacity:1,scale:1,y:0,duration:.2,ease:'back.out(2)'},w.s);
   else if(cap.style==='karaoke')tl.fromTo(q,{opacity:.35},{opacity:1,duration:.08},w.s);
   else if(cap.style==='box'){q.style.padding='.02em .14em';q.style.borderRadius='.16em';tl.set(q,{backgroundColor:TH.accent},w.s).set(q,{backgroundColor:'rgba(0,0,0,0)'},w.t)}});
  tl.set(e,{visibility:'visible'},c.s).set(e,{visibility:'hidden'},c.e)}
// lens: dark edges + grain (moves on fours)
if(M.background!=='transparent'){const g=TH.edge;el('edge',stage,`top:0;height:210px;background:linear-gradient(${g},transparent)`);el('edge',stage,`bottom:0;height:260px;background:linear-gradient(transparent,${g})`);
 const cv=document.createElement('canvas');cv.width=cv.height=256;const x=cv.getContext('2d'),im=x.createImageData(256,256),r=rng(3);for(let i=0;i<im.data.length;i+=4){const v=r()*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255}x.putImageData(im,0,0);
 const gr=el('fill',stage,`background:url(${cv.toDataURL()});opacity:${TH.grain};mix-blend-mode:overlay`);media.push({fn(t){const k=Math.floor(t*8);gr.style.backgroundPosition=`${(k*97)%256}px ${(k*57)%256}px`}})}
tl.set({},{},R.duration);
await Promise.all(waits);
window.seek=async t=>{tl.time(Math.min(t,R.duration-1e-3)+1e-4);const w=[];for(const m of media){if(m.fn){m.fn(t);continue}const sc=m.img.closest('.scene');if(sc&&sc.style.visibility==='hidden')continue;const u=m.url(t);if(m.cur!==u){m.cur=u;m.img.src=u;w.push(m.img.decode().catch(()=>{throw Error('frame missing: '+u)}))}}await Promise.all(w)};
window.audit=t=>{const out=[];if(scenes.some((s,i)=>i&&Math.abs(t-s.start)<=(s.start-s.on)+.04))return out;const vis=e=>{for(let n=e;n&&n!==stage;n=n.parentElement){const c=getComputedStyle(n);if(c.visibility==='hidden'||+c.opacity<.4)return false}return true};
 const T=[...stage.querySelectorAll('.box.txt,.pill,.cap,.cwd')].filter(e=>vis(e)&&!e.closest('[data-type=pile]')).map(e=>{const rs=e.dataset.cap?[...e.children].map(c=>c.getBoundingClientRect()):[e.getBoundingClientRect()];const r={l:Math.min(...rs.map(a=>a.left)),t:Math.min(...rs.map(a=>a.top)),r:Math.max(...rs.map(a=>a.right)),b:Math.max(...rs.map(a=>a.bottom))};return{n:(e.dataset.cap?'caption ':'')+'"'+e.textContent.trim().slice(0,30)+'"',cap:!!e.dataset.cap,...r}});
 T.forEach(a=>{if(a.l<30||a.r>W-30)out.push('cut off or touching the side: '+a.n);if(a.t<180)out.push('under the app top bar: '+a.n);if(a.b>H-330)out.push('under the app caption area: '+a.n)});
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i],b=T[j],w=Math.min(a.r,b.r)-Math.max(a.l,b.l),h=Math.min(a.b,b.b)-Math.max(a.t,b.t);if(w>12&&h>12&&w*h>.06*Math.min((a.r-a.l)*(a.b-a.t),(b.r-b.l)*(b.b-b.t)))out.push(`text overlap: ${a.n} and ${b.n}`)}return out};
window.reel={duration:R.duration,events:events.sort((a,b)=>a.t-b.t)};await seek(0);window.ready=true;
