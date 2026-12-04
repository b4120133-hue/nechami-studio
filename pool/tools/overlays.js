const {chromium}=require('playwright'); const fs=require('fs');
const [,,specFile,outDir]=process.argv; const spec=JSON.parse(fs.readFileSync(specFile,'utf8'));
const font=fs.readFileSync(__dirname+'/rubik800.woff2').toString('base64'); const logo=fs.readFileSync(__dirname+'/logo.png').toString('base64');
const css=`@font-face{font-family:R;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:800}
*{margin:0;box-sizing:border-box} body{width:720px;height:1280px;background:transparent;font-family:R,sans-serif;direction:rtl;color:#fff;overflow:hidden}`;
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:720,height:1280}});
  const shot=async(name,html)=>{ await p.setContent(`<style>${css}</style>${html}`); await p.evaluate(()=>document.fonts.ready); await p.screenshot({path:`${outDir}/${name}.png`,omitBackground:true}); };
  if (!spec.title) await shot('title',''); else await shot('title',`<div style="position:absolute;${(spec.title_pos||'bottom')==='top'?'top:70px':'bottom:190px'};left:40px;right:40px;text-align:center">
    <div style="display:inline-block;background:linear-gradient(135deg,rgba(91,42,134,.88),rgba(200,80,140,.85));padding:22px 34px 26px;border-radius:34px;box-shadow:0 10px 30px rgba(0,0,0,.35)">
      <div style="font-size:30px;letter-spacing:1px;color:#ffe9a8">${spec.kicker}</div>
      <div style="font-size:54px;line-height:1.1;margin-top:6px;text-shadow:0 3px 10px rgba(0,0,0,.3)">${spec.title}</div></div></div>`);
  await shot('logo',`<img src="data:image/png;base64,${logo}" style="position:absolute;bottom:38px;left:34px;width:118px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))">`);
  await shot('cardbg',`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#6a3a8f 0%,#3f1a5c 45%,#1c0a2b 100%)"></div>
    <div style="position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,225,150,.55) 1.5px,transparent 2px);background-size:46px 46px;opacity:.35"></div>
    <div style="position:absolute;inset:22px;border:3px solid rgba(214,178,94,.75);border-radius:26px"></div>`);
  if (spec.shabbat){ const sh=spec.shabbat; await shot('card',`<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:0 46px;gap:22px">
    <div style="font-size:30px;color:#ffe9a8">${spec.kicker||''}</div>
    <div style="font-size:58px;text-align:center;line-height:1.1;text-shadow:0 3px 12px rgba(0,0,0,.4)">${spec.card_title||'שבת שלום'}</div>
    ${sh.parasha?`<div style="font-size:38px;color:#ffe9a8">פרשת ${sh.parasha}</div>`:''}
    <div style="background:rgba(255,255,255,.95);color:#3a1d55;border-radius:26px;padding:20px 22px;width:100%;box-shadow:0 12px 34px rgba(0,0,0,.35)">
      <div style="display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:10px 8px;font-size:27px;text-align:center;align-items:center">
        <b style="color:#b0407a;text-align:right">עיר</b><b style="color:#b0407a;font-size:24px">הדלקת נרות</b><b style="color:#b0407a;font-size:24px">צאת השבת</b>
        ${sh.cities.map(c=>`<b style="text-align:right">${c.name}</b><span style="font-size:32px">${c.candles}</span><span style="font-size:32px">${c.havdalah}</span>`).join('')}
      </div></div>
    ${spec.line?`<div style="font-size:34px;text-align:center;line-height:1.3;text-shadow:0 3px 12px rgba(0,0,0,.45)">${spec.line}</div>`:''}
    <img src="data:image/png;base64,${logo}" style="width:140px;margin-top:6px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))"></div>`); await b.close(); return; }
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
