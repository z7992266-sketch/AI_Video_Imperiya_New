const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const [,,v,mode,arg]=process.argv;const ws=JSON.parse(fs.readFileSync(`words_${v}.json`)).words;
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(()=>document.fonts.load('900 50px IB'));await p.evaluate(w=>{window.ws=w},ws);
const fr=async t=>Buffer.from((await p.evaluate(([v,t])=>{render(v,t,ws);return document.getElementById('c').toDataURL('image/jpeg',.95)},[v,t])).split(',')[1],'base64');
if(mode=='cuts'){const j=fs.existsSync('cuts.json')?JSON.parse(fs.readFileSync('cuts.json')):{};j[v]={ch:(await p.evaluate(v=>cuts(v),v)).slice(1),dur:Math.round(await p.evaluate(v=>dur(v),v)*30)/30};fs.writeFileSync('cuts.json',JSON.stringify(j));console.log(JSON.stringify(j))}else if(mode=='prev'){for(const t of arg.split(','))fs.writeFileSync(`prev/${v}_${(+t).toFixed(2).padStart(5,'0')}.jpg`,await fr(+t))}
else{const D=await p.evaluate(v=>dur(v),v),N=Math.round(D*30);const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-r','30',`sil_${v}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<N;i++){if(!f.stdin.write(await fr(i/30)))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r));console.log(v,N,'frames')}
await b.close()})();
