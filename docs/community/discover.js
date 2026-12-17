// No build step or third-party API. Each source can fail independently.
(() => {
  const byId=id=>document.getElementById('mb-'+id);
  const read=async path=>{
    const r=await fetch(path,{cache:'no-cache'});
    if(!r.ok) throw Error('Catalog unavailable');
    return r.text();
  };
  const day=new Date().toISOString().slice(0,10);
  const within=(start,end,n)=>start<=end && Date.parse(end)-Date.parse(start)<=n*86400000;
  function display(id,rows,empty) {
    const container=byId(id);
    container.replaceChildren();
    if (!rows.length) container.textContent=empty;
    for(const [date,title,url,verb] of rows.slice(0,3)){
      const link=document.createElement('a'),time=document.createElement('time');
      link.href=url;link.textContent=title;
      time.dateTime=date;
      time.textContent=verb+new Date(date).toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'});
      link.append(time);container.append(link);
    }
  }
  read('/CommunityWriterPrograms/catalog.json').then(JSON.parse).then(data=>{
    const count=data.entries.filter(e=>!['paused','redirected'].includes(e.review?.observation)).length;
    byId('writers').textContent=count+' preliminary leads to review';
  }).catch(()=>{});
  import('/ProfileCompass/assets/data.js').then(({modules})=>{
    byId('skills').textContent=modules.length+' topics · '+modules.reduce((n,m)=>n+m.tasks.length,0)+' checklist items';
  }).catch(()=>{});
  read('/FreeDevCertifications/catalog.js').then(raw=>{
    // Read the literal data without executing the directory application.
    const data=JSON.parse(raw.replace(/^\s*window\.CATALOG\s*=\s*/,'').replace(/;\s*$/,''));
    const recent=[],due=[];
    let count=0;
    for(const [provider,name,,type,,url,,offer={}] of data.active){
      const o=offer||{};
      // Match the directory's live listing rules; existing vouchers remain listed until exam expiry.
      const closed=o.claimClosesAt ? Date.now()>=Date.parse(o.claimClosesAt) : !!o.claimBy && o.claimBy<day;
      if(type==='Full scholarship' && (o.opens>day || closed)) continue;
      if(o.examBy<day) continue;
      count++;
      // Discovery feeds only promote opportunities still open to new applicants.
      if(type==='Existing vouchers only'||closed||o.opens>day) continue;
      const added=data.addedOn?.[provider+'|'+name];
      if(!/^https:\/\//i.test(url)) continue;
      const title=name.toLowerCase().includes(provider.toLowerCase())?name:provider+' · '+name;
      if(added && within(added,day,13))recent.push([added,title,url,'']);
      const end=o.claimBy||o.examBy;
      if(end && within(day,end,30))due.push([end,title,url,o.claimBy?(type==='Full scholarship'?'Apply by ':'Claim by '):'Exam by ']);
    }
    byId('certs').textContent=count+' certification listings';
    display('recent',recent.sort((a,b)=>b[0].localeCompare(a[0])),'No new certification listings in the past 14 days.');
    display('due',due.sort((a,b)=>a[0].localeCompare(b[0])),'No upcoming deadlines in the next 30 days.');
  }).catch(()=>{});
})();
