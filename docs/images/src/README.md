# Diagram sources

Each PNG in `docs/images/` is rendered from the HTML file of the same name with Playwright (1400 px wide, scale 2).
Fonts: Geist and Geist Mono (SIL OFL), expected in a `fonts/` folder next to the HTML files.

```bash
node -e "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:2});await p.goto('file://'+process.cwd()+'/target-architecture.html');await p.screenshot({path:'target-architecture.png',fullPage:true});await b.close()})()"
```
