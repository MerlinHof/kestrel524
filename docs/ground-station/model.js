/* Plain, deterministic validation; shared by browser and Node tests. */
(function(root,factory){const api=factory();if(typeof module!=="undefined")module.exports=api;else root.Kestrel=api;})(globalThis,function(){
"use strict";
const pinFields=[["servo_left","Left elevon"],["servo_right","Right elevon"],["esc","ESC signal"],["gps_rx","GPS RX"],["gps_tx","GPS TX"],["i2c_sda","I²C SDA"],["i2c_scl","I²C SCL"],["receiver_rx","FlySky iBUS diagnostic RX"]];
const sensorFields=[["gps_baud","GPS baud",9600,1200,115200],["imu_address","IMU I²C address (decimal)",104,8,119],["ina_address","INA219 I²C address (decimal)",64,8,119],["shunt_ohms","INA219 shunt (Ω)",0.1,0.001,1]];
const calFields=[["left_center_us","Left neutral (µs)",1500,1000,2000],["right_center_us","Right neutral (µs)",1500,1000,2000],["esc_idle_us","ESC idle (µs)",1000,900,1200]];
const defaults=Object.fromEntries([...pinFields.map(([k])=>[k,-1]),...sensorFields.map(([k,l,v])=>[k,v]),...calFields.map(([k,l,v])=>[k,v])]);
function profile(input){const p={...defaults};let used=new Set();for(const [k,l] of pinFields){const n=Number(input[k]??-1);if(!Number.isInteger(n)||n<-1||n>48)throw Error(l+" must be a GPIO number or −1.");if(n>=0&&used.has(n))throw Error("GPIO "+n+" is assigned more than once.");if(n>=0)used.add(n);p[k]=n;}if((p.i2c_sda<0)!==(p.i2c_scl<0))throw Error("Set both I²C pins or neither.");for(const [k,l,def,lo,hi] of [...sensorFields,...calFields]){const n=Number(input[k]??def);if(!Number.isFinite(n)||n<lo||n>hi||(k!=="shunt_ohms"&&!Number.isInteger(n)))throw Error(l+" is outside the allowed range.");p[k]=n;}if(p.imu_address===p.ina_address)throw Error("Sensor addresses must differ.");return p;}
function waypoint(v){const lat=Number(v.lat),lon=Number(v.lon),alt=Number(v.alt??0);if(v.lat==null||v.lon==null||v.lat===""||v.lon===""||!Number.isFinite(lat)||!Number.isFinite(lon)||!Number.isFinite(alt)||Math.abs(lat)>90||Math.abs(lon)>180)throw Error("Invalid waypoint coordinates.");return {lat,lon,alt};}
function plan(value){const points=Array.isArray(value)?value:value.points;if(!Array.isArray(points)||points.length>1000)throw Error("Expected up to 1000 waypoints.");return {name:String(value.name??"Imported plan").slice(0,100),points:points.map(waypoint)};}
const ARCHIVE_LIMIT=20000;
function samples(value){
  const list=Array.isArray(value)?value:value?.samples;
  if(!Array.isArray(list))throw Error("Expected a sample archive.");
  if(!Array.isArray(value)&&value.schema!=null&&value.schema!==1)throw Error("Unsupported archive version.");
  return list.slice(-ARCHIVE_LIMIT).map(x=>{
    if(!x||typeof x.session!=="string"||!x.session.length||x.session.length>64||!Number.isFinite(x.t)||x.t<0)throw Error("Invalid telemetry sample.");
    const n=k=>Number.isFinite(x[k])?x[k]:null;
    return {session:x.session,t:x.t,voltage:n("voltage"),current:n("current"),power:n("power"),heap:n("heap"),status:String(x.status??"recorded").slice(0,60),receiver:String(x.receiver??"Not recorded").slice(0,60),imu:String(x.imu??"Not recorded").slice(0,60),receiver_frames:n("receiver_frames"),receiver_errors:n("receiver_errors"),receiver_age_ms:n("receiver_age_ms"),imu_identity:n("imu_identity")};
  });
}
function mergeSamples(a,b){
  const sessions=new Map();
  for(const x of [...a,...b]){
    if(!sessions.has(x.session))sessions.set(x.session,new Map());
    sessions.get(x.session).set(x.t,x);
  }
  return [...sessions.values()].flatMap(group=>[...group.values()].sort((a,b)=>a.t-b.t)).slice(-ARCHIVE_LIMIT);
}
function sessionSummaries(records){
  const groups=new Map();
  for(const x of records){
    let g=groups.get(x.session);
    if(!g){g={session:x.session,count:0,start:x.t,end:x.t};groups.set(x.session,g);}
    g.count++;g.start=Math.min(g.start,x.t);g.end=Math.max(g.end,x.t);
  }
  return [...groups.values()];
}
function sessionSamples(records,session){
  return records.filter(x=>x.session===session).sort((a,b)=>a.t-b.t);
}
function archive(records){return {schema:1,samples:samples(records)};}

return {pinFields,sensorFields,calFields,defaults,profile,waypoint,plan,samples,mergeSamples,sessionSummaries,sessionSamples,archive};
});
