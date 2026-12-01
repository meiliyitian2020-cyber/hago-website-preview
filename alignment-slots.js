// Reserve the template text rectangles without changing typography.
function alignProductSlots(){
 const reference=ALIGN_REFERENCE[lang];
 const issues=[];
 function probe(element, text, dimension, html=false){
  if(!element)return;
  element.style.removeProperty(dimension);
  if(!element.getClientRects().length)return;
  const clone=element.cloneNode(true);
  const label=$('span',clone)||clone;
  if(html)clone.innerHTML=text;else label.textContent=text;
  clone.inert=true;
  Object.assign(clone.style,{position:'fixed',left:'0',top:'-10000px',
   visibility:'hidden',pointerEvents:'none',width:dimension==='width'?'max-content':element.getBoundingClientRect().width+'px',
   minHeight:'0',height:'auto'});
  element.after(clone);
  const size=clone.getBoundingClientRect()[dimension];
  const baselineScrollHeight=clone.scrollHeight;
  clone.remove();
  element.style[dimension]=size+'px';
  if(dimension==='height'&&element.scrollHeight>baselineScrollHeight+2)issues.push(element.textContent);
 }
 if(activePage==='home'){
  probe($('#hello h1'),reference.home.title,'height',true);
  probe($('#hello .hero-description'),(lang==='zh'&&innerWidth>680?reference.home.description.replace('Hago','Hago 官方网站'):reference.home.description),'height',true);
  reference.home.scenes.forEach((scene,i)=>{
   probe($('#'+scene.id+' .scene-copy h2'),scene.title,'height',true);
   probe($('#'+scene.id+' .scene-copy>p'),scene.description,'height',true);
   probe($('.screen-nav [data-slide="'+(i+1)+'"]'),scene.title,'width');
  });
  fitMobileHome(true);
 }else{
  let intro=reference[activePage]?.intro;
  if(activePage.startsWith('policy/'))intro=reference.policyDescriptions[activePage.split('/')[1]];
  if(activePage==='law-enforcement')intro=reference.policyDescriptions.law;
  if(activePage==='about'&&lang==='zh'&&innerWidth>680)intro=intro.replace('Hago','Hago Official Site');
  if(intro)probe($('.page-intro>.wrap>p'),intro,'height',true);
  if(activePage==='about'){
   probe($('.about-copy h2'),reference.about.heading,'height',true);
   $$('.about-copy>p').forEach((p,i)=>{
    const text=reference.about.paragraphs[i];
    const useLongerReference=innerWidth<=680&&(lang==='en'||lang==='hi');
    probe(p,useLongerReference?text.replaceAll('Hago','Game Chat'):text,'height',true);
   });
   $$('.about-values article').forEach((article,i)=>{
    probe($('h3',article),reference.about.values[i][0],'height',true);
    probe($('p',article),reference.about.values[i][1],'height',true);
   });
  }
  if(activePage==='help'){
   const items=reference.faqs.filter(f=>helpCategory==='all'||f[0]===helpCategory);
   if(!searchQuery)$$('.faq-item summary').forEach((item,i)=>probe(item,items[i][1].replace('Hago','Game Chat'),'height'));
   $$('.support-guide li').forEach((item,i)=>probe(item,reference.help.preparation[helpCategory][i].replace('Hago','Game Chat'),'height'));
  }
  probe($('.footer-brand>p'),reference.footer.tagline,'height',true);
 }
 document.documentElement.dataset.alignmentIssues=JSON.stringify(issues);
}
const renderProduct=render;
render=function(){
 renderProduct();
 alignProductSlots();
 document.fonts?.ready.then(alignProductSlots);
};
window.addEventListener('resize',()=>requestAnimationFrame(alignProductSlots));
