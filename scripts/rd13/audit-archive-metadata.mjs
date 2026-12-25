import fs from 'node:fs';

const expected=JSON.parse(fs.readFileSync('data/rd13/manifest-candidate/archive-containers.json','utf8'));
const byId=new Map();
for(const item of expected.zipContainers){const group=byId.get(item.identifier)||{zips:[],direct:[]};group.zips.push(item);byId.set(item.identifier,group)}
for(const item of expected.directFiles){const group=byId.get(item.identifier)||{zips:[],direct:[]};group.direct.push(item);byId.set(item.identifier,group)}
const decode=value=>{try{return decodeURIComponent(String(value||'').replace(/^\/+/,''))}catch{return String(value||'').replace(/^\/+/, '')}};
const crc=value=>{if(value===null||value===undefined||value==='')return null;const n=Number.parseInt(String(value).replace(/^0x/i,''),16);return Number.isNaN(n)?null:n>>>0};
const results=[];
for(let i=0;i<expected.identifiers.length;i++){
  const identifier=expected.identifiers[i];
  const response=await fetch('https://archive.org/metadata/'+encodeURIComponent(identifier),{headers:{'accept':'application/json'}});
  if(!response.ok)throw Error('Archive.org metadata HTTP '+response.status+' per '+identifier);
  const data=await response.json();
  if(!Array.isArray(data.files))throw Error('Metadati Archive.org non validi per '+identifier);
  const files=new Map();
  for(const file of data.files){
    if(!file?.name)continue;
    const key=decode(file.name);
    const previous=files.get(key);
    if(!previous||previous.source!=='original'&&file.source==='original')files.set(key,file);
  }
  const group=byId.get(identifier)||{zips:[],direct:[]};
  for(const item of group.zips){
    const file=files.get(decode(item.path));
    results.push({identifier,path:item.path,kind:'zip',found:!!file,size:file?.size?Number(file.size):null,md5:file?.md5||null,sha1:file?.sha1||null,valid:!!file&&Number(file.size)>0});
  }
  for(const item of group.direct){
    const file=files.get(decode(item.path));
    const actualSize=file?.size===undefined?null:Number(file.size);
    const actualCrc=crc(file?.crc32);
    results.push({identifier,path:item.path,kind:'direct',found:!!file,expectedSize:item.expectedSize,actualSize,expectedCrc32:item.expectedCrc32,actualCrc32:actualCrc,sizeMatches:actualSize===item.expectedSize,crcMatches:actualCrc===null?null:actualCrc===(item.expectedCrc32>>>0),valid:!!file&&actualSize===item.expectedSize&&actualCrc===(item.expectedCrc32>>>0)});
  }
  console.log('Archive.org metadata '+(i+1)+'/'+expected.identifiers.length+': '+identifier);
  await new Promise(resolve=>setTimeout(resolve,250));
}
const zips=results.filter(x=>x.kind==='zip'),direct=results.filter(x=>x.kind==='direct');
const summary={
  metadataRequests:expected.identifiers.length,
  zipFound:zips.filter(x=>x.found).length,zipMissing:zips.filter(x=>!x.found).length,
  directFound:direct.filter(x=>x.found).length,directMissing:direct.filter(x=>!x.found).length,
  directSizeMismatches:direct.filter(x=>x.sizeMatches===false).length,
  directCrcMismatches:direct.filter(x=>x.crcMatches===false).length,
  directCrcUnavailable:direct.filter(x=>x.crcMatches===null).length
};
const report={schemaVersion:1,generatedAt:new Date().toISOString(),source:'https://archive.org/metadata/{identifier}',scope:'metadata only; no media or ZIP bytes downloaded',summary,results};
fs.writeFileSync('rd13-archive-metadata-report.json',JSON.stringify(report,null,2));
console.log(JSON.stringify(summary));
if(summary.zipMissing||summary.directMissing||summary.directSizeMismatches||summary.directCrcMismatches||summary.directCrcUnavailable)process.exitCode=1;
