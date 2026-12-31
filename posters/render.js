const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/threads-2027-afterschool.html');await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>[document.documentElement.scrollHeight,document.fonts.check('20px P'),document.querySelector('.t').getBoundingClientRect().bottom,document.querySelector('.c').getBoundingClientRect().top]));
await p.screenshot({path:__dirname+'/threads-2027-afterschool.png'});await b.close()})()
