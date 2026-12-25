"use strict";
const $=id=>document.getElementById(id), K=Kestrel;
const DEVICE=location.hostname==="192.168.4.1", KEY="kestrel.ground.v1.";
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(KEY+k))??d}catch{return d}};
let history;try{history=K.mergeSamples([],K.samples(read("history",[])))}catch{history=[]}
let selectedSession=null, profile=read("profile",K.defaults), route=read("route",{name:"",points:[]}), live=null, online=false;
function save(k,v){try{localStorage.setItem(KEY+k,JSON.stringify(v))}catch(e){toast("Browser storage quota reached. Export your archive.");}}
function toast(t){$("toast").textContent=t;$("toast").style.display="block";clearTimeout(toast.timer);toast.timer=setTimeout(()=>$("toast").style.display="none",4000)}
function text(el,v){el.textContent=v}
async function request(path,body){if(!DEVICE)throw Error("Open the ESP32 portal at 192.168.4.1 while connected to its Wi-Fi.");const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),3500);try{const r=await fetch(path,{cache:"no-store",signal:controller.signal,...(body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)})});if(!r.ok)throw Error((await r.text()).slice(0,120)||"Device error");return await r.json()}finally{clearTimeout(timer)}}
function tab(name){for(const b of document.querySelectorAll("nav button"))b.setAttribute("aria-selected",String(b.dataset.tab===name));for(const s of document.querySelectorAll("main section"))s.hidden=s.id!==name;text($("page-title"),({monitor:"Monitor",config:"Configuration",route:"Route"})[name]);text($("subtitle"),({monitor:"Live device health and your archived sessions.",config:"Hardware assignments and ground diagnostics.",route:"Create, import and archive waypoint plans offline."})[name]);if(name==="route")drawRoute();if(name==="monitor")drawChart();}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
function field([key,label,def,min,max],pin=false){const l=document.createElement("label");l.className="field";l.textContent=label;const i=document.createElement("input");i.type="number";i.name=key;i.id="field-"+key;i.min=pin?-1:min;i.max=pin?48:max;i.step=key==="shunt_ohms"?"0.001":"1";i.value=profile[key]??K.defaults[key];l.append(i);return l}
K.pinFields.forEach(f=>$("pin-fields").append(field(f,true)));K.sensorFields.forEach(f=>$("sensor-fields").append(field(f)));K.calFields.forEach(f=>$("cal-fields").append(field(f)));
function setProfile(value){profile=K.profile(value);for(const [k,v] of Object.entries(profile))$("field-"+k).value=v;save("profile",profile)}
$("config-form").onsubmit=async e=>{e.preventDefault();try{setProfile(Object.fromEntries(new FormData(e.target)));if(online){await request("/api/config",profile);text($("config-result"),"Saved to device. Restart it to apply sensor-port settings.")}else text($("config-result"),"Saved locally only. Connect to the device to apply.");toast("Profile saved")}catch(e){toast(e.message)}};
$("load-config").onclick=async()=>{try{setProfile(await request("/api/config"));toast("Device profile loaded")}catch(e){toast(e.message)}};
$("scan").onclick=async()=>{try{const r=await request("/api/i2c");text($("scan-result"),r.addresses.length?r.addresses.map(n=>"0x"+n.toString(16)).join(", "):"No responding devices")}catch(e){text($("scan-result"),e.message)}};
function download(name,obj){const b=new Blob([JSON.stringify(obj,null,2)],{type:"application/json"}),u=URL.createObjectURL(b),a=document.createElement("a");a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
function pick(accept,callback){const f=$("file");f.accept=accept;f.value="";f.onchange=async()=>{if(!f.files[0])return;try{if(f.files[0].size>5000000)throw Error("File is too large.");await callback(await f.files[0].text(),f.files[0].name)}catch(e){toast(e.message)}};f.click()}
$("export-config").onclick=()=>download("kestrel-profile.json",profile);$("import-config").onclick=()=>pick(".json",s=>{setProfile(JSON.parse(s));toast("Profile imported")});
function fmt(v,d=2){return Number.isFinite(v)?v.toFixed(d):"—"}
function cards(){const values=[["Connection",online?"Live":"Offline"],["Voltage",live?fmt(live.voltage)+" V":"—"],["Current",live?fmt(live.current,3)+" A":"—"],["Power",live?fmt(live.power)+" W":"—"],["Device uptime",live?Math.floor(live.t)+" s":"—"],["Free heap",live?fmt(live.heap/1024,0)+" KB":"—"],["Receiver serial",live?live.receiver:"—"],["IMU identity",live?live.imu:"—"]];$("metrics").replaceChildren(...values.map(([k,v])=>{const box=document.createElement("div");box.className="panel";const l=document.createElement("div");l.className="eyebrow";text(l,k);const m=document.createElement("div");m.className="metric";text(m,v);box.append(l,m);return box}));}
function canvasBase(id){const c=$(id),ctx=c.getContext("2d");ctx.clearRect(0,0,c.width,c.height);ctx.strokeStyle="#263a2e";for(let i=1;i<5;i++){ctx.beginPath();ctx.moveTo(20,i*c.height/5);ctx.lineTo(c.width-20,i*c.height/5);ctx.stroke()}return [c,ctx]}
function selectedRecords(){return K.sessionSamples(history,selectedSession)}
function drawChart(){
  const [c,ctx]=canvasBase("chart"),data=selectedRecords().slice(-300);
  const values=data.filter(x=>Number.isFinite(x.voltage));
  if(!values.length){text($("chart-caption"),"No voltage samples available in this session.");return}
  const v=values.map(x=>x.voltage),lo=Math.min(...v),hi=Math.max(...v),span=Math.max(0.1,hi-lo);
  const start=data[0].t,end=data.at(-1).t,duration=Math.max(1,end-start);
  ctx.strokeStyle="#c3ef9b";ctx.fillStyle="#c3ef9b";ctx.lineWidth=2;ctx.beginPath();
  let prev=null;
  for(const sample of data){
    if(!Number.isFinite(sample.voltage)){prev=null;continue}
    const x=20+(sample.t-start)*(c.width-40)/duration,y=c.height-20-(sample.voltage-lo)*(c.height-40)/span;
    if(prev!==null&&sample.t-prev<=30)ctx.lineTo(x,y);else ctx.moveTo(x,y);
    ctx.rect(x-1,y-1,2,2);ctx.moveTo(x,y);prev=sample.t;
  }
  ctx.stroke();
  text($("chart-caption"),"Voltage · "+fmt(lo)+"–"+fmt(hi)+" V · "+values.length+" measured samples · "+(end-start)+" s");
}
function renderHistory(){
  const groups=K.sessionSummaries(history),select=$("session-select");
  if(!groups.some(x=>x.session===selectedSession))selectedSession=live?.session??groups.at(-1)?.session??null;
  if(!groups.some(x=>x.session===selectedSession))selectedSession=groups.at(-1)?.session??null;
  const opts=groups.map(g=>{const o=document.createElement("option");o.value=g.session;text(o,g.session+" · "+g.count+" samples · "+(g.end-g.start)+" s");return o});
  if(!opts.length){const o=document.createElement("option");o.value="";text(o,"No recordings");opts.push(o)}
  select.replaceChildren(...opts);select.value=selectedSession??"";select.disabled=!groups.length;
  const data=selectedRecords();
  text($("count"),history.length+" samples · "+groups.length+" sessions");
  const rows=data.slice(-30).reverse().map(x=>{const tr=document.createElement("tr");for(const v of [x.session.slice(0,10),x.t,fmt(x.voltage),fmt(x.current,3),fmt(x.power),x.status,x.receiver,x.imu]){const td=document.createElement("td");text(td,v);tr.append(td)}return tr});
  $("history-rows").replaceChildren(...rows);drawChart();
}
$("session-select").onchange=()=>{selectedSession=$("session-select").value;renderHistory()};
function addSamples(s){history=K.mergeSamples(history,K.samples(s));save("history",history);renderHistory()}
async function poll(){try{const s=await request("/api/status");live=K.samples([s])[0];online=true;const prior=K.sessionSamples(history,live.session).at(-1);if(!prior||prior.t!==live.t)addSamples([live]);}catch{online=false;live=null}const el=$("connection");el.classList.toggle("connected",online);text(el.querySelector("span"),online?"Device connected":"Offline");$("offline-note").hidden=online;for(const id of ["load-config","scan","refresh-history"])$(id).disabled=!online;cards();const health=$("controller-status");if(health){text(health,live?"Receiver: "+live.receiver+" · "+(live.receiver_frames??0)+" valid frames · "+(live.receiver_errors??0)+" invalid frames. IMU: "+live.imu+".":"No current device connection.");}}
$("refresh-history").onclick=async()=>{try{const r=await request("/api/history");addSamples(r.samples);text($("history-status"),"Device archive synchronized at "+new Date().toLocaleTimeString())}catch(e){toast(e.message)}};$("export-history").onclick=()=>download("kestrel-history.json",K.archive(history));$("import-history").onclick=()=>pick(".json",s=>{addSamples(JSON.parse(s));toast("Archive imported")});
function setRoute(r){route=K.plan(r);$("route-name").value=route.name;save("route",route);renderRoute()}
function renderRoute(){const rows=route.points.map((p,i)=>{const tr=document.createElement("tr");const n=document.createElement("td");text(n,i+1);tr.append(n);for(const k of ["lat","lon","alt"]){const td=document.createElement("td"),input=document.createElement("input");input.type="number";input.step="any";input.value=p[k];input.setAttribute("aria-label",k+" waypoint "+(i+1));input.onchange=()=>{try{route.points[i]=K.waypoint({...p,[k]:input.value});save("route",route);drawRoute()}catch(e){input.value=p[k];toast(e.message)}};td.append(input);tr.append(td)}const td=document.createElement("td"),b=document.createElement("button");text(b,"Remove");b.onclick=()=>{route.points.splice(i,1);setRoute(route)};td.append(b);tr.append(td);return tr});$("route-rows").replaceChildren(...rows);drawRoute()}
function drawRoute(){const [c,ctx]=canvasBase("route-map");if(!route.points.length)return;const x=route.points.map(p=>p.lon),y=route.points.map(p=>p.lat),xmin=Math.min(...x),ymin=Math.min(...y),xr=Math.max(0.00001,Math.max(...x)-xmin),yr=Math.max(0.00001,Math.max(...y)-ymin);ctx.strokeStyle="#c3ef9b";ctx.fillStyle="#c3ef9b";ctx.lineWidth=2;ctx.beginPath();const pts=route.points.map((p,i)=>[35+(p.lon-xmin)/xr*(c.width-70),c.height-35-(p.lat-ymin)/yr*(c.height-70)]);pts.forEach(([a,b],i)=>i?ctx.lineTo(a,b):ctx.moveTo(a,b));ctx.stroke();pts.forEach(([a,b],i)=>{ctx.beginPath();ctx.arc(a,b,5,0,Math.PI*2);ctx.fill();ctx.fillText(String(i+1),a+9,b-8)})}
function parseRoute(s,name){if(/\.json$/i.test(name))return JSON.parse(s);if(/\.csv$/i.test(name)){const rows=s.trim().split(/\r?\n/);return {name,points:rows.filter((r,i)=>i||!/^lat/i.test(r)).map(r=>{const [lat,lon,alt]=r.split(/[;,]/);return{lat,lon,alt}})}}const xml=new DOMParser().parseFromString(s,"application/xml");if(xml.querySelector("parsererror"))throw Error("Invalid XML");if(/\.gpx$/i.test(name)){const points=[...xml.querySelectorAll("wpt,rtept,trkpt")].map(e=>({lat:e.getAttribute("lat"),lon:e.getAttribute("lon"),alt:e.querySelector("ele")?.textContent??0}));return {name,points}}const points=[...xml.querySelectorAll("coordinates")].flatMap(e=>e.textContent.trim().split(/\s+/).map(s=>{const [lon,lat,alt]=s.split(",");return {lat,lon,alt}}));return {name,points}}
$("route-name").onchange=()=>{route.name=$("route-name").value;save("route",route)};$("add-point").onclick=()=>{route.points.push({...route.points.at(-1)??{lat:0,lon:0,alt:0}});setRoute(route)};$("import-route").onclick=()=>pick(".json,.csv,.gpx,.kml",(s,n)=>{setRoute(parseRoute(s,n));toast("Plan imported")});$("export-route").onclick=()=>download("kestrel-route.json",route);$("clear-route").onclick=()=>{if(confirm("Clear this local plan?"))setRoute({name:"",points:[]})};
setRoute(route);renderHistory();cards();poll();setInterval(poll,5000);
if("serviceWorker" in navigator&&window.isSecureContext)navigator.serviceWorker.register("./sw.js").catch(()=>{});
