// Prints layouts.html to ../out/lim-paper-layouts.pdf (US Letter landscape).
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+path.join(__dirname,'layouts.html'));
await p.pdf({path:path.join(__dirname,'..','out','lim-paper-layouts.pdf'),width:'279.4mm',height:'215.9mm',printBackground:true,preferCSSPageSize:true});
await b.close();})();
