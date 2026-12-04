/* Vihaan & Tara intro: clouds + fireworks. Plain JS, no dependencies.
   Needs the #vt-intro markup (see snippet.html) placed as the first thing inside <body>.
   Events it fires on window:
     'vt-intro-tap'  : synchronously inside the guest's tap (safe place to start music on iOS)
     'vt-intro-unlock': page scrolling is allowed again (restart smooth scroll, refresh scroll triggers)
     'vt-intro-done' : the intro has finished and removed itself; start the site's own fireworks now
   window.__vtIntroDone is set to true at the end (or at once on a return visit), for components that mount later.
   First visit only: the inline <head> script in snippet.html sets window.__vtShowIntro; ?intro always shows it.
   window.vtReplayIntro() clears the flag and reloads with ?intro (for a footer "Replay the intro" link). */
(function(){
  // footer "Replay the intro" link can call this on any visit
  window.vtReplayIntro=()=>{ try{ localStorage.removeItem('vt-intro-seen'); }catch(_){} location.href='/?intro'; };
  const cv=document.getElementById('vt-intro'); if(!cv) return;
  // return visit (decided by the inline <head> script): remove the intro before anything else happens
  if(window.__vtShowIntro===false){ cv.remove(); document.documentElement.classList.remove('vt-lock'); window.__vtIntroDone=true; return; }
  // first visit or ?intro: give the clouds their real addresses (the head script has already started downloading them)
  cv.querySelectorAll('source[data-srcset]').forEach(s=>{ s.srcset=s.dataset.srcset; s.removeAttribute('data-srcset'); });
  cv.querySelectorAll('img[data-src]').forEach(i=>{ i.src=i.dataset.src; i.removeAttribute('data-src'); });
  const html=document.documentElement; html.classList.add('vt-lock'); try{ history.scrollRestoration='manual'; }catch(_){}
  scrollTo(0,0);
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches, phone=innerWidth<700;
  const timers=[];

  /* the four cloud layers: side, layer, size vs screen, where the cloud edge sits in the image (share of its width), vertical shift */
  const LAYERS={'far-l':['l','far',1.00,.62,0],'far-r':['r','far',1.00,.31,0],'near-l':['l','near',1.12,.62,.07],'near-r':['r','near',1.12,.42,-.05]};
  function place(){
    const W=innerWidth, H=innerHeight, base=Math.max(H*1.04,W*.78);
    cv.querySelectorAll('.vt-bank').forEach(el=>{
      const [side,layer,k,anchor,dy]=LAYERS[el.dataset.layer], S=base*k, left=W/2-S*anchor, top=(H-S)/2+dy*H;
      Object.assign(el.style,{width:S+'px',height:S+'px',left:left+'px',top:top+'px',transformOrigin:side==='l'?'0% 50%':'100% 50%'});
      el.dataset.out = side==='l' ? -(left+S*.9)-40 : (W-left-S*.1)+40;
      el.dataset.scale = layer==='near'?1.28:1.06;
    });
  }
  // clouds fade in as each image arrives (instant if already cached), so nothing pops in on a slow connection
  /* real firework footage: starts loading only once all four clouds are in, so it never competes with them */
  const [BURST1,BURST2]=phone?[0.29,0.58]:[0,0.29], vid=cv.querySelector('.vt-real'); let clouds=0;
  const loadVid=()=>{ if(!vid||reduce) return; const ext=vid.canPlayType('video/webm; codecs="vp9"')?'webm':'mp4';
    vid.preload='auto'; vid.src=`/intro/fireworks${phone?'-m':''}.${ext}`; };
  cv.querySelectorAll('.vt-bank img').forEach(img=>{ const show=()=>{ img.classList.add('vt-in'); if(++clouds===4) loadVid(); };
    if(img.complete&&img.naturalWidth) show(); else { img.addEventListener('load',show,{once:true}); img.addEventListener('error',show,{once:true}); } });
  place(); addEventListener('resize',()=>{ if(!cv.classList.contains('vt-parted')) place(); });

  function fxCanvas(q=1){ const c=document.createElement('canvas'); c.className='vt-fx'; document.body.appendChild(c);
    const r=Math.min(devicePixelRatio||1,phone?1.5:2)*q, W=innerWidth, H=innerHeight; c.width=Math.ceil(W*r); c.height=Math.ceil(H*r);
    const g=c.getContext('2d'); g.setTransform(r,0,0,r,0,0); return {c,g,W,H}; }

  /* a rocket climbing up through the clouds */
  function rise(x0,y0,x1,y1,ms){ const {c,g,W,H}=fxCanvas(), S=[], t0=performance.now();
    (function f(now){ const k=Math.max(0,Math.min(1,(now-t0)/ms)), e=1-Math.pow(1-k,2.6), x=x0+(x1-x0)*e+Math.sin(k*9)*2, y=y0+(y1-y0)*e;
      if(k<1) for(let i=0;i<5;i++) S.push({x:x+(Math.random()-.5)*2,y,vx:(Math.random()-.5)*1.1,vy:Math.random()*1.6+.5,l:1,s:1.1+Math.random()*.9});
      g.globalCompositeOperation='destination-out'; g.fillStyle='rgba(0,0,0,.28)'; g.fillRect(0,0,W,H); g.globalCompositeOperation='lighter';
      if(k<1){ const hd=g.createRadialGradient(x,y,0,x,y,16); hd.addColorStop(0,'rgba(255,255,245,1)'); hd.addColorStop(.25,'rgba(255,236,180,.9)'); hd.addColorStop(1,'rgba(255,170,80,0)'); g.fillStyle=hd; g.fillRect(x-16,y-16,32,32); }
      for(const s of S){ if(s.l<=0) continue; s.x+=s.vx; s.y+=s.vy; s.vy+=.04; s.l-=.03; g.fillStyle=`rgba(255,${225+Math.random()*30|0},${185+Math.random()*50|0},${s.l})`; g.fillRect(s.x,s.y,s.s,s.s); }
      if(k<1||S.some(s=>s.l>0)) requestAnimationFrame(f); else c.remove(); })(t0); }

  /* champagne chrysanthemum shells: few stars with gaps, glittering tails, uneven like real ones */
  const HEAD=(()=>{ const z=24, c=document.createElement('canvas'); c.width=c.height=z; const x=c.getContext('2d'), gr=x.createRadialGradient(z/2,z/2,0,z/2,z/2,z/2);
    gr.addColorStop(0,'rgba(255,255,255,1)'); gr.addColorStop(.16,'rgba(255,248,228,1)'); gr.addColorStop(.38,'rgba(255,226,170,.28)'); gr.addColorStop(1,'rgba(255,210,150,0)'); x.fillStyle=gr; x.fillRect(0,0,z,z); return c; })();
  const TAILCOL=['#ffffff','#fff0cc','#ffd590','#f4b462'];
  let SHOW=null; const BIN=[[],[],[],[]], LN=[[],[],[]];
  function show(){ if(SHOW) return SHOW;
    const fx=fxCanvas(), sm=fxCanvas(.5); sm.c.style.zIndex=2147483000; const {g,W,H}=fx;
    const st={shells:[],puffs:[],flashes:[]}, flashEl=cv.querySelector('.vt-flash');
    let last=performance.now(), t0=last, frame=0, shakeUntil=0; st.shake=ms=>{ shakeUntil=performance.now()+ms; };
    const f=(now)=>{
      const dt=Math.max(0,Math.min(.033,(now-last)/1000)); last=Math.max(last,now); const k60=dt*60;
      if(cv.isConnected && now<shakeUntil){ const q=(shakeUntil-now)/300*(phone?4:6); cv.style.translate=`${(Math.random()-.5)*q}px ${(Math.random()-.5)*q}px`; } else cv.style.translate='';
      g.clearRect(0,0,W,H); g.globalCompositeOperation='lighter';
      for(let i=st.flashes.length-1;i>=0;i--){ const fl=st.flashes[i]; fl.t+=dt; const q=Math.pow(Math.max(0,1-fl.t/.22),1.6); if(fl.t>.22){ st.flashes.splice(i,1); continue; }
        const rg=g.createRadialGradient(fl.x,fl.y,0,fl.x,fl.y,fl.r*(.06+fl.t*.7)); rg.addColorStop(0,`rgba(255,252,240,${.85*q*fl.a})`); rg.addColorStop(.3,`rgba(255,236,200,${.4*q*fl.a})`); rg.addColorStop(1,'rgba(255,220,180,0)'); g.fillStyle=rg; g.fillRect(0,0,W,H); }
      let light=0, alive=0;
      for(const sh of st.shells){ if(sh.delay>0){ sh.delay-=dt; if(sh.delay<=0) sh.onBreak(); else continue; }
        for(const p of sh.stars){ if(p.age>p.L+.35) continue; alive++;
          p.age+=dt; if(p.age<0) continue;
          if(p.age<=p.L){ const dr=Math.pow(p.drag,k60); p.vx*=dr; p.vy=p.vy*dr+p.g*k60; p.x+=(p.vx+p.wind*.06)*k60; p.y+=p.vy*k60;
            p.hx.push(p.x); p.hy.push(p.y); if(p.hx.length>p.N){ p.hx.shift(); p.hy.shift(); } }
          else { p.hx.shift(); p.hy.shift(); }
          const k=Math.min(1,p.age/p.L), fade=k<.62?1:Math.max(0,1-(k-.62)/.38), n=p.hx.length;
          if(n>2){ const cut=[n-1,Math.floor((n-1)*.66),Math.floor((n-1)*.33),0];
            for(let q=0;q<3;q++){ const a0=cut[q], a1=cut[q+1]; if(a0-a1<1) continue; const arr=LN[q]; arr.push(fade,a0-a1+1); for(let j=a0;j>=a1;j--) arr.push(p.hx[j],p.hy[j]); } }
          for(let j=n-1;j>=0;j-=p.step){ const u=(n-1-j)/p.N, a=fade*(1-u)*(.35+Math.random()*.65);
            if(a<.06||Math.random()<.12) continue; BIN[u<.18?0:u<.45?1:u<.75?2:3].push(p.hx[j]+(Math.random()-.5)*.8,p.hy[j]+(Math.random()-.5)*.8,a>.6?1.9:1.3); }
          if(p.age<=p.L){ const tw=.55+.45*Math.abs(Math.sin(p.age*23+p.ph)), z=p.sz*(.6+.4*fade)*(Math.random()<.12?1.4:1); g.globalAlpha=fade*tw; g.drawImage(HEAD,p.x-z/2,p.y-z/2,z,z); }
          light+=fade*(1-k)*sh.lw; } }
      g.lineCap='round'; g.lineJoin='round';
      for(let q=0;q<3;q++){ const arr=LN[q]; if(!arr.length) continue; g.strokeStyle=q===0?'#fff3d6':q===1?'#ffd996':'#f2b968'; g.lineWidth=(phone?1.15:1.45)*(q===0?1:q===1?.75:.55);
        for(let fb=0;fb<2;fb++){ g.globalAlpha=(q===0?.7:q===1?.38:.15)*(fb?1:.5); g.beginPath();
          for(let i=0;i<arr.length;){ const fd=arr[i], m=arr[i+1], pts=i+2; i=pts+m*2; if((fd>.5)!==!!fb) continue;
            g.moveTo(arr[pts],arr[pts+1]); for(let j=1;j<m;j++) g.lineTo(arr[pts+j*2],arr[pts+j*2+1]); }
          g.stroke(); } arr.length=0; }
      for(let b=0;b<4;b++){ const L=BIN[b]; if(!L.length) continue; g.globalAlpha=b===0?1:b===1?.85:b===2?.6:.38; g.fillStyle=TAILCOL[b]; g.beginPath();
        for(let i=0;i<L.length;i+=3) g.rect(L[i]-L[i+2]/2,L[i+1]-L[i+2]/2,L[i+2],L[i+2]); g.fill(); L.length=0; }
      g.globalAlpha=1;
      const sg=sm.g, lit=Math.min(1,light/(phone?50:70)); sg.clearRect(0,0,W,H);
      for(const s of st.puffs){ if(s.delay>0){ s.delay-=dt; continue; } s.t+=dt; s.y+=s.vy*k60; s.x+=s.vx*k60; s.r*=1+.0012*k60;
        const a=Math.min(1,s.t*4)*Math.max(0,1-s.t/5)*.2; if(a<=0) continue;
        const col=`${Math.round(170+80*lit)},${Math.round(160+72*lit)},${Math.round(165+45*lit)}`;
        const rg=sg.createRadialGradient(s.x,s.y,0,s.x,s.y,s.r); rg.addColorStop(0,`rgba(${col},${a})`); rg.addColorStop(.6,`rgba(${col},${a*.45})`); rg.addColorStop(1,`rgba(${col},0)`); sg.fillStyle=rg; sg.fillRect(s.x-s.r,s.y-s.r,s.r*2,s.r*2); }
      if(flashEl&&(frame++&1)===0) flashEl.style.opacity=Math.min(1,(st.flashes.length?.8:0)+lit*.7)*(Math.random()*.12+.88)*(cv.classList.contains('vt-parted')?.35:1);
      const pending=st.shells.some(sh=>sh.delay>0);
      if(alive||pending||st.flashes.length||now-t0<1200) requestAnimationFrame(f); else { fx.c.remove(); sm.c.remove(); SHOW=null; }
    }; requestAnimationFrame(f);
    return SHOW=st; }
  function shell(cx,cy,R,{n=70,wide=1.08,life=2.3,main=false}={}){
    const st=show(), drag=.955, v0=R*(1-drag), stars=[], wind=(Math.random()*.6+.2)*(Math.random()<.5?-1:1)*(R/400);
    for(let i=0;i<n;i++){ const a=Math.random()*Math.PI*2, z=Math.random()*2-1, kind=Math.random();
      const spd=kind<.1?1.12+Math.random()*.1:kind<.18?.55+Math.random()*.2:.84+Math.random()*.2;
      const sp=Math.sqrt(Math.max(0,1-z*z))*spd, Lk=kind<.18&&kind>=.1?.55:(.75+Math.random()*.45);
      stars.push({x:cx,y:cy,vx:Math.cos(a)*v0*sp*wide,vy:Math.sin(a)*v0*sp,age:-Math.random()*.08,L:life*Lk,drag,g:R*.0004,wind,
        sz:(phone?8:10)*(.75+Math.random()*.5),hx:[cx],hy:[cy],N:(phone?22:28)+((Math.random()*8)|0),step:phone?2:1,ph:Math.random()*6.28}); }
    const sh={stars,delay:0,lw:main?1:.7,onBreak(){ st.flashes.push({x:cx,y:cy,r:R,t:0,a:main?.9:.55}); if(main) st.shake(260);
      for(let i=0;i<(phone?4:6);i++){ const a=Math.random()*6.28, d=R*(.05+Math.random()*.3);
        st.puffs.push({x:cx+Math.cos(a)*d,y:cy+Math.sin(a)*d,r:R*(.12+Math.random()*.14),vx:(Math.random()-.5)*.15+wind*.3,vy:-.05-Math.random()*.08,t:0,delay:Math.random()*.25}); } }};
    st.shells.push(sh); sh.onBreak(); }
  function flash(x,y){ const el=cv.querySelector('.vt-flash');
    el.style.background=`radial-gradient(circle at ${x}px ${y}px, rgba(255,244,214,.45) 0%, rgba(255,214,150,.24) 22%, rgba(255,175,120,.08) 45%, rgba(255,160,120,0) 70%)`; el.style.opacity=1; }

  /* the sequence */
  const nudge=()=>cv.querySelectorAll('.vt-bank').forEach(el=>{ const near=el.dataset.layer.startsWith('near');
    el.style.transition=`transform ${near?1.1:1.3}s cubic-bezier(.25,.6,.35,1)`; el.style.transform=`translateX(${el.dataset.out*(near?.2:.14)}px) scale(${near?1.05:1.02})`; });
  const part=()=>{ cv.classList.add('vt-parted');
    cv.querySelectorAll('.vt-bank').forEach(el=>{ const near=el.dataset.layer.startsWith('near');
      el.style.transition=`transform ${near?1.35:1.75}s cubic-bezier(.12,.8,.2,1)`; el.style.transform=`translateX(${el.dataset.out}px) scale(${el.dataset.scale})`; });
    timers.push(setTimeout(()=>{ cv.classList.add('vt-done'); html.classList.remove('vt-lock'); dispatchEvent(new Event('vt-intro-unlock')); },1300));
    timers.push(setTimeout(()=>{ partDone=true; drop(); },2600));
    timers.push(setTimeout(()=>{ window.__vtIntroDone=true; dispatchEvent(new Event('vt-intro-done')); },3700)); };
  let partDone=false, vidDone=true; const drop=()=>{ if(partDone&&vidDone) cv.remove(); };
  const log=(ev,media)=>(window.__vtIntroLog=window.__vtIntroLog||[]).push({ev,t:Math.round(performance.now()),media});
  function real(){ const W=innerWidth, H=innerHeight, flashEl=cv.querySelector('.vt-flash'); let b1=false, b2=false;
    vidDone=false; if(vid.currentTime) vid.currentTime=0;
    // #vt-intro is its own stacking context, so a blend inside it only sees the clouds: once they part the clip's black would show.
    // Lifted to <body> (same z as the intro, painted after it) the screen blend reaches the page below as well.
    Object.assign(vid.style,{position:'fixed',zIndex:2147483000}); document.body.appendChild(vid); vid.style.opacity=1;
    const at=t=>{ if(!b1&&t>=BURST1-.02){ b1=true; log('burst1',t); flash(W/2,H*.42); nudge(); }
      if(!b2&&t>=BURST2-.02){ b2=true; log('burst2',t); part(); timers.push(setTimeout(()=>{ flashEl.style.opacity=0; },80)); } };
    const rv='requestVideoFrameCallback' in vid, tick=(_,m)=>{ at(m.mediaTime); if(!b2) vid.requestVideoFrameCallback(tick); };
    if(rv) vid.requestVideoFrameCallback(tick); vid.addEventListener('timeupdate',()=>at(vid.currentTime));   // timeupdate: fallback when frame callbacks are missing or stall
    const poll=()=>{ at(vid.currentTime); if(!b2) requestAnimationFrame(poll); }; requestAnimationFrame(poll);
    const end=()=>{ if(vidDone) return; vid.style.transition='opacity .4s'; vid.style.opacity=0; timers.push(setTimeout(()=>{ vid.remove(); vidDone=true; drop(); },400)); };
    vid.addEventListener('ended',end,{once:true});
    timers.push(setTimeout(()=>at(BURST2),(BURST2+.9)*1000), setTimeout(end,6000));      // a stalled clip never holds the clouds or the intro
    // the first frame callback can arrive late while the music and site start: a burst at clip time 0 fires right away,
    // and part() is scheduled from 'playing'; frame callbacks still correct both if they come first
    at(vid.currentTime);
    vid.addEventListener('playing',()=>{ at(vid.currentTime); if(!b2) timers.push(setTimeout(()=>at(BURST2),Math.max(0,BURST2-vid.currentTime)*1000)); },{once:true});
    vid.play().catch(()=>{ vid.style.opacity=0; vidDone=true; if(!b1) canvasShow(W/2); else if(!b2) at(BURST2); }); }
  function open(tx){ if(cv.classList.contains('vt-lit')) return; cv.classList.add('vt-lit');
    try{ localStorage.setItem('vt-intro-seen','1'); }catch(_){}     // only once they have actually tapped
    dispatchEvent(new Event('vt-intro-tap'));                       // synchronous: a music player can call audio.play() here
    const W=innerWidth, x=Math.min(W*.6,Math.max(W*.4,tx??W/2));
    if(reduce){ part(); return; }
    if(vid&&vid.readyState>=3){ log('real',vid.currentTime); real(); return; }
    if(vid){ vid.removeAttribute('src'); vid.load(); }               // slow connection: the drawn fireworks below, unchanged
    log('canvas'); canvasShow(x); }
  function canvasShow(x){ const W=innerWidth, H=innerHeight, y=H*.38;
    rise(x,H+10,x,y,950);
    const sy=y+H*.06; timers.push(setTimeout(()=>{ rise(W*(phone?.12:.21),H+10,W*(phone?.1:.2),sy,900); rise(W*(phone?.88:.79),H+10,W*(phone?.9:.8),sy,900); },350));
    timers.push(setTimeout(()=>{ flash(x,y);
      const R=Math.min(H*(phone?.44:.56),W*(phone?.78:.34));
      shell(x,y,R,{n:phone?64:80,wide:1.1,life:2.4,main:true}); nudge();
      timers.push(setTimeout(()=>{ const Rs=R*(phone?.72:.8);
        shell(W*(phone?.1:.2),sy,Rs,{n:phone?52:66,life:2.1}); shell(W*(phone?.9:.8),sy,Rs,{n:phone?52:66,life:2.1}); part(); },300)); },950)); }
  let sx=null;
  cv.addEventListener('pointerdown',e=>{ sx=e.clientX; });
  cv.addEventListener('pointermove',e=>{ if(sx!==null&&Math.abs(e.clientX-sx)>40) open(); });
  cv.addEventListener('pointerup',e=>{ if(sx!==null) open(e.clientX); sx=null; });
  cv.addEventListener('wheel',e=>{ e.preventDefault(); open(); },{passive:false});
  cv.addEventListener('keydown',e=>{ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); open(); } });
  cv.focus({preventScroll:true});
})();
