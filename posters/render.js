const n=process.argv[2]||'threads-2027-afterschool-v2';const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/'+n+'.html');await p.evaluate(()=>document.fonts.ready);

await p.screenshot({path:__dirname+'/'+n+'.png'});await b.close()})()
