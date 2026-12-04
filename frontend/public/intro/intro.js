/* Vihaan & Tara intro: ivory envelope + gold "V & T" wax seal. Plain JS, no dependencies, transforms and opacity only.
   Needs the #vt-intro markup placed as the first thing inside <body>.
   Events it fires on window:
     'vt-intro-tap'  : synchronously inside the guest's tap (safe place to start music on iOS)
     'vt-intro-unlock': page scrolling is allowed again (restart smooth scroll, refresh scroll triggers)
     'vt-intro-done' : the intro has finished and removed itself; start the site's own fireworks now
   window.__vtIntroDone is set to true at the end (or at once on a return visit), for components that mount later.
   First visit only: the inline <head> script sets window.__vtShowIntro (?intro always shows it), loads this file and intro.css
   only when the intro shows, and defines window.vtReplayIntro() (clears the flag, reloads with ?intro) for the footer pill. */
(function(){
  const cv=document.getElementById('vt-intro'); if(!cv) return;   // return visits never load this file (index.html removes the markup)
  // first visit or ?intro: give the art its real addresses (the head script has already started downloading it)
  cv.querySelectorAll('source[data-srcset]').forEach(s=>{ s.srcset=s.dataset.srcset; s.removeAttribute('data-srcset'); });
  const html=document.documentElement, env=cv.querySelector('.vt-env');
  cv.querySelectorAll('img[data-src]').forEach(i=>{ i.addEventListener('error',()=>i.closest('.vt-flap')?env.classList.add('vt-noimg'):i.remove(),{once:true}); i.src=i.dataset.src; i.removeAttribute('data-src'); });
  html.classList.add('vt-lock'); try{ history.scrollRestoration='manual'; }catch(_){}
  scrollTo(0,0);
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches, timers=[];
  cv.classList.add('vt-ready');
  const log=ev=>(window.__vtIntroLog=window.__vtIntroLog||[]).push({ev,t:Math.round(performance.now())});

  // the envelope leaves; unlock and done keep the cloud intro's timing relative to this moment
  const away=()=>{ log('away'); cv.classList.add('vt-away');
    timers.push(setTimeout(()=>{ cv.classList.add('vt-done'); html.classList.remove('vt-lock'); dispatchEvent(new Event('vt-intro-unlock')); },1300));
    timers.push(setTimeout(()=>cv.remove(),2600));
    timers.push(setTimeout(()=>{ window.__vtIntroDone=true; dispatchEvent(new Event('vt-intro-done')); },3700)); };

  function open(){ if(cv.classList.contains('vt-lit')) return;
    try{ localStorage.setItem('vt-intro-seen','1'); }catch(_){}     // only once they have actually tapped
    dispatchEvent(new Event('vt-intro-tap'));                       // synchronous: a music player can call audio.play() here
    cv.classList.add('vt-lit'); log('glow');
    if(reduce){ away(); return; }
    timers.push(setTimeout(()=>{ cv.classList.add('vt-open'); log('flaps'); },650));
    timers.push(setTimeout(away,1350)); }

  let sx=null;
  cv.addEventListener('pointerdown',e=>{ sx=e.clientX; });
  cv.addEventListener('pointermove',e=>{ if(sx!==null&&Math.abs(e.clientX-sx)>40) open(); });
  cv.addEventListener('pointerup',()=>{ if(sx!==null) open(); sx=null; });
  cv.addEventListener('wheel',e=>{ e.preventDefault(); open(); },{passive:false});
  cv.addEventListener('keydown',e=>{ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); open(); } });
  cv.focus({preventScroll:true});
})();
