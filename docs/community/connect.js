// All projects share the GitHub Pages origin. Migrate once, before local controls read their settings.
(() => {
  const root = document.documentElement;
  const keys = {theme:'mb-hub-theme', motion:'mb-hub-motion'};
  try {
    for (const [type, legacy, values] of [
      ['theme',['cert-theme-v2','pc-theme'],['light','dark']],
      ['motion',['fdc-motion','cwp-motion','pc-motion'],['on','off']]
    ]) {
      const flag = keys[type]+'-migrated';
      if (!localStorage.getItem(flag)) {
        if (!localStorage.getItem(keys[type])) {
          const saved = legacy.map(k=>localStorage.getItem(k)).find(v=>values.includes(v));
          if (saved) localStorage.setItem(keys[type],saved);
        }
        localStorage.setItem(flag,'1');
      }
      const value = localStorage.getItem(keys[type]);
      if (values.includes(value)) root.dataset[type] = value;
    }
  } catch {} // Site controls remain usable without persistent storage.

  document.addEventListener('DOMContentLoaded', () => {
    const menu = document.querySelector('#mb-explore');
    const trigger = document.querySelector('#mb-open');
    if (menu && trigger && menu.showModal) {
      trigger.hidden=false;
      trigger.onclick=()=>menu.showModal();
      menu.querySelector('button').onclick=()=>menu.close();
      menu.onclick=e=>{
        if(e.target.closest('a')) menu.close();
        if(e.target!==menu) return;
        const r=menu.getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) menu.close();
      };
      menu.onclose=()=>trigger.focus();
    }
    const tribute = document.querySelector('#memorial-tribute');
    const seen = () => {try{sessionStorage.setItem('munchy-bytes-memorial-seen-v1','1')}catch{}};
    if (document.querySelector('.mem-hero')) seen();
    if (tribute) new MutationObserver(()=>{if(tribute.open) seen()}).observe(tribute,{attributes:true,attributeFilter:['open']});

    const toggle=document.querySelector('#mb-color');
    if (!toggle) return;
    const system=document.querySelector('#mb-system');
    const media=matchMedia('(prefers-color-scheme: dark)');
    function paint() {
      const dark=root.dataset.theme ? root.dataset.theme==='dark' : media.matches;
      toggle.textContent=dark?'☀':'◐';
      toggle.title=dark?'Switch to light mode':'Switch to dark mode';
      toggle.setAttribute('aria-label',toggle.title);
      system.setAttribute('aria-pressed',String(!root.dataset.theme));
    }
    function choose(theme) {
      if(theme) root.dataset.theme=theme;
      else delete root.dataset.theme;
      try{localStorage.setItem(keys.theme,theme||'system')}catch{}
      paint();
    }
    toggle.onclick=()=>choose((root.dataset.theme|| (media.matches?'dark':'light'))==='dark'?'light':'dark');
    system.onclick=()=>choose('');
    media.addEventListener('change',paint);
    paint();
  });
})();
