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


  // Reuse each site's controls so existing handlers and preferences stay intact.
  function arrangeHeader(trigger) {
    const bar = trigger.closest('.mb-tools').parentElement;
    const nav = bar.querySelector('nav');
    const color = bar.querySelector('#mb-color,#theme-toggle,#tribute-theme,button#theme');
    const system = bar.querySelector('#mb-system,#theme-system,#tribute-theme-system');
    const motion = bar.querySelector('select[id*=motion]');
    if (!nav || !color || !system || !motion) return;
    const controls = document.createElement('div');
    controls.className='mb-settings';
    const flower = bar.querySelector('.memorial-nav,.memorial-link') || document.createElement('a');
    if (!flower.parentNode) {
      flower.href='#main';
      flower.setAttribute('aria-current','page');
    }
    flower.title='Remembering Ahmad';
    flower.setAttribute('aria-label',flower.title);
    flower.classList.add('mb-flower');
    flower.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M12 22V12M5 4q7 8 14 0v3a7 7 0 0 1-14 0ZM9 7l3-5 3 5M12 21Q4 21 3 15q7 0 9 6M12 21q8 0 9-6-7 0-9 6"/></svg>';
    color.classList.add('mb-mode');
    system.classList.add('mb-auto');
    system.title='Use system theme';
    system.setAttribute('aria-label',system.title);
    const label = document.createElement('label');
    label.htmlFor=motion.id;
    label.append('Motion',motion);
    controls.append(flower,color,system,label);
    bar.prepend(trigger);
    bar.querySelectorAll('.mb-tools,.tribute-settings,.theme-controls,.theme-switch,label').forEach(el=>{
      const preference=el.querySelector('select#theme');
      if(preference) { preference.hidden=true; controls.append(preference); }
      el.remove();
    });
    for (const link of nav.querySelectorAll('a')) {
      link.querySelectorAll('svg,img').forEach(icon=>icon.remove());
      if (link.textContent.includes('↗')) link.textContent=link.textContent.replace('↗','').trim();
    }
    const compact = matchMedia("(max-width: 1260px)");
    const placeSettings = () => compact.matches ? nav.before(controls) : nav.after(controls);
    placeSettings();
    compact.addEventListener("change",placeSettings);
    bar.id='mb-bar';
    bar.closest('header').classList.add('mb-header');
  }

  document.addEventListener('DOMContentLoaded', () => {
    const menu = document.querySelector('#mb-explore');
    const trigger = document.querySelector('#mb-open');
    if (menu && trigger && menu.showModal) {
      trigger.hidden=false;
      arrangeHeader(trigger);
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
