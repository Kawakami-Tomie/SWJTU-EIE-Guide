const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const wave=require('./waves.js');
const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const courses=JSON.parse(html.split('const catalog=')[1].split(';\n// Pure numerical')[0]);
let tested=0,samples=0;
for (const c of courses) c.labs.forEach((l,i)=>{
 const id=c.id+'-'+String(i+1).padStart(2,'0');
 for(let n=0;n<=Math.round((l.max-l.min)/l.step);n++){
  const v=Number((l.min+n*l.step).toFixed(8)),w=wave(id,v);
  assert(w.hi>w.lo&&w.lines.length&&w.label);
  for (const [label,ys] of w.lines)assert(ys.length===(id==='comm-01'?49:id==='comm-07'?321:id==='rf-05'&&label==='检波输出'?2401:961)&&ys.every(y=>Number.isFinite(y)&&y>=w.lo-1e-9&&y<=w.hi+1e-9),id+label);
  if(w.point)assert(w.point[0]>=0&&w.point[0]<=1&&w.point[1]>=w.lo&&w.point[1]<=w.hi);
  samples++;
 }
 tested++;
});
const check=(id,p,txt)=>assert(wave(id,p).label.includes(txt),id);
check('rf-01',10,'1.59');check('rf-02',.5,'120');check('rf-03',20,'50');check('rf-04',.6,'0.4');
assert(wave('rf-05',.8).lines[0][1][600]>wave('rf-05',.08).lines[0][1][600]);
check('rf-06',60,'0.5');check('comm-01',16,'62.5');check('comm-02',1,'11 kHz');check('comm-03',2,'8 至 12');
check('comm-04',3,'0.25');check('comm-05',-2.34,'243');check('comm-05',2.34,'115');check('comm-05',0,'0.000977');
check('comm-06',4,'1001');assert(wave('comm-07',.4).lines.length===24);
check('comm-08',0,'0.18394');
console.log(tested+' labs, '+samples+' slider positions passed');

const byId=new Map(courses.map(c=>[c.id,c]));
assert.equal(byId.size,courses.length);
const samplesDir=path.join(__dirname,'..','courses');
for(const c of courses){
 assert(c.guide.units.length>0);
 assert(c.guide.related.every(k=>byId.has(k)&&k!==c.id));
 for(const [file] of c.guide.files||[]){
  const src=fs.readFileSync(path.join(samplesDir,c.id,file),'utf8').replaceAll('\r\n','\n');
  assert.equal(c.exercises[file],src);
 }
}
console.log(courses.length+' courses, '+courses.reduce((n,c)=>n+c.guide.units.length,0)+' topics, local exercises checked');
