(()=>{"use strict";
const $=id=>document.getElementById(id);
if(!$("dash-source"))return;
function calculate(x){
 const nums=[x.sessions,x.leads,x.customers,x.spend,x.revenue];
 if(nums.some(n=>!Number.isFinite(n)||n<0||n>1e12)||[x.sessions,x.leads,x.customers].some(n=>!Number.isInteger(n)))return {error:"Introduce cantidades válidas y números enteros para sesiones, leads y clientes."};
 if(x.leads>x.sessions||x.customers>x.leads)return {error:"En este embudo de práctica los clientes no pueden superar los leads, ni los leads las sesiones."};
 const r=x.source===x.target?1:x.rate;
 const fx=Number.isFinite(r)&&r>0&&(x.source===x.target||Boolean(x.date))&&Number.isFinite(x.spend*r)&&Number.isFinite(x.revenue*r);
 const divide=(a,b)=>b>0?a/b:null;
 return {fx,rate:fx?r:null,revenue:fx?x.revenue*r:null,spend:fx?x.spend*r:null,difference:fx?(x.revenue-x.spend)*r:null,roas:divide(x.revenue,x.spend),conversion:divide(x.leads*100,x.sessions),customer:divide(x.customers*100,x.sessions),cpl:fx?divide(x.spend*r,x.leads):null,cac:fx?divide(x.spend*r,x.customers):null};
}
const codes=["USD","CLP","ARS","EUR","BRL","MXN","COP","PEN","UYU","GBP"];
const keys=["sessions","leads","customers","spend","revenue"];
const metricKeys=["revenue","spend","difference","roas","conversion","customer","cpl","cac"];
const number=id=>{const v=$("dash-"+id).value;return v.trim()===""?NaN:Number(v)};
const fmt=(n,d=2)=>Number.isFinite(n)?new Intl.NumberFormat("es-CL",{maximumFractionDigits:d}).format(n):"N/D";
const money=(n,c)=>Number.isFinite(n)?new Intl.NumberFormat("es-CL",{style:"currency",currency:c,currencyDisplay:"code"}).format(n):"N/D";
function read(){return {...Object.fromEntries(keys.map(k=>[k,number(k)])),source:$("dash-source").value,target:$("dash-target").value,rate:number("rate"),date:$("dash-date").value}}
function chart(k,value,denominator,label){$("f-"+k).textContent=label;$("bar-"+k).style.width=(Number.isFinite(value)&&denominator>0?Math.min(100,Math.max(0,value/denominator*100)):0)+"%"}
function update(){
 const x=read(),r=calculate(x),err=$("dash-error");
 const message=r.error||(!r.fx?"Completa un tipo de cambio positivo y su fecha para calcular los valores monetarios convertidos. Los indicadores porcentuales no cambian.":"");
 err.hidden=!message;err.textContent=message;
 for(const k of metricKeys){const n=r[k];$("m-"+k).textContent=k==="roas"?Number.isFinite(n)?fmt(n)+"×":"N/D":k==="conversion"||k==="customer"?Number.isFinite(n)?fmt(n)+" %":"N/D":money(n,x.target)}
 for(const k of ["sessions","leads","customers"])chart(k,r.error?null:x[k],x.sessions,r.error?"N/D":fmt(x[k],0));
 for(const k of ["revenue","spend"])chart(k,r[k],Math.max(r.revenue||0,r.spend||0),money(r[k],x.target));
 const pct=r.conversion;const ring=$("dash-ring-value");if(ring)ring.setAttribute("stroke-dasharray",(Number.isFinite(pct)?Math.max(0,Math.min(100,pct)):0)+" 100");const label=$("dash-ring-label");if(label)label.textContent=Number.isFinite(pct)?fmt(pct)+" %":"N/D";
 $("dash-export").disabled=Boolean(r.error)||!r.fx;
}
function syncFx(){const a=$("dash-source").value,b=$("dash-target").value,same=a===b;for(const id of ["rate","date"]){$("dash-"+id).disabled=same;$("dash-"+id).value=id==="rate"&&same?"1":""}
 $("dash-rate-label").textContent="(1 "+a+" = ? "+b+")";$("dash-fx-help").textContent=same?"Sin conversión: ambas monedas son "+a+".":"Conversión manual de "+a+" a "+b+".";update()}
for(const k of [...keys,"rate","date"])$("dash-"+k).addEventListener("input",update);
for(const k of ["source","target"])$("dash-"+k).addEventListener("change",syncFx);
$("dash-reset").addEventListener("click",()=>{const defaults={sessions:500,leads:25,customers:5,spend:100,revenue:250,source:"USD",target:"USD"};for(const [k,v] of Object.entries(defaults))$("dash-"+k).value=v;syncFx()});
$("dash-export").addEventListener("click",()=>{const x=read(),r=calculate(x);if(r.error||!r.fx||!codes.includes(x.source)||!codes.includes(x.target))return;
 const rows=[["tipo","SIMULACION"],["moneda_original",x.source],["moneda_informe",x.target],["tasa",r.rate],["fecha_tasa",x.source===x.target?"":x.date],...keys.map(k=>[k+"_original",x[k]]),...metricKeys.map(k=>[k+"_informe",r[k]??"N/D"])];
 const csv=rows.map(row=>row.join(",")).join("\r\n");const url=URL.createObjectURL(new Blob(["\uFEFF",csv],{type:"text/csv;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="analytics-desk-simulacion.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
syncFx();
})();
