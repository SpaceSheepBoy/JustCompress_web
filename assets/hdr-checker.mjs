import {classify} from './hdr-classify.mjs';
const ja=document.documentElement.lang==='ja';
const local=(en,jp)=>ja?jp:en;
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
  const label=id==='file'?local('ORIGINAL','元動画'):local('EXPORT','書き出した動画');
  const column=document.createElement('div');
  for(const [i,t] of tracks.entries()){
   const c=classify(t),section=document.createElement('section');section.className='hdr-result '+c.state;
   const badge=document.createElement('p');badge.className='tag';badge.textContent=`${label} · ${local('VIDEO TRACK','映像トラック')} ${i+1}`;
   const name=document.createElement('small');name.textContent=filename;
   const h=document.createElement('h2');h.textContent=ja?({
    'Mixed HDR / SDR signals':'HDRとSDRの情報が混在しています',
    'Dolby Vision detected':'Dolby Visionを検出しました',
    'HLG HDR detected':'HLG方式のHDR動画です',
    'PQ HDR detected':'PQ方式のHDR動画です',
    'HDR metadata needs review':'HDR情報の確認が必要です',
    'Tagged as SDR':'SDRのタグがあります',
    'HDR / SDR not confirmed':'HDRかSDRか判定できません'
   }[c.title]||'判定できません'):c.title;const p=document.createElement('p');p.textContent=ja?({
    hdr:'HDRの情報があります。再生先がHDRに対応していない場合は、元動画からSDRのコピーを作ってみてください。',
    sdr:'伝達特性はSDRです。色が正しいかどうかは元動画と同じ場面で見比べてください。',
    uncertain:'タグが矛盾しているか、伝達特性を判別できません。変換する前に元動画の情報を確認してください。',
    unknown:'伝達特性を確認できません。HEVC、10ビット、BT.2020だけではHDRと判定できません。'
   }[c.state]):c.detail;section.append(badge,name,h,p);
   const dl=document.createElement('dl');
   for(const [label,value] of [[local('Codec','コーデック'),t.Format],[local('HDR format','HDR形式'),t.HDR_Format],[local('Transfer','伝達特性'),t.transfer_characteristics],[local('Color primaries','色域'),t.colour_primaries],[local('Matrix','マトリクス'),t.matrix_coefficients],[local('Range','レンジ'),t.colour_range],[local('Bit depth','ビット深度'),t.BitDepth?`${t.BitDepth}-bit`:null],[local('Resolution','解像度'),t.Width&&t.Height?`${t.Width} × ${t.Height}`:null]]){
    const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value||local('Not reported','情報なし');dl.append(dt,dd);
   }
   section.append(dl);
   const routes=[];
   if(ja){
    routes.push(['iPhoneでHDR動画をSDRに変換する','hdr-to-sdr-iphone/ja']);
   }else if(c.state==='hdr'){
    routes.push(['Colors look wrong? Make an SDR copy on iPhone','hdr-to-sdr-iphone']);
   }
   if(!ja&&/^(HEVC|H\.265)$/i.test(t.Format||'')){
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
 if(!/\.(mp4|mov|m4v|mkv|webm)$/i.test(file.name))throw Error(local('Choose an MP4, MOV, M4V, MKV or WebM video.','MP4、MOV、M4V、MKV、WebMの動画を選んでください。'));
 if(!file.size||file.size>=2*1024**3)throw Error(local('Choose a non-empty video under 2 GB.','空のファイルは読み取れません。2 GB未満の動画を選んでください。'));
 return new Promise((resolve,reject)=>{
  const worker=new Worker('/assets/hdr-worker.mjs',{type:'module'});
  const timer=setTimeout(()=>reject(Error(local('Reading took too long. Try a shorter clip.','読み取りがタイムアウトしました。短い動画をお試しください。'))),90000);
  signal.addEventListener('abort',()=>{
   worker.terminate();clearTimeout(timer);reject(Error('Cancelled'));
  },{once:true});
  worker.onerror=()=>reject(Error(local('The checker could not load. Check your connection and try again.','読み込めませんでした。接続を確認してもう一度お試しください。')));
  worker.onmessage=({data})=>{
   clearTimeout(timer);worker.terminate();
   if(!data.tracks?.length)reject(Error(ja?'映像を読み取れません。元のMP4またはMOVをお試しください。':data.error||'No readable video track found.'));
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
 status.textContent=local('Reading video metadata on your device…','端末上で動画の情報を読み取っています…');
 try{
  if(demo){
   const pair=[];
   for(const slug of ['bars-hlg.mp4','bars-709.mp4']){
    const response=await fetch('/hdr-video-checker/fixtures/'+slug,{signal});
    if(!response.ok)throw Error(local('Test clips unavailable. Please try again later.','テスト動画を読み込めません。しばらくしてからお試しください。'));
    const clip=new File([await response.blob()],slug);
    if(signal.aborted)return;
    pair.push(await inspect(clip,signal));
   }
   if(signal.aborted)return;
   slots.forEach((key,i)=>records.set(key,{...pair[i],demo:true}));
   status.textContent=local('Test clips only. Same pixels, different tags. See the experiment below.','同じ画素に異なるタグを付けたテスト動画です。詳しくは下の比較をご覧ください。');
  }else{
   const record=await inspect(file,signal);
   if(signal.aborted)return;
   records.set(id,record);
   status.textContent=records.size===2?local('Compare both sets of tags below. Check the picture in the target player too.','下の表で両方のタグを比較し、実際に使うプレーヤーでも映像を確認してください。'):local('Result below. Choose the other file to compare tags.','下に結果を表示しました。別の動画を選ぶと比較できます。');
  }
  render();
 }catch(e){if(!signal.aborted)status.textContent=ja&&!(e.message||'').match(/[ぁ-んァ-ヿ]/)?'動画を確認できませんでした。もう一度お試しください。':e.message;}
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
$('cancel').onclick=()=>{end();$('status').textContent=local('Check cancelled.','確認を中止しました。');};
function clearFiles(){
 end();records.clear();render();$('status').textContent=local('Choose a video to start.','動画を選んでください。');
}
$('clear').onclick=clearFiles;
window.addEventListener('pagehide',clearFiles);
