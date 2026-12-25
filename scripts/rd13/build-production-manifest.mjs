import fs from 'node:fs';
import path from 'node:path';

const root=process.cwd();
const source='data/rd13/manifest-candidate';
const shards=[
  'assets-001-064.json','assets-065-096.json','assets-097-128.json',
  'assets-129-144.json','assets-145-160.json','assets-161-172.json'
];
const metadata=JSON.parse(fs.readFileSync(path.join(root,'data/rd13/manifest-candidate.json'),'utf8'));
const covers=JSON.parse(fs.readFileSync(path.join(root,'diagnostics/rd13/home-covers-manifest.json'),'utf8'));
const extras=JSON.parse(fs.readFileSync(path.join(root,source,'readingview-extras.json'),'utf8'));
const byUrl=new Map();
function add(item){
  if(!item||typeof item.url!=='string'||!item.url.startsWith('https://archive.org/'))throw Error('URL non valida nel manifest RD-13');
  if(!['image','font'].includes(item.type)||!Number.isSafeInteger(item.size)||item.size<=0||item.size>10*1024*1024||!Number.isSafeInteger(item.crc32)||!Array.isArray(item.issues)||!item.issues.length)throw Error('Metadati asset non validi: '+item.url);
  const old=byUrl.get(item.url);
  if(old){
    if(old.type!==item.type||old.size!==item.size||old.crc32!==(item.crc32>>>0))throw Error('Collisione metadati URL: '+item.url);
    old.issues=[...new Set([...old.issues,...item.issues])].sort((a,b)=>a-b);
    old.home=old.home||item.home===true;
  }else byUrl.set(item.url,{url:item.url,type:item.type,size:item.size,crc32:item.crc32>>>0,issues:[...new Set(item.issues)].sort((a,b)=>a-b),...(item.home?{home:true}:{})});
}
for(const file of shards){
  const doc=JSON.parse(fs.readFileSync(path.join(root,source,file),'utf8'));
  if(!Array.isArray(doc.assets))throw Error('Shard privo di assets: '+file);
  for(const tuple of doc.assets){
    if(!Array.isArray(tuple)||tuple.length!==5)throw Error('Tupla non valida: '+file);
    const [url,type,size,crc32,issues]=tuple;
    if(type==='font')continue;
    add({url,type,size,crc32,issues});
  }
}
for(const tuple of extras.assets){
  if(!Array.isArray(tuple)||tuple.length!==5)throw Error('Tupla ReadingView non valida');
  const [url,type,size,crc32,issues]=tuple;
  add({url,type,size,crc32,issues});
}
for(const item of metadata.sharedAssets)add(item);
for(const item of covers.assets)add({...item,home:true});
const assets=[...byUrl.values()].sort((a,b)=>a.url.localeCompare(b.url));
const images=assets.filter(x=>x.type==='image').length;
const fonts=assets.filter(x=>x.type==='font').length;
const home=assets.filter(x=>x.home).length;
const totalBytes=assets.reduce((sum,x)=>sum+x.size,0);
if(assets.length!==metadata.counts.uniqueCandidateUrls||images!==metadata.counts.uniqueImageUrls||fonts!==metadata.sharedAssets.length||home!==172||totalBytes!==metadata.counts.totalBytes)throw Error(JSON.stringify({assets:assets.length,images,fonts,home,totalBytes,expected:metadata.counts}));
const output={schemaVersion:1,status:'validated-build-manifest',scope:'issues-1-172; remote images and fonts only; videos excluded',count:assets.length,images,fonts,homeCovers:home,totalBytes,issues:172,generatedFrom:'data/rd13/manifest-candidate.json',assets};
const destination=process.argv[2]||'data/rd13/production-manifest.json';
fs.mkdirSync(path.dirname(path.join(root,destination)),{recursive:true});
fs.writeFileSync(path.join(root,destination),JSON.stringify(output));
console.log(JSON.stringify({destination,count:assets.length,images,fonts,homeCovers:home,totalBytes,maxAssetBytes:Math.max(...assets.map(x=>x.size))}));
