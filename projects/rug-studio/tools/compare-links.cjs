// Open the saved comparisons exactly as linked in the user guide. Exercise
// both first-load and same-page fragment changes without leaving the fixture.
const {launch,checks,baseUrl,root}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const doc=fs.readFileSync(path.join(__dirname,'../README.md'),'utf8');
const links=[...doc.matchAll(/\(https:\/\/rug\.jlast\.io\/(#[^)]+)\)/g)].map(m=>m[1])
  .filter(hash=>new URLSearchParams(hash.slice(1)).get('compare')==='1');
const catalog=JSON.parse(fs.readFileSync(path.join(root,'catalog.json')));
const name={lahjargold:'Lahjar Gold',lahjarnavy:'Lahjar Navy',lahjarred:'Lahjar Red',
            current:'Current rug',molly:'Molly Brick',waville:'Waville Terra'};
const size=k=>k==='molly'?'6′7″ × 9′2″':k==='current'?'5′ × 8′':'7′6″ × 9′6″';
async function run(mobile){
  const {page,browser,errors}=await launch({width:mobile?390:1440,height:mobile?844:900,touch:mobile,mobile});
  const find=id=>page.locator('#'+id);
  try{
    assert.equal(links.length,3);
    for(const hash of links){
      const params=new URLSearchParams(hash.slice(1));
      const rug=params.get('rug'),left=params.get('left'),view=params.get('view');
      await page.goto(baseUrl+hash,{waitUntil:'domcontentloaded'});
      await page.waitForFunction(k=>document.querySelector('#rugs [aria-pressed=true]')?.dataset.rug===k,rug);
      await page.waitForSelector('#stage[data-ready=live][aria-busy=false]');
      assert.equal(await find('problem').isVisible(),false);
      assert.equal(await find('listing').getAttribute('href'),catalog[rug].url);
      assert.equal(await find('compare').getAttribute('aria-pressed'),'true');
      assert.equal(await find('camera').locator('span').textContent(),view==='plan'?'Overhead':'Windows');
      assert.equal(await page.locator('#lights [aria-pressed=true]').getAttribute('data-light'),'overcast');
      for(const [k,id] of [[left,'leftLabel'],[rug,'rightLabel']]){
        assert.equal(await find(id).locator('small').textContent(),size(k));
        assert((await find(id).textContent()).includes(name[k]));
      }
      assert.equal(await find('split').inputValue(),String(100*Number(params.get('split'))));
      await page.waitForTimeout(300);
      assert.equal(new URL(page.url()).hash,hash);
      await page.screenshot({path:path.join(checks,'link-'+rug+(mobile?'-phone':'-desktop')+'.png')});
    }
    assert.deepEqual(errors,[]);
    console.log(mobile?'Phone':'Desktop','All three guide links preserve the view, divider, products and dimensions.');
  }finally{await browser.close()}
}
(async()=>{await run(false);await run(true)})().catch(e=>{console.error(e);process.exitCode=1});
