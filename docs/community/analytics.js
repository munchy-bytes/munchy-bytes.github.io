/* Munchy Bytes community analytics: one GA4 property, explicit opt-in only. */
(() => {
  "use strict";
  const ID = "G-KPLMJVE136";
  const KEY = "mb-community-analytics-consent-v1";
  const LEGACY = "fdc-analytics-consent-v1";
  const OFF = "ga-disable-" + ID;
  if (window.MBAnalytics || location.hostname !== "munchy-bytes.github.io") return;
  const route = location.pathname;
  const project = route.startsWith("/FreeDevCertifications/") ? "Free Dev. Certifications" :
    route.startsWith("/CommunityWriterPrograms/") ? "Community Writer Programs" :
    route.startsWith("/ProfileCompass/") ? "Profile Compass" :
    route === "/memorial.html" ? "Remembering Ahmad" : "Munchy Bytes";
  const valid = v => v === "granted" || v === "denied";
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key,value); } catch {} };
  // A prior directory-only opt-in is not consent for the expanded community.
  let choice = read(KEY);
  if (!valid(choice)) {
    choice = read(LEGACY) === "denied" ? "denied" : null;
    if (choice === "denied") save(KEY, choice);
  }
  let started = false, active = false, ui = null;
  const deniedAds = {ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"};
  window[OFF] = true;
  function pageReferrer() {
    try {
      const url = new URL(document.referrer);
      if (!["https:","http:"].includes(url.protocol)) return "";
      return url.origin === location.origin ? url.origin + url.pathname : url.origin + "/";
    } catch { return ""; }
  }
  const page = {page_location:location.origin + route,page_referrer:pageReferrer(),community_project:project};
  function send(name, params = {}) {
    if (choice !== "granted" || !active || !started || !window.gtag) return;
    window.gtag("event", name, {...page,...params,send_to:ID});
  }
  function start() {
    if (choice !== "granted" || started) return;
    started = active = true;
    window[OFF] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){window.dataLayer.push(arguments);};
    window.gtag("consent","default",{analytics_storage:"granted",...deniedAds});
    window.gtag("js",new Date());
    window.gtag("config",ID,{...page,send_page_view:false,allow_google_signals:false,
      allow_ad_personalization_signals:false,cookie_prefix:"mb",cookie_path:"/"});
    send("page_view");
    const script=document.createElement("script");
    script.async=true;
    script.src="https://www.googletagmanager.com/gtag/js?id="+encodeURIComponent(ID);
    document.head.append(script);
  }
  function clearCookies() {
    const names = new Set(["mb_ga","mb_ga_KPLMJVE136","fdc_ga","fdc_ga_KPLMJVE136"]);
    for (const cookie of document.cookie.split(";")) {
      const name=cookie.trim().split("=")[0];
      if (/^(?:mb|fdc)_ga(?:_|$)/.test(name)) names.add(name);
    }
    for (const name of names) for (const path of ["/","/FreeDevCertifications","/FreeDevCertifications/"]) {
      document.cookie=name+"=; Max-Age=0; path="+path;
      document.cookie=name+"=; Max-Age=0; path="+path+"; domain="+location.hostname;
    }
  }
  function stop() {
    window[OFF]=true;
    active=false;
    if(started && window.gtag) window.gtag("consent","update",{analytics_storage:"denied",...deniedAds});
    clearCookies();
  }
  function choose(value, persist=true) {
    const reenable=started && !active && value==="granted";
    choice=value;
    if(persist){save(KEY,value);save(LEGACY,value==="denied"?"denied":"granted");}
    if(ui){ui.show(false);if(persist)ui.settings.focus({preventScroll:true});}
    if(value==="denied") stop();
    else if(value==="granted") { if(reenable) location.reload(); else start(); }
    else stop();
  }
  // Only public, allowlisted catalog interaction metadata. Never transmit input text.
  const catalogEvents={
    collection_select:["collection_name"],credential_filter:["credential_status"],
    provider_select:["credential_provider"],certification_click:["credential_name","credential_provider","placement"],
    catalog_search:["search_used"]
  };
  window.MBAnalytics=Object.freeze({
    hasConsent:()=>choice==="granted" && active,
    trackCatalog(name, params={}) {
      if(project!=="Free Dev. Certifications" || !Object.hasOwn(catalogEvents,name)) return;
      const safe={};
      for(const key of catalogEvents[name]) {
        const value=params[key];
        if(key==="search_used") { if(value===true) safe[key]=true; }
        else if(typeof value==="string" && value.length<=200) safe[key]=value;
      }
      send(name,{...safe,catalog_page:document.body?.dataset.page||"directory"});
    }
  });
  function init() {
    if (ui) return;
    const arabic = document.documentElement.lang.toLowerCase().split("-")[0] === "ar";
    const labels = arabic ? {
      region:"خيارات إحصاءات الزيارات الاختيارية",
      message:"هل تسمح باستخدام ملفات تعريف الارتباط الخاصة بخدمة Google Analytics لقياس الزيارات عبر مواقع Munchy Bytes؟",
      details:"تفاصيل الخصوصية ↖", allow:"سماح", decline:"رفض", settings:"خيارات الخصوصية"
    } : {
      region:"Optional community analytics",
      message:"Allow Google Analytics cookies to measure visits across Munchy Bytes?",
      details:"Privacy details ↗", allow:"Allow", decline:"Decline", settings:"Privacy settings"
    };
    const panel=document.createElement("section");
    panel.id="mb-analytics-consent";panel.className="mb-analytics-consent";panel.hidden=true;
    panel.lang=arabic?"ar":"en";panel.dir=arabic?"rtl":"ltr";
    panel.setAttribute("aria-label",labels.region);
    const copy=document.createElement("div");copy.className="mb-analytics-copy";
    const message=document.createElement("p");
    message.textContent=labels.message;
    const info=document.createElement("a");info.href="https://policies.google.com/technologies/partner-sites";
    info.target="_blank";info.rel="noopener noreferrer";info.textContent=labels.details;
    copy.append(message,info);
    const controls=document.createElement("div");controls.className="mb-analytics-actions";
    const button=(label,cls)=>{const el=document.createElement("button");el.type="button";el.className=cls;el.textContent=label;return el;};
    const allow=button(labels.allow,"mb-analytics-choice"),decline=button(labels.decline,"mb-analytics-choice");
    controls.append(allow,decline);panel.append(copy,controls);document.body.append(panel);
    const settings=button(labels.settings,"mb-analytics-settings");
    settings.setAttribute("aria-controls",panel.id);
    const footer=document.querySelector("footer");
    const group=footer?.querySelector(".footer-meta,.footer-bottom,.inline-links,.footer-nav,.mb-links")||footer||document.body;
    group.append(settings);
    const syncBarSpace=()=>{if(!panel.hidden&&panel.offsetHeight)document.body.style.setProperty("--mb-analytics-height",panel.offsetHeight+"px");};
    const show=open=>{panel.hidden=!open;settings.setAttribute("aria-expanded",String(open));document.body.classList.toggle("mb-analytics-open",open);if(open)syncBarSpace();};
    if(typeof ResizeObserver==="function"){const barObserver=new ResizeObserver(syncBarSpace);barObserver.observe(panel);}
    window.addEventListener("resize",syncBarSpace);
    ui={show,settings};
    allow.addEventListener("click",()=>choose("granted"));
    decline.addEventListener("click",()=>choose("denied"));
    settings.addEventListener("click",()=>{show(panel.hidden);if(!panel.hidden)allow.focus();});
    panel.addEventListener("keydown",event=>{if(event.key==="Escape"){show(false);settings.focus({preventScroll:true});}});
    show(!valid(choice));
    if(choice==="granted") start();else if(choice==="denied") clearCookies();
  }
  window.addEventListener("storage",event=>{
    if(event.key!==KEY && event.key!==null) return;
    const value=event.key===null?read(KEY):event.newValue;
    if(value===choice) return;
    if(valid(value)) choose(value,false);
    else {choice=null;stop();ui?.show(true);}
  });
  window.addEventListener("pageshow",()=>{
    const stored=read(KEY);
    if(valid(stored) && stored!==choice) choose(stored,false);
  });
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",init,{once:true});
  else init();
})();
