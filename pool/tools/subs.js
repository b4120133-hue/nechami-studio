// Render subtitle PNGs (720x1280, transparent) for subs.py. usage: node subs.js subs.json outDir
const {chromium}=require('playwright'); const fs=require('fs');
const [,,f,outDir]=process.argv; const subs=JSON.parse(fs.readFileSync(f,'utf8'));
const font=fs.readFileSync(__dirname+'/rubik800.woff2').toString('base64');
const css=`@font-face{font-family:R;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:800}
*{margin:0;box-sizing:border-box} body{width:720px;height:1280px;background:transparent;font-family:R,sans-serif;direction:rtl;color:#fff;overflow:hidden}`;
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:720,height:1280}});
  for (let i=0;i<subs.length;i++){ const s=subs[i]; const pos=s.pos==='top'?'top:60px':'bottom:52px';
    await p.setContent(`<style>${css}</style><div style="position:absolute;${pos};left:168px;right:26px;text-align:center">
      <span style="display:inline-block;background:rgba(25,10,40,.72);padding:10px 20px 13px;border-radius:20px;font-size:33px;line-height:1.3;text-shadow:0 2px 6px rgba(0,0,0,.5)">${s.text}</span></div>`);
    await p.evaluate(()=>document.fonts.ready); await p.screenshot({path:`${outDir}/s${i}.png`,omitBackground:true}); }
  await b.close(); })();
