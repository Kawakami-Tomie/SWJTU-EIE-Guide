// Pure numerical examples for the offline reader. x in each function spans [0,1].
function waves(id,p){
 const {PI:pi,cos,sin,exp,log,acos,min,max,floor,abs}=Math;
 const t=2*pi, fmt=(x,n=3)=>+x.toFixed(n);
 const sample=(f,n=960)=>Array.from({length:n+1},(_,i)=>f(i/n));
 function plot(x,y,lo,hi,label,sets,point=null){
  return {x,y,lo,hi,label,lines:sets.map(([name,f])=>[name,typeof f==='function'?sample(f):f]),point};
 }
 switch(id){
 case 'rf-01':return plot('频率比 f / f₀　0.5 → 1.5','幅值比',0,1.1,
  '带宽约 '+fmt(15.91549/p,2)+' kHz',[['串联电阻电压比',x=>1/Math.hypot(1,p*(x+.5-1/(x+.5)))]]);
 case 'rf-02':return plot('时间　0 → 2 个周期','相对电流',0,1.1,
  '导通角 '+fmt(360*acos(p)/pi,1)+'°',[['归一化电流',x=>max(0,cos(t*2*x)-p)/(1-p)]]);
 case 'rf-03':{
  let a=x=>1/(1+exp(-13*(x-.31)));
  return plot('时间　0 → 1 ms','相对幅度',-1.1,1.1,'周期 '+fmt(1000/p,2)+' μs',[['振荡信号',x=>a(x)*sin(t*p*x)],['包络',a]])}
 case 'rf-04':{
  let a=x=>1+p*cos(t*x*2);
  return plot('时间　0 → 2 ms','电压 / V',-2.55,2.55,p>1?'过调 · 幅度因子发生反号':'最小包络 '+fmt(1-p)+' V',[['已调信号',x=>a(x)*cos(t*40*x)],['带符号幅度因子',a]])}
 case 'rf-05':{
  let a=x=>1+.6*cos(t*x*2),last=0;
  const rc=sample(x=>last=max(a(x)*cos(t*40*x),last*exp(-2/2400/p)),2400);
  return plot('时间　0 → 2 ms','电压 / V',0,1.8,'谷底处输出 '+fmt(rc[600])+' V',[['检波输出',rc],['输入包络',a]])}
 case 'rf-06':{
  let r=cos(p*pi/180);
  return plot('时间　0 → 3 个基带周期','归一化幅度',-1.1,1.1,'恢复系数 '+fmt(r),[['参考基带',x=>sin(t*3*x)],['低通输出',x=>r*sin(t*3*x)]])}
 case 'comm-01':return plot('时间　0 → 3 ms（局部）','幅度',-1.1,1.1,16*p+' 个样本 · 间距 '+fmt(1000/p,2)+' Hz',[['采样点连线',sample(x=>cos(t*3*x),48)]]);
 case 'comm-02':return plot('时间　0 → 1 ms','幅度',-1.1,1.1,'上边带 '+fmt(10+p)+' kHz · 下边带 '+fmt(10-p)+' kHz',[['上边带',x=>cos(t*(10+p)*x)],['恢复基带',x=>cos(t*p*x)]]);
 case 'comm-03':return plot('时间　0 → 2 ms','幅度',-1.1,1.1,'瞬时频率 '+(10-p)+' 至 '+(10+p)+' kHz',[['调频信号',x=>cos(t*20*x+p*sin(t*2*x))]]);
 case 'comm-04':{
  const q=2/2**p,s=x=>sin(t*x);
  return plot('时间　0 → 1 个周期','幅度',-1.1,1.1,'步长 '+q,[['原信号',s],['中点重建',x=>-1+q*(min(2**p-1,floor((1+s(x))/q))+.5)]])}
 case 'comm-05':{
  const A=87.5,D=1+log(A),f=u=>(u<=1/A?A*u:1+log(A*u))/D;
  const c=min(127,floor(128*f(abs(p)/4))),z=(c+.5)*D/128;
  const rec=(p<0?-4:4)*(z<=1?z:exp(z-1))/A;
  return plot('归一化绝对值　0 → 1','压缩幅度',0,1.05,'码字 '+(c+(p<0?128:0))+' · 重建 '+fmt(rec,6),[['A 律',f],['线性参考',x=>x]],[abs(p)/4,f(abs(p)/4)])}
 case 'comm-06':{
  let bits='10011010'.slice(0,p),man=[],cmi=[],last=1;
  for(let b of bits){let u=b==='1'?1:-1;man.push(u,-u);if(u>0){cmi.push(last,last);last=-last}else cmi.push(-1,1)}
  const at=v=>x=>v[min(2*p-1,floor(x*2*p))];
  return plot('从左到右为 '+p+' 个比特','上下两轨各为 ±1',-2.6,2.6,'输入 '+bits,[['曼彻斯特（上）',x=>at(man)(x)+1.3],['CMI（下）',x=>at(cmi)(x)-1.3]])}
 case 'comm-07':{
  let sets=[];
  for(let d of [-p,0,p])for(let a of [-1,1])for(let b of [-1,1])for(let c of [-1,1]){
   sets.push(['叠加轨迹',sample(x=>{let z=2*x-d;return b+(b-a)*(Math.tanh(6*(z-.5))-1)/2+(c-b)*(1+Math.tanh(6*(z-1.5)))/2},320)])
  }
  let vs=sets.map(s=>abs(s[1][160]));
  return plot('时间　−1 → 1 个符号','归一化幅度',-1.25,1.25,'中心眼高约 '+fmt(2*min(...vs)),sets)}
 case 'comm-08':{
  const pe=x=>.5*exp(-(10**(x/10)));
  return plot('Eb/N0　−5 → 10 dB','误码率的常用对数',-5,0,'理论误码率 '+pe(p).toPrecision(5),[['log₁₀ Pᵦ',x=>Math.log10(pe(15*x-5))]],[(p+5)/15,Math.log10(pe(p))])}
 default:throw Error(id)
 }
}
if(typeof module!=='undefined')module.exports=waves;
