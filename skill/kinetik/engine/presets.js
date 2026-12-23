// Every preset is (tl, el, t, opt) => duration. All motion lives on one paused timeline, so any frame can be drawn on its own.
const st=(o,d)=>o.twos?`steps(${Math.max(2,Math.round(d*12))})`:null;
const E=(o,d,e)=>st(o,d)||e;
const from=(tl,el,t,a,b)=>tl.fromTo(el,a,{...b,immediateRender:true},t);
export const TEXT_IN={
 'blur-words':(tl,el,t,o)=>{const w=el.querySelectorAll('.w');from(tl,w,t,{opacity:0,y:44,filter:'blur(16px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.55,ease:'expo.out',stagger:o.stagger??.1});return .55+w.length*.1},
 'blur-letters':(tl,el,t,o)=>{const c=el.querySelectorAll('.ch');from(tl,c,t,{opacity:0,filter:'blur(14px)',x:14},{opacity:1,x:0,filter:'blur(0px)',duration:.4,ease:'power3.out',stagger:.025});return .4+c.length*.025},
 'mask-up':(tl,el,t,o)=>{const c=el.querySelectorAll('.w');c.forEach(w=>{if(!w.parentNode.classList.contains('mask')){const m=document.createElement('span');m.className='mask';w.replaceWith(m);m.append(w)}});from(tl,c,t,{yPercent:125},{yPercent:0,duration:.6,ease:'expo.out',stagger:.07});return .7},
 'pop':(tl,el,t,o)=>{from(tl,el.querySelectorAll('.w'),t,{opacity:0,scale:.4},{opacity:1,scale:1,duration:.38,ease:E(o,.38,'back.out(2.2)'),stagger:.08});return .5},
 'slam':(tl,el,t,o)=>{from(tl,el,t,{opacity:0,scale:2.3,filter:'blur(12px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:.26,ease:'power4.in'});tl.fromTo(el,{rotation:-1.4},{rotation:0,duration:.35,ease:'elastic.out(1.2,.35)',immediateRender:false},t+.26);return .3},
 'typewriter':(tl,el,t,o)=>{const c=el.querySelectorAll('.ch');from(tl,c,t,{opacity:0},{opacity:1,duration:.001,ease:'none',stagger:.045});return c.length*.045},
 'elastic':(tl,el,t,o)=>{from(tl,el.querySelectorAll('.ch'),t,{opacity:0,scaleY:2.2,scaleX:.6,y:-60},{opacity:1,scaleY:1,scaleX:1,y:0,duration:.8,ease:'elastic.out(1,.5)',stagger:.03});return .8},
 'ransom':(tl,el,t,o)=>{const c=[...el.querySelectorAll('.ch')].filter(x=>x.textContent.trim());c.forEach((x,i)=>{const p=[['#F3EEE1','#1d1a17'],['#D2352B','#F3EEE1'],['#1d1a17','#F3EEE1'],['#E8B23A','#1d1a17']][(i*7+3)%4];Object.assign(x.style,{background:p[0],color:p[1],padding:'.04em .12em',margin:'0 .03em',fontFamily:i%3==1&&!/\d/.test(x.textContent)?'var(--serif)':'var(--sans)',boxShadow:'0 6px 12px rgba(0,0,0,.35)'});tl.set(x,{rotation:((i*37)%13)-6},0)});from(tl,c,t,{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.16,ease:'steps(2)',stagger:.07});return c.length*.07+.16},
 'none':()=>0};
export const ITEM_IN={
 'pop':(tl,el,t,o)=>{from(tl,el,t,{opacity:0,scale:.3,rotation:-10},{opacity:1,scale:1,rotation:0,duration:.55,ease:E(o,.55,'back.out(1.9)')});return .55},
 'drop':(tl,el,t,o)=>{from(tl,el,t,{y:-1500,rotation:14},{y:0,rotation:0,duration:.75,ease:E(o,.75,'bounce.out')});return .75},
 'slide-left':(tl,el,t,o)=>{from(tl,el,t,{x:-1300,rotation:-9},{x:0,rotation:0,duration:.65,ease:E(o,.65,'back.out(1.15)')});return .65},
 'slide-right':(tl,el,t,o)=>{from(tl,el,t,{x:1300,rotation:9},{x:0,rotation:0,duration:.65,ease:E(o,.65,'back.out(1.15)')});return .65},
 'rise':(tl,el,t,o)=>{from(tl,el,t,{y:1300},{y:0,duration:.75,ease:E(o,.75,'expo.out')});return .75},
 'spin':(tl,el,t,o)=>{from(tl,el,t,{scale:0,rotation:-200},{scale:1,rotation:0,duration:.8,ease:E(o,.8,'back.out(1.4)')});return .8},
 'blur':(tl,el,t,o)=>{from(tl,el,t,{opacity:0,scale:1.25,filter:'blur(30px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:.6,ease:'power3.out'});return .6},
 'stamp':(tl,el,t,o)=>{from(tl,el,t,{opacity:0,scale:2},{opacity:1,scale:1,duration:.2,ease:E(o,.2,'power4.in')});return .2},
 'flip':(tl,el,t,o)=>{from(tl,el,t,{rotationY:-100,opacity:0,transformPerspective:1400},{rotationY:0,opacity:1,transformPerspective:1400,duration:.7,ease:E(o,.7,'back.out(1.3)')});return .7},
 'hinge':(tl,el,t,o)=>{from(tl,el,t,{rotation:-75,opacity:0,transformOrigin:'0px -400px'},{rotation:0,opacity:1,duration:1,ease:E(o,1,'elastic.out(1,.55)')});return .8},
 'none':()=>0};
export const HOLD={
 'float':(tl,el,t,d)=>tl.to(el,{y:-16,duration:1.3,ease:'sine.inOut',yoyo:true,repeat:Math.ceil(d/1.3)},t),
 'breathe':(tl,el,t,d)=>tl.to(el,{scale:1.035,duration:1.1,ease:'sine.inOut',yoyo:true,repeat:Math.ceil(d/1.1)},t),
 'wobble':(tl,el,t,d)=>{for(let i=0;i<d*6;i++)tl.set(el,{rotation:[-1.3,.6,1.2,-.5][i%4],x:[0,2,-1,1][i%4]},t+i/6)}, // paper boil, on fours
 'spin':(tl,el,t,d)=>tl.to(el,{rotation:d*14,duration:d,ease:'none'},t),
 'grow':(tl,el,t,d)=>tl.to(el,{scale:1.12,duration:d,ease:'none'},t),
 'none':()=>{}};
export const OUT={
 'fade':(tl,el,t)=>tl.to(el,{opacity:0,duration:.25,ease:'power2.in'},t),
 'pop':(tl,el,t)=>tl.to(el,{scale:0,opacity:0,duration:.28,ease:'back.in(2)'},t),
 'blur':(tl,el,t)=>tl.to(el,{opacity:0,filter:'blur(18px)',y:-30,duration:.32,ease:'power2.in'},t),
 'fly-up':(tl,el,t)=>tl.to(el,{y:-1700,duration:.45,ease:'power3.in'},t),
 'fall':(tl,el,t)=>tl.to(el,{y:1700,rotation:22,duration:.55,ease:'power2.in'},t),
 'fly-left':(tl,el,t)=>tl.to(el,{x:-1500,duration:.42,ease:'power3.in'},t),
 'fly-right':(tl,el,t)=>tl.to(el,{x:1500,duration:.42,ease:'power3.in'},t),
 'none':()=>{}};
// Transitions run centred on the cut time T. a = outgoing scene, b = incoming, fx = layer above both.
const div=(p,s)=>{const d=document.createElement('div');d.style.cssText='position:absolute;'+s;p.append(d);return d};
export const TRANS={
 'cut':{d:0,f(){}},
 'shapes':{d:.8,f(tl,a,b,T,d,fx,c){ // big soft colour shapes sweep past the lens and hide the cut
   const R=[[c.accent3,2100,-.45,.62],[c.accent2,2300,-.55,.28],[c.accent,1500,.1,.95]];
   R.forEach(([col,s,x,y],i)=>{const e=div(fx,`width:${s}px;height:${s}px;left:${x*1080}px;top:${y*1920-s/2}px;border-radius:${i==2?'50%':'38% 62% 55% 45%'};background:${col};filter:blur(26px);opacity:0`);
    tl.set(e,{opacity:1},T-d/2).fromTo(e,{x:-1900,y:700,rotation:-40,scale:.8},{x:1900,y:-700,rotation:50,scale:1.35,duration:d,ease:'power2.inOut',immediateRender:true},T-d/2+i*.03).set(e,{opacity:0},T+d/2+.1)});
   tl.fromTo(b,{opacity:0},{opacity:1,duration:.12,ease:'none',immediateRender:true},T-.06)}},
 'whip':{d:.46,f(tl,a,b,T,d){tl.fromTo(a,{x:0,filter:'blur(0px)'},{x:-1080,filter:'blur(22px)',duration:d,ease:'expo.inOut',immediateRender:false},T-d/2).fromTo(b,{x:1080,filter:'blur(22px)'},{x:0,filter:'blur(0px)',duration:d,ease:'expo.inOut'},T-d/2)}},
 'zoom':{d:.5,f(tl,a,b,T,d){tl.fromTo(a,{scale:1,opacity:1,filter:'blur(0px)'},{scale:2.4,filter:'blur(20px)',duration:d*.55,ease:'power3.in',immediateRender:false},T-d/2).fromTo(b,{opacity:0},{opacity:1,duration:.1,ease:'none'},T-.02).fromTo(b,{scale:.72,filter:'blur(14px)'},{scale:1,filter:'blur(0px)',duration:d*.6,ease:'expo.out'},T-.02)}},
 'push':{d:.6,f(tl,a,b,T,d){tl.fromTo(a,{y:0},{y:-1920,duration:d,ease:'expo.inOut',immediateRender:false},T-d/2).fromTo(b,{y:1920},{y:0,duration:d,ease:'expo.inOut'},T-d/2)}},
 'iris':{d:.6,f(tl,a,b,T,d,fx,c,o){const x=(o.x??540),y=(o.y??960);tl.fromTo(b,{clipPath:`circle(0px at ${x}px ${y}px)`},{clipPath:`circle(2300px at ${x}px ${y}px)`,duration:d,ease:'power3.inOut'},T-d/2)}},
 'tear':{d:.6,f(tl,a,b,T,d,fx,c,o){ // a torn strip of paper is dragged up the frame, new scene underneath
   const H=300,e=div(fx,`left:-160px;width:1400px;height:${H}px;top:0;filter:drop-shadow(0 -14px 18px rgba(0,0,0,.4));opacity:0`),i=div(e,`inset:0;background:repeating-linear-gradient(2deg,#fff 0 9px,#f4f1ea 9px 13px,#fbf9f4 13px 30px);clip-path:${tornPoly(11,.13,.002,90)}`);
   tl.set(e,{opacity:1},T-d/2).fromTo(e,{y:1920},{y:-H,duration:d,ease:'steps('+Math.round(d*15)+')'},T-d/2).set(e,{opacity:0},T+d/2)
     .fromTo(b,{clipPath:'inset(2070px 0px 0px 0px)'},{clipPath:'inset(-150px 0px 0px 0px)',duration:d,ease:'steps('+Math.round(d*15)+')'},T-d/2)}},
 'dots':{d:.6,f(tl,a,b,T,d){b.style.webkitMaskImage='radial-gradient(circle,#000 var(--r),transparent calc(var(--r) + 1.5px))';b.style.webkitMaskSize='72px 72px';tl.fromTo(b,{'--r':'0px'},{'--r':'54px',duration:d,ease:'power2.inOut'},T-d/2).set(b,{webkitMaskImage:'none'},T+d/2)}},
 'flash':{d:.24,f(tl,a,b,T,d,fx){const e=div(fx,'inset:0;background:#fff;opacity:0');tl.to(e,{opacity:1,duration:d*.4,ease:'power2.in'},T-d*.4).to(e,{opacity:0,duration:d*.9,ease:'power2.out'},T);tl.fromTo(b,{opacity:0},{opacity:1,duration:.001},T)}},
 'blur':{d:.5,f(tl,a,b,T,d){tl.fromTo(a,{filter:'blur(0px)'},{filter:'blur(30px)',duration:d/2,ease:'power2.in',immediateRender:false},T-d/2).fromTo(b,{opacity:0,filter:'blur(30px)'},{opacity:1,filter:'blur(0px)',duration:d*.7,ease:'power2.out'},T-d*.2)}},
};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export function tornPoly(seed,ay=.05,ax=.012,n=46){const r=rng(seed),p=[],f=x=>(x*100).toFixed(2)+'%';
 for(let i=0;i<=n;i++)p.push(f(i/n)+' '+f(r()*ay));for(let i=1;i<14;i++)p.push(f(1-r()*ax)+' '+f(ay+i/14*(1-2*ay)));
 for(let i=n;i>=0;i--)p.push(f(i/n)+' '+f(1-r()*ay));for(let i=13;i>0;i--)p.push(f(r()*ax)+' '+f(ay+i/14*(1-2*ay)));return`polygon(${p.join(',')})`}
