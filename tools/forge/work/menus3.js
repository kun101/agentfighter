const path=require('path'),b=require('/home/user/agentfighter/tests/browser');const[,,tag,w,h,mob]=process.argv;
(async()=>{const br=await b('chromium',{args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const c=await br.newContext({viewport:{width:+w,height:+h},hasTouch:!!mob,isMobile:!!mob}),p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{const r=window.requestAnimationFrame;window.__raf=r;window.requestAnimationFrame=f=>{window.__f=f;return 1;};});
await p.goto('file:///home/user/agentfighter/index.html');await p.waitForFunction(()=>document.body.classList.contains('ready'),null,{polling:150});
await p.waitForFunction(()=>G3.loaded(ROSTER.map(c=>c.id),'core'),null,{timeout:40000});
const S={title:"new TitleScene()",menu:"new MenuScene()",select:"new SelectScene('versus')",vs:"new VsScene(CHARS.gpt,CHARS.deepseek,'city',{})",options:"new OptionsScene(()=>{})",fight:"new FightScene(CHARS.gemini,CHARS.muse,'city',{mode:'versus',level:2})"};
for(const[n,s]of Object.entries(S)){
 await p.evaluate(s=>{Game.go(eval(s));},s);
 await p.evaluate(()=>G3.stage('city'));await p.waitForTimeout(700);
 await p.evaluate(n=>{const ctx=document.getElementById('game').getContext('2d'),M=Game.scene;if(n==='fight'){for(let i=0;i<330;i++)M.update();}else for(let i=0;i<60;i++)if(Game.scene===M)M.update();
  for(let i=0;i<3;i++){ctx.setTransform(Render.px,0,0,Render.px,0,0);ctx.clearRect(0,0,W,H);M.draw(ctx);if(!M.fightView)menu3d(M);}},n).catch(e=>console.log(n,e.message.slice(0,200)));
 await p.screenshot({path:`/tmp/claude-0/s/336307098625/scratchpad/shots/m/${tag}-${n}.png`});}
await br.close();})();
