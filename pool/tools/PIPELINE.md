# Nechamit daily video pool — runbook

Nechami (the app user) asks for a series in the app ("נחמית" button). The app emails the request to the owner's Gmail
(subject starts with `בקשה לנחמית:` and the body ends with `NECHAMIT-REQUEST:{json}`).
This runbook keeps **30 days of ready videos** for every request in `pool/<request id>/`, which the app reads.

Everything user-facing is Hebrew. Never put the owner's email address in any file in this repo (it is public).

## 0. Setup
- Repo: `b4120133-hue/nechami-studio` (GitHub Pages, public). If it is not at `/home/claude/nechami-studio`, attach it with add_repo (access "push") and clone it there.
- Always `git pull --rebase --autostash` before committing. Never force-push (another app lives in `kupa/`).
- Tools are in `pool/tools/`: `compose.py`, `music.py`, `overlays.js`, `grab.py`, `rubik800.woff2`, `logo.png`.
- The browser is the **built-in browser** on the owner's Windows computer (`Claude_Browser` tools). ChatGPT and Grok are signed in there and the sites are allowed. If the computer can't be reached, stop and report.

## 1. Requests
- Gmail: search `subject:"בקשה לנחמית" newer_than:90d`. For each message take the JSON after `NECHAMIT-REQUEST:` (join wrapped lines).
  The newest message per `id` wins. Fields: `id, kind, name, text, time, days[7] (0=Sunday…6=Saturday), music (quiet|happy|epic|drums|none), voice (bool), secs, start (YYYY-MM-DD)`.
- Save all to `pool/requests.json` (`{"requests":[...]}`), without any email address.

## 2. What to make
- For each request: target dates = the next 30 days from max(today, start) whose weekday is on in `days` (Israel time).
- Missing = target dates that have no item in `pool/<id>/index.json`. Make the **earliest** missing first.
- Per run make at most ~6 videos overall (spread across requests, earliest dates first).
- Prune: delete items (and their files) dated more than 3 days ago.

## 3. Nechamit — the character (never change)
Reference image: `https://b4120133-hue.github.io/nechami-studio/pool/nechamit_ref.jpg`.
3D Pixar-like cartoon woman: brown shoulder-length hair, big brown eyes, warm smile, **black sunglasses always resting on top of her hair**.
**Modesty, always:** skirt clearly below the knee (midi, not floor length), sleeves below the elbow, closed high neckline.
Only her outfit changes, and an outfit never repeats (keep a list in `index.json` → `history.outfits`, check across all requests).

## 4. Making one video
Keep `pool/<id>/index.json` as `{"items":[{"date","file","poster","title","text"}], "history":{"ideas":[], "outfits":[]}}`.

a. **Plan** (you write it): today's idea for the request's `text` (never repeat an idea in `history.ideas`), a new outfit,
   Hebrew `kicker` (e.g. "היצירה של הבוקר עם נחמית"), Hebrew `title`, and either a steps card (`needT`,`need[]`,`howT`,`how[]`) for crafts/tips
   or a one-line card (`line`) for greetings. Also a WhatsApp caption `text` (Hebrew, 2–5 short lines, may use emoji).
   Real, useful, correct content only (tips must be safe and true).

b. **Image — ChatGPT** (chatgpt.com, new chat). Attach the reference with JavaScript (fetch is blocked by CSP, an image is not):
   ```js
   const im=new Image(); im.crossOrigin='anonymous'; im.src='https://b4120133-hue.github.io/nechami-studio/pool/nechamit_ref.jpg?x='+Date.now();
   await new Promise(r=>{im.onload=r;im.onerror=r;}); const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight;
   c.getContext('2d').drawImage(im,0,0); const b=await new Promise(r=>c.toBlob(r,'image/jpeg',.92));
   const t=[...document.querySelectorAll('input[type=file]')].find(i=>/image/.test(i.accept||'')); const dt=new DataTransfer();
   dt.items.add(new File([b],'nechamit.jpg',{type:'image/jpeg'})); t.files=dt.files; t.dispatchEvent(new Event('change',{bubbles:true}));
   ```
   Then click the message box (pass the tabId in every batch item!) and type an English prompt: "This is NECHAMIT, my recurring cartoon character … keep her exactly the same …
   modesty rules … Create a vertical 9:16 image: <scene>. New outfit for today: <outfit>. <light>. No text in the image." and press Enter.
   Wait (poll every ~15 s) until an `img` with alt starting "Generated image" and naturalWidth>300 exists. Look at it; redo if anything breaks the rules.
   Get it out: draw it to a canvas, `window.__all = dataURL.split(',')[1]`, then pull pieces with tag e.g. `IMG<id><date>` (see `grab.py`), and run `grab.py`.

c. **Video — Grok** (grok.com/imagine). Push the image to `pool/src/<id>_<date>.jpg` (folder names starting with `_` are NOT published), wait for the Pages deploy,
   attach it with the same crossOrigin trick (the input accepts image/jpeg…), make sure "Video" mode is on, type an English motion prompt
   (gentle, cheerful, same style, keep faces and clothes consistent, no text), Enter. Wait until a `video` with `src` on assets.grok.com and duration>0.
   `const b=await (await fetch(v.src,{credentials:'include'})).blob();` → base64 into `window.__all` → pieces → `grab.py`. Check frames (contact sheet) before using it.

d. **Voice** (only if `voice` is true): elevenlabs.io/app/speech-synthesis/text-to-speech (signed in; if the pane is narrow use resize_window 1280x900, reset to "desktop" after).
   The voice **נחמית** is in "My Voices" (it was already selected). Click the text box, ctrl+a, type one short Hebrew line (≤ 12 s), click "Generate speech".
   After ~6 s the page has `document.querySelector('audio').src` = `data:audio/mpeg;base64,…` (~270K chars): pause it, return `"VOXnn:"+base64+":END"` and run `grab.py`.

e. **Finish:** `python3 pool/tools/compose.py clip.mp4 spec.json <music> pool/<id>/<date>.mp4 [voice.mp3]`
   and a poster: `ffmpeg -ss 2 -i pool/<id>/<date>.mp4 -frames:v 1 -vf scale=360:-1 pool/<id>/<date>.jpg`.
   Look at a contact sheet of the result before publishing. Add the item to `index.json`, delete `pool/src/<id>_<date>.jpg`, commit and push.

## 5. Report
End with a short Hebrew summary: how many videos were added per request and how many days ahead each request is now covered.
