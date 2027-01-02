const {baseUrl,launch}=require('./browser.cjs');
(async()=>{
 const {browser,page,errors}=await launch({width:390,height:844,mobile:true,touch:true});
 try{
  await page.goto(baseUrl+'#mode=gallery&view=toward_kitchen&compare=1');await page.waitForSelector('#stage[data-ready=gallery]');
  await page.evaluate(()=>{
    for(const key of ['pointerdown','pointermove','pointerup','lostpointercapture','click','input','change','touchstart','touchend','touchmove'])document.addEventListener(key,e=>{
      console.log(key,[e.target.id,e.pointerId,e.clientX,e.touches?.[0]?.clientX,document.getElementById('split').value,document.getElementById('divider').getBoundingClientRect().x].join(', '));
    });
  });
  const b=await page.locator('#frameRight').boundingBox();console.log('screen',b,await page.locator('#divider').boundingBox());
  const cdp=await page.context().newCDPSession(page);
  for(const [type,points] of [['touchStart',[{x:195,y:280}]],['touchMove',[{x:b.x+b.width*.73,y:280}]],['touchEnd',[]]]){
   await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points});
  }
  await page.waitForTimeout(300);
  console.log('end',await page.locator('#split').inputValue(),page.url());
 } finally {await browser.close()}
})().catch(console.error);
