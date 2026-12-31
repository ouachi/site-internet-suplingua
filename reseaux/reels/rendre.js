// node rendre.js reel-1 : crée la vidéo (muette) et la couverture. FFMPEG peut indiquer le chemin de ffmpeg.
const {chromium}=require('playwright'),{execFileSync:x}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
(async()=>{const n=process.argv[2],F=30,N=3,d=fs.mkdtempSync(path.join(process.env.TRAVAIL||os.tmpdir(),'reel-')),b=await chromium.launch();
const ouvre=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,n+'.html'));await p.evaluate(()=>document.fonts.ready);return p};
const T=await (await ouvre()).evaluate(()=>DUREE)*F;
await Promise.all([...Array(N).keys()].map(async k=>{const p=await ouvre();for(let i=k;i<T;i+=N){await p.evaluate(t=>poser(t),i/F);await p.screenshot({path:`${d}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}}));
await b.close();const o=path.join(__dirname,n);fs.copyFileSync(`${d}/${String(Math.round(2.8*F)).padStart(5,'0')}.jpg`,o+'-couverture.jpg');
x(process.env.FFMPEG||'ffmpeg',['-y','-loglevel','error','-framerate',F,'-i',d+'/%05d.jpg','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',o+'.mp4'])})()
