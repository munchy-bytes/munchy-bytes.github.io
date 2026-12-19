const assert=require("node:assert/strict");
const test=require("node:test");
const vm=require("node:vm");
const fs=require("node:fs");
const path=require("node:path");
const code=fs.readFileSync(path.join(__dirname,"../docs/community/analytics.js"),"utf8");
const KEY="mb-community-analytics-consent-v1", LEGACY="fdc-analytics-consent-v1", OFF="ga-disable-G-KPLMJVE136";
function setup(route="/",initial={},host="munchy-bytes.github.io",lang="en"){
 const handlers={}, storage=new Map(Object.entries(initial)), cookies=[], inserted=[];
 let reloads=0;
 class Node{
   constructor(tag){this.tag=tag;this.children=[];this.events={};this.attrs={};this.dataset={};this.classList={toggle(){}};}
   append(...nodes){this.children.push(...nodes);if(this.tag==="head")inserted.push(...nodes);}
   setAttribute(k,v){this.attrs[k]=v;}
   addEventListener(k,f){this.events[k]=f;}
   focus(){}
   querySelector(){return null;}
   click(){this.events.click?.();}
 }
 const body=new Node("body"),head=new Node("head"),footer=new Node("footer");body.dataset.page="archive";
 const document={readyState:"complete",documentElement:{lang},body,head,createElement:t=>new Node(t),querySelector:s=>s==="footer"?footer:null,referrer:"https://example.com/source?private=email@example.com#fragment"};
 Object.defineProperty(document,"cookie",{get:()=>"",set:v=>cookies.push(v)});
 const location={hostname:host,origin:"https://"+host,pathname:route,search:"?secret=private",hash:"#sensitive",reload(){reloads++}};
 const window={addEventListener:(k,f)=>handlers[k]=f};
 const ctx=vm.createContext({document,location,window,URL,Date,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)}});
 vm.runInContext(code,ctx);
 const all=()=>window.dataLayer?.map(x=>Array.from(x))||[];
 const events=()=>all().filter(x=>x[0]==="event");
 const panel=body.children[0],controls=panel?.children[1];
 return {window,storage,inserted,cookies,all,events,panel,settings:footer.children[0],allow:()=>controls.children[0].click(),decline:()=>controls.children[1].click(),change:v=>{storage.set(KEY,v);handlers.storage({key:KEY,newValue:v})},rerun:()=>vm.runInContext(code,ctx),reloads:()=>reloads};
}
test("no Google requests, cookies or events before community opt-in",()=>{const p=setup("/memorial.html",{[LEGACY]:"granted"});assert.equal(p.panel.hidden,false);assert.equal(p.inserted.length,0);assert.equal(p.window[OFF],true);assert.equal(p.events().length,0);assert.equal(p.cookies.length,0);});
test("prior decline is respected across the community",()=>{const p=setup("/",{[LEGACY]:"denied"});assert.equal(p.storage.get(KEY),"denied");assert.equal(p.panel.hidden,true);assert.equal(p.inserted.length,0);});
test("explicit grant loads one tag and sends one sanitized page view for each project",()=>{
 for(const route of ["/","/memorial.html","/FreeDevCertifications/","/FreeDevCertifications/archive.html","/FreeDevCertifications/discounts.html","/CommunityWriterPrograms/","/CommunityWriterPrograms/guide.html","/CommunityWriterPrograms/ai-detectors.html","/ProfileCompass/"]){
  const p=setup(route);p.allow();p.allow();p.rerun();assert.equal(p.inserted.length,1);assert.equal(p.events().length,1);assert.equal(p.events()[0][1],"page_view");assert.equal(p.events()[0][2].page_location,"https://munchy-bytes.github.io"+route);assert.equal(p.events()[0][2].page_referrer,"https://example.com/");assert.equal(p.storage.get(KEY),"granted");assert.equal(p.window[OFF],false);
  assert.equal(p.all().filter(x=>x[0]==="config").length,1);assert.equal(p.all().find(x=>x[0]==="config")[2].send_page_view,false);
 }
});
test("revocation stops future events and clears scoped GA cookies",()=>{const p=setup("/FreeDevCertifications/",{[KEY]:"granted"});p.window.MBAnalytics.trackCatalog("catalog_search",{search_used:true,search_term:"PRIVATE"});assert.equal(p.events().length,2);assert.equal(p.events()[1][2].search_term,undefined);p.decline();p.window.MBAnalytics.trackCatalog("catalog_search",{search_used:true});assert.equal(p.events().length,2);assert.equal(p.window[OFF],true);assert.equal(p.storage.get(KEY),"denied");assert.ok(p.cookies.some(x=>x.includes("mb_ga")&&x.includes("path=/")));p.allow();assert.equal(p.reloads(),1);});
test("cross-tab preferences work without duplicate initialization",()=>{const p=setup("/");p.change("granted");assert.equal(p.events().length,1);p.change("denied");assert.equal(p.window[OFF],true);assert.equal(p.events().length,1);});
test("memorial and Profile Compass cannot send catalog events",()=>{for(const route of ["/memorial.html","/ProfileCompass/"]){const p=setup(route,{[KEY]:"granted"});p.window.MBAnalytics.trackCatalog("certification_click",{credential_name:"Example"});assert.equal(p.events().length,1);}});
test("local and preview hosts never send analytics",()=>{const p=setup("/",{[KEY]:"granted"},"localhost");assert.equal(p.window.MBAnalytics,undefined);assert.equal(p.inserted.length,0);});

test("privacy settings and consent labels follow Arabic or English without resetting the choice",()=>{
 const en=setup("/memorial.html");assert.equal(en.settings.textContent,"Privacy settings");assert.equal(en.panel.dir,"ltr");
 const ar=setup("/ar/memorial.html",{},"munchy-bytes.github.io","ar");assert.equal(ar.settings.textContent,"خيارات الخصوصية");assert.equal(ar.panel.dir,"rtl");assert.equal(ar.panel.lang,"ar");
 assert.match(ar.panel.children[0].children[0].textContent,/هل تسمح/);assert.equal(ar.panel.children[0].children[1].textContent,"تفاصيل الخصوصية ↖");
 assert.deepEqual(ar.panel.children[1].children.map(button=>button.textContent),["سماح","رفض"]);assert.equal(ar.inserted.length,0);ar.decline();assert.equal(ar.storage.get(KEY),"denied");
 const switched=setup("/memorial.html",{[KEY]:ar.storage.get(KEY)});assert.equal(switched.panel.hidden,true);assert.equal(switched.inserted.length,0);
});
