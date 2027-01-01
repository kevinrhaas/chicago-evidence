const {chromium}=require('playwright');
const fs=require('node:fs');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 try{
 const page=await browser.newPage();
 const errors=[];
 page.on('pageerror',error=>errors.push(error.message));
 page.on('console',entry=>{if(entry.type()==='error')errors.push(entry.text())});
 page.on('request',req=>{if(!req.url().startsWith('file:'))errors.push(req.url())});
 for(const [width,height] of [[1320,930],[390,844],[320,568]]) {
   await page.setViewportSize({width,height});
   await page.goto('about:blank'); await page.setContent(fs.readFileSync(process.argv[2],'utf8'));
   assert.deepEqual(errors,[]);
   if(width!==320)await page.screenshot({path:require('node:path').join(__dirname,'atlas-'+width+'.png'),fullPage:true});
   const report=await page.evaluate(()=>{
    const fail=m=>{throw Error(m+' in '+p().id+' '+r().id)};
    const overflow=()=>{if(document.documentElement.scrollWidth>innerWidth)fail('overflow')};
    const choose=(id,i)=>{$(id).value=i;$(id).dispatchEvent(new Event('change'))};
    let visited=0,nFloors=0;
    const approx={};
    for(let b=0;b<plans.length;b++){
      choose('landmark',b);
      for(let j=0;j<p().rooms.length;j++){
        choose('room',j);
        if($('name').textContent!==r().label||document.querySelector('.chosen')?.dataset.idx!==String(j))fail('target');
        if(!document.querySelector('circle'))fail('missing target');
        if(!$('via').lastElementChild?.textContent.includes(r().label))fail('itinerary missing target');
        overflow();
        visited++;
      }
      for(let i=0;i<p().levels.length;i++){
        const tab=$('levels').children[i];
        tab.click();
        if(tab.getAttribute('aria-pressed')!=='true')fail('tab');
        const polys=[...document.querySelectorAll('.base')];
        if(polys.length!==p().rooms.filter(s=>s.level===i).length)fail('wrong floor');
        if(!polys.length)fail('empty floor');
        const labels=[...document.querySelectorAll('svg text')].map(e=>e.getBoundingClientRect());
        for(let a=0;a<labels.length;a++)for(let c=0;c<a;c++) {
            const h=labels[a],g=labels[c];
            if(Math.min(h.right,g.right)-Math.max(h.left,g.left)>1&&Math.min(h.bottom,g.bottom)-Math.max(h.top,g.top)>1)approx[p().label]=(approx[p().label]||0)+1;
        }
        overflow();
        polys[0].dispatchEvent(new MouseEvent('click',{bubbles:true}));
        if(+$('room').value!==+polys[0].dataset.idx)fail('click');
        nFloors++;
      }
    }
    choose('landmark',0);choose('room',0);
    $('prev').click();if(r()!==plans.at(-1).rooms.at(-1))fail('prev');
    $('next').click();if(r()!==plans[0].rooms[0])fail('next');
    return {visited,nFloors,overlappingLabels:approx};
   });
   console.log({width,...report});
   assert.deepEqual(errors,[]);
 }
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
