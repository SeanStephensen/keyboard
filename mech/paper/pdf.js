// Prints layouts-<pitch>.html to ../out/lim-paper-layouts-<pitch>.pdf (US Letter landscape). Usage: node pdf.js 19|18x17
const {chromium}=require('playwright');const path=require('path');const pitch=process.argv[2]||'19';
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+path.join(__dirname,`layouts-${pitch}.html`));
await p.pdf({path:path.join(__dirname,'..','out',`lim-paper-layouts-${pitch}.pdf`),width:'279.4mm',height:'215.9mm',printBackground:true,preferCSSPageSize:true});
await b.close();})();
