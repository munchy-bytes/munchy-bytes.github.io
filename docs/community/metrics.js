// One public, cached aggregate response. Never substitute property totals for a project.
// The community report is host-wide; never sum project visitors or countries.
(() => {
  'use strict';
  const section = document.querySelector('[data-visitor-metrics]');
  if (!section) return;
  const scope = section.dataset.visitorMetrics;
  if (!['community','FreeDevCertifications','CommunityWriterPrograms','ProfileCompass'].includes(scope)) return;
  const repo = scope === 'community' ? 'munchy-bytes.github.io' : scope;
  const endpoint = "https://script.google.com/macros/s/AKfycbyiNkAF3Vd94LJHtGL8hj-esKYd5hIrbtsaOsq1shVg99QgBOYyNxhSKehaIicPMgWd/exec";
  section.innerHTML = `<div class="visitor-metrics-grid"><div class="visitor-metric" data-ga-metric hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="7" r="3"/><path d="M3 21v-3a6 6 0 0 1 12 0v3M16 4a3 3 0 0 1 0 6m2 4a5 5 0 0 1 3 5v2"/></svg><strong data-metric="visitors"></strong><span>Visitors</span></div><div class="visitor-metric" data-ga-metric hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/></svg><strong data-metric="page_views"></strong><span>Page views</span></div><div class="visitor-metric" data-ga-metric hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg><strong data-metric="countries"></strong><span>Countries reached</span></div><a class="visitor-metric github-stars-metric" href="https://github.com/munchy-bytes/${repo}" target="_blank" rel="noopener noreferrer" data-github-stars-metric hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 2.8 5.7 6.3.9-4.6 4.5 1.1 6.3-5.6-3-5.6 3 1.1-6.3-4.6-4.5 6.3-.9L12 3Z"/></svg><strong data-github-stars>—</strong><span>GitHub stars</span></a></div><small class="visitor-metrics-status" data-visitor-status hidden></small>`;
  const star = section.querySelector('[data-github-stars-metric]');
  const status = section.querySelector('[data-visitor-status]');
  const keys = ['visitors','page_views','countries'];
  const valid = n => Number.isSafeInteger(n) && n >= 0;
  const date = value => new Date(value).toLocaleDateString('en-GB',{timeZone:'UTC',day:'numeric',month:'short',year:'numeric'});
  function showStars(value) {
    if (!valid(value)) return;
    star.querySelector('strong').textContent = value.toLocaleString('en-US');
    star.hidden = section.hidden = false;
  }
  // Reuse existing repository counts, even if the ribbon resolved before this script.
  const ribbon = document.querySelector('.github-star-ribbon [data-github-stars]');
  if (ribbon) {
    const sync = () => {
      const text = ribbon.textContent.trim().replaceAll(',','');
      if (/^\d+$/.test(text)) showStars(Number(text));
    };
    new MutationObserver(sync).observe(ribbon,{childList:true,subtree:true,characterData:true});
    sync();
  } else {
    fetch('https://api.github.com/repos/munchy-bytes/'+repo,{credentials:'omit',referrerPolicy:'no-referrer'})
      .then(r=>r.ok?r.json():{}).then(d=>showStars(d.stargazers_count)).catch(()=>{});
  }
  function display(payload) {
    const data = payload?.version === 2 ? payload.reports?.[scope] :
      scope === 'community' && payload?.version == null ? payload : null;
    if (!data || !keys.every(k=>valid(data[k])) || data.countries>300 ||
        !Number.isFinite(Date.parse(data.updated_at)) || !Number.isFinite(Date.parse(data.start_date))) return;
    const root = document.documentElement.dataset;
    const motion = (root.motionEffective || root.motion)==='on' && !matchMedia('(prefers-reduced-motion: reduce)').matches;
    for (const key of keys) {
      const node = section.querySelector('[data-metric="'+key+'"]');
      node.closest('[data-ga-metric]').hidden = false;
      const total = data[key];
      node.textContent = total.toLocaleString('en-US');
      if (motion && total && 'IntersectionObserver' in window) {
        const observer = new IntersectionObserver(([entry])=>{
          if (!entry.isIntersecting) return;
          observer.disconnect();
          const start = performance.now();
          function frame(t) {
            const progress = Math.min(1,Math.max(0,(t-start)/450));
            node.textContent = Math.round(total*(1-(1-progress)**3)).toLocaleString('en-US');
            if (progress<1) requestAnimationFrame(frame);
          }
          requestAnimationFrame(frame);
        });
        observer.observe(node);
      }
    }
    const label = scope === 'community' ? 'Community reach' : 'Project reach';
    const since = data.first_view || data.start_date;
    const stamp = data.through ? 'Through '+date(data.through) : 'Updated '+date(data.updated_at);
    status.textContent = [label,'Google Analytics',data.first_view?'First view '+date(since):'From '+date(since),stamp].join(' · ');
    status.title = 'Measured traffic only. '+(scope === 'community' ? 'Each known country is counted once across the entire community. ' : 'Each known country is counted once within this project. ')+'Unknown locations are excluded. GitHub stars belong to this repository. Refreshed '+new Date(data.updated_at).toUTCString();
    section.hidden = status.hidden = false;
  }
  const controller = new AbortController();
  const timer = setTimeout(()=>controller.abort(),12000);
  fetch(endpoint,{credentials:'omit',referrerPolicy:'no-referrer',signal:controller.signal})
    .then(r=>r.ok?r.json():null).then(display).catch(()=>{}).finally(()=>clearTimeout(timer));
})();
