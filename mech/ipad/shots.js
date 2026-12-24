// Renders out/pngs.json to out/png/*.png
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2360,height:1640},deviceScaleFactor:1});
for(const [n,s] of JSON.parse(fs.readFileSync(path.join(__dirname,'out','pngs.json')))){await p.setContent(`<html><body style="margin:0">${s}</body></html>`);await p.screenshot({path:path.join(__dirname,'out','png',n+'.png')});}
await b.close();})();
