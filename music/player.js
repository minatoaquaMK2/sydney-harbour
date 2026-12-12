// 灯影随潮 · Lanterns on the Tide. Original score, pre-rendered; no audio work on animation frames.
(() => {
  'use strict';
  const button=document.createElement('button');
  button.id='music'; button.type='button'; button.className='icon';
  const note='<path d="M8 16V6l12-2v10"/><ellipse cx="5.3" cy="17" rx="2.7" ry="2.15"/><ellipse cx="17.3" cy="15" rx="2.7" ry="2.15"/>';
  const playing='<path d="M9 17V6l5-1"/><ellipse fill="currentColor" cx="6.2" cy="17" rx="2.8" ry="2.25"/><path d="M15 11v7m4-7v7" stroke-width="2.4"/>';
  const dots='<path stroke-width="3.5" d="M5 12h.01M12 12h.01M19 12h.01"/>';
  function show(state) {
    const on=state==='playing';
    const label={idle:'播放音乐',loading:'取消加载音乐',playing:'暂停音乐',paused:'继续播放音乐',error:'播放失败，点按重试'}[state];
    button.dataset.state=state;
    button.title=label+' · 灯影随潮';
    button.setAttribute('aria-label',button.title);
    button.setAttribute('aria-pressed',String(on));
    button.style.background=on?'var(--line)':'';
    button.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24">'+(on?playing:state==='loading'?dots:note)+'</svg>';
  }
  show('idle');
  document.querySelector('#ui .tools').append(button);
  let ac,decoded,source,bus,nap,ticket=0,wanted=false;
  function trackBytes() {
    const raw=atob('__HARBOUR_MUSIC__'), out=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);
    return out.buffer;
  }
  function setup() {
    if(ac && ac.state!=='closed')return;
    const Audio=window.AudioContext||window.webkitAudioContext;
    try { ac=new Audio({sampleRate:32000,latencyHint:'playback'}); }
    catch { ac=new Audio(); }
    source=decoded=bus=null;
    ac.onstatechange=()=>{
      if(ac.state!=='running' && wanted && button.dataset.state==='playing')pause();
    };
  }
  function wire(pcm) {
    // The MP3 contains 1/2 s of cyclic padding at either end, away from any codec priming.
    const sr=pcm.sampleRate, span=46*sr, start=Math.floor((pcm.length-span)/2);
    if(start<0)throw Error('Incomplete audio');
    // Blend only 20 ms at decode time to hide lossy coding differences across the seam.
    const n=Math.min(start,Math.round(.02*sr));
    for(let c=0;c<pcm.numberOfChannels;c++) {
      const a=pcm.getChannelData(c);
      for(let i=0;i<n;i++)a[start+i]+=(a[start+span+i]-a[start+i])*(1-i/n);
    }
    bus=ac.createGain(); bus.gain.value=0; bus.connect(ac.destination);
    const s=ac.createBufferSource();
    s.buffer=pcm;s.loop=true;s.loopStart=start/sr;s.loopEnd=(start+span)/sr;
    s.connect(bus);s.start(0,s.loopStart);source=s;
  }
  function fade(to,seconds) {
    if(!bus||ac.state==='closed')return;
    const t=ac.currentTime,g=bus.gain,v=g.value;
    g.cancelScheduledValues(t);g.setValueAtTime(v,t);
    g.linearRampToValueAtTime(to,t+seconds);
  }
  function pause(reason='paused') {
    wanted=false;
    const key=++ticket;
    show(reason);
    fade(0,.05);
    clearTimeout(nap);
    nap=setTimeout(()=>{
      if(ticket===key && ac && ac.state==='running')ac.suspend().catch(()=>{});
    },85);
  }
  async function play() {
    wanted=true;
    const key=++ticket;
    clearTimeout(nap);
    show('loading');
    try {
      setup();
      const running=ac.resume();
      if(!decoded)decoded=new Promise((ok,no)=>ac.decodeAudioData(trackBytes(),ok,no))
        .catch(error=>{decoded=null;throw error});
      const [,pcm]=await Promise.all([running,decoded]);
      if(key!==ticket)return;
      if(!source)wire(pcm);
      fade(.42,.19);
      show('playing');
    } catch { if(key===ticket)pause('error'); }
  }
  button.addEventListener('click',()=>wanted?pause():play());
  document.addEventListener('visibilitychange',()=>{if(document.hidden && wanted)pause()});
})();
