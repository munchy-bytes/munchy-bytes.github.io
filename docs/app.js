(()=>{"use strict";const root=document.documentElement,theme=document.getElementById("theme"),system=document.getElementById("theme-system"),media=window.matchMedia("(prefers-color-scheme:dark)"),key="mb-hub-theme";let choice="system";try{choice=localStorage.getItem(key)||"system"}catch(e){}if(!["light","dark","system"].includes(choice))choice="system";const effective=()=>choice==="system"?(media.matches?"dark":"light"):choice;function paint(){if(choice==="system")delete root.dataset.theme;else root.dataset.theme=choice;const dark=effective()==="dark";theme.textContent=dark?"☀":"◐";theme.setAttribute("aria-label",dark?"Switch to light mode":"Switch to dark mode");theme.title=theme.getAttribute("aria-label");theme.setAttribute("aria-pressed",String(dark));system.setAttribute("aria-pressed",String(choice==="system"))}function set(value){choice=value;try{localStorage.setItem(key,choice)}catch(e){}paint()}theme.addEventListener("click",()=>set(effective()==="dark"?"light":"dark"));system.addEventListener("click",()=>set("system"));if(media.addEventListener)media.addEventListener("change",()=>{if(choice==="system")paint()});else media.addListener(()=>{if(choice==="system")paint()});paint();const share=document.getElementById("share"),input=document.getElementById("share-url"),fallback=document.getElementById("share-fallback"),status=document.getElementById("share-status");share.addEventListener("click",async()=>{try{if(!navigator.clipboard?.writeText)throw Error("Clipboard unavailable");await navigator.clipboard.writeText(input.value);fallback.hidden=true;status.textContent="Website link copied. Thank you for sharing!"}catch(e){fallback.hidden=false;input.focus();input.select();status.textContent="Copy the selected link manually to share it."}})})();

/* Motion preferences are independent of color theme. */
(function(){
  "use strict";
  var root=document.documentElement, control=document.getElementById("motion-setting");
  if(!control)return;
  var key="mb-hub-motion", media=window.matchMedia("(prefers-reduced-motion: reduce)"), choice="system";
  try{var saved=localStorage.getItem(key);if(saved==="on"||saved==="off")choice=saved}catch(e){}
  function paint(){
    root.dataset.motion=choice==="system"?(media.matches?"off":"on"):choice;
    control.value=choice;
    control.title="Motion: "+choice+" (currently "+root.dataset.motion+")";
  }
  control.addEventListener("change",function(){
    choice=control.value;
    try{if(choice==="system")localStorage.removeItem(key);else localStorage.setItem(key,choice)}catch(e){}
    paint();
  });
  function systemChanged(){if(choice==="system")paint()}
  if(media.addEventListener)media.addEventListener("change",systemChanged);else if(media.addListener)media.addListener(systemChanged);
  paint();
})();

/* Printed memories: each photograph opens directly at its original aspect ratio. */
(function(){
  "use strict";
  var collection=document.getElementById("memorial-prints"),dialog=document.getElementById("memorial-lightbox");
  if(!collection||!dialog)return;
  var prints=Array.from(collection.querySelectorAll(".memorial-print")),large=document.getElementById("memorial-lightbox-image"),prev=document.getElementById("memorial-prev"),next=document.getElementById("memorial-next"),current=0,opener=null;
  function show(index){
    current=(index+prints.length)%prints.length;
    var photo=prints[current];
    large.classList.remove("memorial-reveal");
    large.src=photo.href;large.alt=photo.dataset.caption;
    if(document.documentElement.dataset.motion==="on"){void large.offsetWidth;large.classList.add("memorial-reveal")}
  }
  prints.forEach(function(photo,index){
    photo.addEventListener("click",function(event){
      if(typeof dialog.showModal!=="function")return;
      event.preventDefault();opener=photo;show(index);dialog.showModal();
    });
  });
  dialog.querySelector(".memorial-lightbox-close").addEventListener("click",function(){dialog.close()});
  prev.addEventListener("click",function(){show(current-1)});
  next.addEventListener("click",function(){show(current+1)});
  dialog.addEventListener("keydown",function(event){if(event.key==="ArrowLeft"||event.key==="ArrowRight"){event.preventDefault();show(current+(event.key==="ArrowLeft"?-1:1))}});
  dialog.addEventListener("click",function(event){if(event.target===dialog)dialog.close()});
  dialog.addEventListener("close",function(){if(opener)opener.focus()});
})();
