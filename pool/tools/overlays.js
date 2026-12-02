const {chromium}=require('playwright'); const fs=require('fs');
const [,,specFile,outDir]=process.argv; const spec=JSON.parse(fs.readFileSync(specFile,'utf8'));
const font=fs.readFileSync(__dirname+'/rubik800.woff2').toString('base64'); const logo=fs.readFileSync(__dirname+'/logo.png').toString('base64');
const css=`@font-face{font-family:R;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:800}
*{margin:0;box-sizing:border-box} body{width:720px;height:1280px;background:transparent;font-family:R,sans-serif;direction:rtl;color:#fff;overflow:hidden}`;
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:720,height:1280}});
  const shot=async(name,html)=>{ await p.setContent(`<style>${css}</style>${html}`); await p.evaluate(()=>document.fonts.ready); await p.screenshot({path:`${outDir}/${name}.png`,omitBackground:true}); };
  await shot('title',`<div style="position:absolute;top:70px;left:40px;right:40px;text-align:center">
    <div style="display:inline-block;background:linear-gradient(135deg,rgba(91,42,134,.88),rgba(200,80,140,.85));padding:22px 34px 26px;border-radius:34px;box-shadow:0 10px 30px rgba(0,0,0,.35)">
      <div style="font-size:30px;letter-spacing:1px;color:#ffe9a8">${spec.kicker}</div>
      <div style="font-size:54px;line-height:1.1;margin-top:6px;text-shadow:0 3px 10px rgba(0,0,0,.3)">${spec.title}</div></div></div>`);
  await shot('logo',`<img src="data:image/png;base64,${logo}" style="position:absolute;bottom:38px;left:34px;width:118px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))">`);
  if (spec.line){ await shot('card',`<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:0 56px;gap:30px">
    <div style="font-size:30px;color:#ffe9a8">${spec.kicker}</div>
    <div style="font-size:52px;text-align:center;line-height:1.25;text-shadow:0 3px 14px rgba(0,0,0,.45)">${spec.line}</div>
    <img src="data:image/png;base64,${logo}" style="width:160px;margin-top:10px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))"></div>`); await b.close(); return; }
  if (!spec.need){ await b.close(); return; }
  await shot('card',`<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:0 48px;gap:26px">
    <div style="font-size:30px;color:#ffe9a8">${spec.kicker}</div>
    <div style="font-size:50px;text-align:center;line-height:1.15;text-shadow:0 3px 12px rgba(0,0,0,.4)">${spec.title}</div>
    <div style="background:rgba(255,255,255,.94);color:#3a1d55;border-radius:30px;padding:26px 30px;width:100%;box-shadow:0 12px 34px rgba(0,0,0,.35)">
      <div style="font-size:32px;color:#b0407a;margin-bottom:10px">${spec.needT}</div>
      <div style="font-size:27px;line-height:1.5">${spec.need.map(x=>'• '+x).join('<br>')}</div>
      <div style="height:2px;background:#ead9f2;margin:18px 0"></div>
      <div style="font-size:32px;color:#b0407a;margin-bottom:10px">${spec.howT}</div>
      <div style="font-size:27px;line-height:1.5">${spec.how.map((x,i)=>(i+1)+'. '+x).join('<br>')}</div></div>
    <img src="data:image/png;base64,${logo}" style="width:150px;margin-top:8px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))"></div>`);
  await b.close(); })();
