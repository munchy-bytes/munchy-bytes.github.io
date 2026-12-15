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

/* Memorial gallery: no automatic rotation; unavailable images are not shown. */
(function(){
  "use strict";
  var main=document.getElementById("memorial-photo-main"), opener=document.getElementById("memorial-photo-open"), caption=document.getElementById("memorial-photo-caption"), thumbs=document.getElementById("memorial-thumbs"), hint=document.getElementById("memorial-gallery-hint"), dialog=document.getElementById("memorial-lightbox");
  if(!main||!opener||!caption||!thumbs||!dialog)return;
  var buttons=Array.from(thumbs.querySelectorAll(".memorial-thumb")), current=buttons[0], large=document.getElementById("memorial-lightbox-image"), largeCaption=document.getElementById("memorial-lightbox-caption"), prev=document.getElementById("memorial-prev"), next=document.getElementById("memorial-next");
  function available(){return buttons.filter(function(b){return !b.hidden})}
  function refreshControls(){var multiple=available().length>1;thumbs.hidden=!multiple;hint.hidden=!multiple;prev.hidden=!multiple;next.hidden=!multiple}
  function select(button){
    if(!button||button.hidden)return;
    current=button;
    buttons.forEach(function(b){b.setAttribute("aria-pressed",String(b===button))});
    var photo=button.dataset.photo, alt=button.dataset.alt, label=button.dataset.caption;
    main.classList.remove("memorial-reveal");
    main.src=photo;main.alt=alt;opener.href=photo;opener.setAttribute("aria-label","Enlarge photograph: "+label);
    caption.textContent=label;
    if(document.documentElement.dataset.motion==="on"){void main.offsetWidth;main.classList.add("memorial-reveal")}
    if(dialog.open){large.src=photo;large.alt=alt;largeCaption.textContent=label}
  }
  buttons.forEach(function(button,index){
    button.addEventListener("click",function(){select(button)});
    if(index===0)return;
    var img=new Image();
    img.alt="";
    img.onload=function(){button.appendChild(img);button.hidden=false;refreshControls()};
    img.onerror=function(){button.hidden=true;refreshControls()};
    img.src=button.dataset.photo;
  });
  function step(delta){var all=available();if(all.length<2)return;select(all[(all.indexOf(current)+delta+all.length)%all.length])}
  opener.addEventListener("click",function(event){
    if(typeof dialog.showModal!=="function")return;
    event.preventDefault();
    large.src=current.dataset.photo;large.alt=current.dataset.alt;largeCaption.textContent=current.dataset.caption;
    dialog.showModal();
  });
  dialog.querySelector(".memorial-lightbox-close").addEventListener("click",function(){dialog.close()});
  prev.addEventListener("click",function(){step(-1)});
  next.addEventListener("click",function(){step(1)});
  dialog.addEventListener("keydown",function(event){if(event.key==="ArrowLeft"||event.key==="ArrowRight"){event.preventDefault();step(event.key==="ArrowLeft"?-1:1)}});
  dialog.addEventListener("click",function(event){if(event.target===dialog)dialog.close()});
  dialog.addEventListener("close",function(){opener.focus()});
  refreshControls();
})();
