import {classify} from './hdr-classify.mjs';
const $=id=>document.getElementById(id);
const slots=['file','export'];
const records=new Map();
let current;
function end(){
 current?.abort();
 current=null;
 $('cancel').hidden=true;
 for(const id of [...slots,'demo'])$(id).disabled=false;
}
function render(){
 const results=$('results');
 results.replaceChildren();
 results.hidden=!records.size;
 $('clear').hidden=!records.size;
 for(const id of slots){
  if(!records.has(id))continue;
  const {filename,tracks}=records.get(id);
  const label=id==='file'?'ORIGINAL':'EXPORT';
  const column=document.createElement('div');
  for(const [i,t] of tracks.entries()){
   const c=classify(t),section=document.createElement('section');section.className='hdr-result '+c.state;
   const badge=document.createElement('p');badge.className='tag';badge.textContent=`${label} · VIDEO TRACK ${i+1}`;
   const name=document.createElement('small');name.textContent=filename;
   const h=document.createElement('h2');h.textContent=c.title;const p=document.createElement('p');p.textContent=c.detail;section.append(badge,name,h,p);
   const dl=document.createElement('dl');
   for(const [label,value] of [['Codec',t.Format],['HDR format',t.HDR_Format],['Transfer',t.transfer_characteristics],['Color primaries',t.colour_primaries],['Matrix',t.matrix_coefficients],['Range',t.colour_range],['Bit depth',t.BitDepth?`${t.BitDepth}-bit`:null],['Resolution',t.Width&&t.Height?`${t.Width} × ${t.Height}`:null]]){
    const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value||'Not reported';dl.append(dt,dd);
   }
   section.append(dl);
   const routes=[];
   if(c.state==='hdr'){
    routes.push(['Colors look wrong? Make an SDR copy on iPhone','hdr-to-sdr-iphone']);
   }
   if(/^(HEVC|H\.265)$/i.test(t.Format||'')){
    routes.push(['Video won’t play? Try an H.264 copy','hevc-to-mp4-iphone']);
   }
   if(!routes.length)routes.push(['Read the color and codec tags before converting','hdr-vs-hevc-vs-mp4']);
   for(const [text,slug] of routes){
    const row=document.createElement('p'),link=document.createElement('a');
    row.className='hdr-next';link.textContent=text;link.href='/guides/'+slug+'/';
    row.append(link);section.append(row);
   }
   column.append(section);
  }
  results.append(column);
 }
}
function inspect(file,signal){
 if(!/\.(mp4|mov|m4v|mkv|webm)$/i.test(file.name))throw Error('Choose an MP4, MOV, M4V, MKV or WebM video.');
 if(!file.size||file.size>=2*1024**3)throw Error('Choose a non-empty video under 2 GB.');
 return new Promise((resolve,reject)=>{
  const worker=new Worker('/assets/hdr-worker.mjs',{type:'module'});
  const timer=setTimeout(()=>reject(Error('Reading took too long. Try a shorter clip.')),90000);
  signal.addEventListener('abort',()=>{
   worker.terminate();clearTimeout(timer);reject(Error('Cancelled'));
  },{once:true});
  worker.onerror=()=>reject(Error('The checker could not load. Check your connection and try again.'));
  worker.onmessage=({data})=>{
   clearTimeout(timer);worker.terminate();
   if(!data.tracks?.length)reject(Error(data.error||'No readable video track found.'));
   else resolve({filename:file.name,tracks:data.tracks});
  };
  worker.postMessage(file);
 });
}
async function run(id,file){
 end();
 const demo=!id;
 if(demo||records.get('file')?.demo)records.clear();
 else records.delete(id);
 render();
 current=new AbortController();
 const {signal}=current;
 for(const key of [...slots,'demo'])$(key).disabled=true;
 $('cancel').hidden=false;
 const status=$('status');
 status.textContent='Reading video metadata on your device…';
 try{
  if(demo){
   const pair=[];
   for(const slug of ['bars-hlg.mp4','bars-709.mp4']){
    const response=await fetch('/hdr-video-checker/fixtures/'+slug,{signal});
    if(!response.ok)throw Error('Test clips unavailable. Please try again later.');
    const clip=new File([await response.blob()],slug);
    if(signal.aborted)return;
    pair.push(await inspect(clip,signal));
   }
   if(signal.aborted)return;
   slots.forEach((key,i)=>records.set(key,{...pair[i],demo:true}));
   status.textContent='Test clips only. Same pixels, different tags. See the experiment below.';
  }else{
   const record=await inspect(file,signal);
   if(signal.aborted)return;
   records.set(id,record);
   status.textContent=records.size===2?'Compare both sets of tags below. Check the picture in the target player too.':'Result below. Choose the other file to compare tags.';
  }
  render();
 }catch(e){if(!signal.aborted)status.textContent=e.message;}
 finally{if(!signal.aborted)end();}
}
for(const id of slots){
 const drop=$(id==='file'?'drop':'export-drop');
 $(id).onchange=e=>{
  const file=e.target.files[0];e.target.value='';
  if(file)run(id,file);
 };
 drop.ondragover=e=>e.preventDefault();
 drop.ondrop=e=>{e.preventDefault();const file=e.dataTransfer.files[0];if(file)run(id,file);};
}
$('demo').onclick=()=>run();
$('cancel').onclick=()=>{end();$('status').textContent='Check cancelled.';};
function clearFiles(){
 end();records.clear();render();$('status').textContent='Choose a video to start.';
}
$('clear').onclick=clearFiles;
window.addEventListener('pagehide',clearFiles);
