import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';

const ROOT=process.cwd();
const INPUT='data/rd13/manifest-candidate';
const WIDTH=16;
const LAST=172;

export function issueShardKey(issue){
  if(!Number.isInteger(issue)||issue<1||issue>LAST)throw new RangeError('Invalid RD-13 issue number');
  const start=Math.floor((issue-1)/WIDTH)*WIDTH+1;
  const end=Math.min(LAST,start+WIDTH-1);
  return String(start).padStart(3,'0')+'-'+String(end).padStart(3,'0');
}

export function partitionAssets(assets){
  const shards=new Map();
  for(let start=1;start<=LAST;start+=WIDTH){
    const end=Math.min(LAST,start+WIDTH-1);
    shards.set(issueShardKey(start),{start,end,assets:[]});
  }
  for(const item of assets){
    if(!item||typeof item.url!=='string'||!Array.isArray(item.issues)||!item.issues.length)throw Error('Invalid sharded manifest asset');
    const destinations=new Set(item.issues.map(issueShardKey));
    for(const key of destinations)shards.get(key).assets.push(item);
  }
  for(const shard of shards.values())shard.assets.sort((a,b)=>a.url.localeCompare(b.url));
  return shards;
}

function add(byUrl,item){
  if(!item||typeof item.url!=='string'||!item.url.startsWith('https://archive.org/'))throw Error('Invalid Archive.org URL in RD-13 candidate');
  if(!['image','font'].includes(item.type)||!Number.isSafeInteger(item.size)||item.size<=0||item.size>10*1024*1024||!Number.isSafeInteger(item.crc32)||!Array.isArray(item.issues)||!item.issues.length)throw Error('Invalid RD-13 asset metadata');
  const old=byUrl.get(item.url);
  if(old){
    if(old.type!==item.type||old.size!==item.size||old.crc32!==(item.crc32>>>0))throw Error('Conflicting metadata for identical RD-13 URL');
    old.issues=[...new Set([...old.issues,...item.issues])].sort((a,b)=>a-b);
    old.home=old.home||item.home===true;
  }else byUrl.set(item.url,{url:item.url,type:item.type,size:item.size,crc32:item.crc32>>>0,issues:[...new Set(item.issues)].sort((a,b)=>a-b),...(item.home?{home:true}:{})});
}

// Every image shown as a cover, in download order: issue covers (home, Search, side panel), story images
// (Browse titles and side panel), then the cards of the Companies and Ads tabs in Browse.
// The card choice mirrors assets/js/titles.js: newest row of each name that has an image.
export function coverImages(root=ROOT){
  const window={};
  for(const file of ['catalog','titles-data','index-extra'])vm.runInNewContext(fs.readFileSync(path.join(root,'assets/data',file+'.js'),'utf8'),{window});
  const extra=window.CINEFEX_INDEX;
  const normalize=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase().replace(/[’‘]/g,"'").replace(/[^a-z0-9]+/g,' ').trim();
  const cards=set=>{
    const groups=new Map();
    for(const [issue,page,name,image] of set.rows){const key=normalize(set.names[name][0]);if(!groups.has(key))groups.set(key,[]);groups.get(key).push({issue,page,image});}
    return [...groups.values()].map(rows=>rows.sort((a,b)=>b.issue-a.issue||String(a.page).localeCompare(String(b.page),undefined,{numeric:true})).find(row=>row.image)).filter(Boolean).map(row=>extra.ia+row.image);
  };
  return [...new Set([...window.CATALOG.map(x=>x.cover),...window.TITLES.map(x=>x.image),...cards(extra.companies),...cards(extra.ads)].filter(Boolean))];
}

export function buildShardedManifest({root=ROOT,outputDir='diagnostics/rd13/manifests'}={}){
  const metadata=JSON.parse(fs.readFileSync(path.join(root,'data/rd13/manifest-candidate.json'),'utf8'));
  const byUrl=new Map();
  const files=['assets-001-064.json','assets-065-096.json','assets-097-128.json','assets-129-144.json','assets-145-160.json','assets-161-172.json'];
  for(const file of files){
    const doc=JSON.parse(fs.readFileSync(path.join(root,INPUT,file),'utf8'));
    if(!Array.isArray(doc.assets))throw Error('Missing assets array: '+file);
    for(const tuple of doc.assets){
      if(!Array.isArray(tuple)||tuple.length!==5)throw Error('Invalid asset tuple: '+file);
      const [url,type,size,crc32,issues]=tuple;
      if(type!=='font')add(byUrl,{url,type,size,crc32,issues});
    }
  }
  const extras=JSON.parse(fs.readFileSync(path.join(root,INPUT,'readingview-extras.json'),'utf8'));
  const extraItems=[];
  for(const tuple of extras.assets){
    if(!Array.isArray(tuple)||tuple.length!==5)throw Error('Invalid ReadingView extra tuple');
    const [url,type,size,crc32,issues]=tuple;add(byUrl,{url,type,size,crc32,issues});extraItems.push({url,size,crc32:crc32>>>0,issues});
  }
  for(const item of metadata.sharedAssets)add(byUrl,item);
  const coversDoc=JSON.parse(fs.readFileSync(path.join(root,'diagnostics/rd13/home-covers-manifest.json'),'utf8'));
  if(coversDoc.count!==172||!Array.isArray(coversDoc.assets)||coversDoc.assets.length!==172)throw Error('Invalid home-cover manifest');
  const covers=coversDoc.assets.map(item=>({...item,home:true}));
  const assets=[...byUrl.values()];
  const imageAssets=assets.filter(x=>x.type==='image');
  const fonts=assets.filter(x=>x.type==='font');
  const totalBytes=assets.reduce((n,x)=>n+x.size,0);
  if(assets.length!==metadata.counts.uniqueCandidateUrls||imageAssets.length!==metadata.counts.uniqueImageUrls||fonts.length!==metadata.sharedAssets.length||totalBytes!==metadata.counts.totalBytes)throw Error('Candidate manifest totals do not match approved inventory metadata');
  const shards=partitionAssets(imageAssets);
  const covered=new Set([...shards.values()].flatMap(s=>s.assets.flatMap(a=>a.issues)));
  if(covered.size!==LAST||Array.from({length:LAST},(_,i)=>i+1).some(n=>!covered.has(n)))throw Error('Issue coverage is incomplete');
  const output=path.join(root,outputDir);
  fs.mkdirSync(output,{recursive:true});
  const shardIndex=[];
  for(const [key,shard] of shards){
    const filename='issues-'+key+'.json';
    const document={schemaVersion:1,scope:'issues-'+key,issueStart:shard.start,issueEnd:shard.end,count:shard.assets.length,assets:shard.assets};
    fs.writeFileSync(path.join(output,filename),JSON.stringify(document));
    shardIndex.push({issueStart:shard.start,issueEnd:shard.end,path:filename,count:shard.assets.length});
  }
  fs.writeFileSync(path.join(output,'shared-assets.json'),JSON.stringify({schemaVersion:1,count:fonts.length,assets:fonts}));
  fs.writeFileSync(path.join(output,'home-covers.json'),JSON.stringify({schemaVersion:1,count:covers.length,assets:covers}));
  const coverItems=coverImages(root).map(url=>{const item=byUrl.get(url);if(!item)throw Error('Cover missing from the catalogue: '+url);return item;});
  fs.writeFileSync(path.join(output,'covers.json'),JSON.stringify({schemaVersion:1,count:coverItems.length,assets:coverItems}));
  const index={schemaVersion:1,status:'generated-sharded-candidate',scope:'issues-1-172; images and fonts only; videos excluded',issueCount:LAST,issueShardWidth:WIDTH,uniqueAssetCount:assets.length,imageCount:imageAssets.length,fontCount:fonts.length,homeCoverCount:covers.length,totalBytes,shards:shardIndex,extras:extraItems,sharedAssets:'shared-assets.json',homeCovers:'home-covers.json',covers:'covers.json',coverCount:coverItems.length,source:'data/rd13/manifest-candidate.json'};
  fs.writeFileSync(path.join(output,'manifest-index.json'),JSON.stringify(index));
  return {outputDir,count:assets.length,images:imageAssets.length,fonts:fonts.length,homeCovers:covers.length,covers:coverItems.length,totalBytes,shards:shardIndex.length,shardCounts:shardIndex.map(x=>x.count)};
}

if(process.argv[1]&&import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href){
  try{console.log(JSON.stringify(buildShardedManifest({outputDir:process.argv[2]||'diagnostics/rd13/manifests'})));}
  catch(error){console.error(error.message);process.exitCode=1;}
}
