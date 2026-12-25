const assert=require("node:assert/strict");const test=require("node:test");
const K=require("../../docs/ground-station/model.js");
test("default profile has no configured pins",()=>{const p=K.profile({});for(const [k] of K.pinFields)assert.equal(p[k],-1)});
test("reject duplicate and incomplete bus assignments",()=>{assert.throws(()=>K.profile({servo_left:25,servo_right:25}));assert.throws(()=>K.profile({i2c_sda:21}));assert.equal(K.profile({i2c_sda:21,i2c_scl:22}).i2c_scl,22)});
test("invalid calibration/profile rejected",()=>{assert.throws(()=>K.profile({shunt_ohms:0}));assert.throws(()=>K.profile({left_center_us:2500}));assert.throws(()=>K.profile({gps_rx:NaN}))});
test("routes survive JSON export/import and invalid coordinates rejected",()=>{const plan=K.plan({name:"Example",points:[{lat:47,lon:12,alt:10},{lat:48,lon:13,alt:20}]});assert.deepEqual(K.plan(JSON.parse(JSON.stringify(plan))),plan);assert.throws(()=>K.plan({points:[{lat:100,lon:12}]}));assert.throws(()=>K.waypoint({lat:null,lon:12}))});
test("archives retain missing values and dedupe sessions",()=>{const a=K.samples({samples:[{session:"a",t:0,voltage:null},{session:"a",t:1,voltage:3.9}]});assert.equal(a[0].voltage,null);assert.equal(K.mergeSamples(a,a).length,2);assert.throws(()=>K.samples([{session:"a",t:-1}]))});

test("R01 profiles migrate and receiver pin cannot collide",()=>{const p=K.profile({servo_left:25});assert.equal(p.receiver_rx,-1);assert.throws(()=>K.profile({servo_left:25,receiver_rx:25}));assert.throws(()=>K.profile({imu_address:64,ina_address:64}));});
test("diagnostic archive retains receiver and sensor status without inventing fields",()=>{const old=K.samples([{session:"old",t:0}])[0];assert.equal(old.receiver,"Not recorded");assert.equal(old.imu_identity,null);const sample=K.samples([{session:"new",t:1,receiver:"Serial stream present",receiver_frames:12,imu:"MPU-9250 identity detected",imu_identity:113}])[0];assert.equal(sample.receiver_frames,12);assert.equal(sample.imu_identity,113);});
test("portable versioned archive round trips and accepts old exports",()=>{
 const a=K.samples([{session:"unit-a",t:7,voltage:3.9},{session:"unit-b",t:7,voltage:null}]);
 assert.deepEqual(K.samples(K.archive(a)),a);
 assert.deepEqual(K.samples({samples:a}),a);
 assert.throws(()=>K.samples({schema:2,samples:a}));
 assert.throws(()=>K.samples([null]));
 assert.throws(()=>K.samples([{session:"",t:0}]));
});
test("merged recordings stay separate, deduplicated and chronological within each session",()=>{
 const a=K.samples([{session:"a",t:20},{session:"b",t:7},{session:"a",t:5}]);
 const b=K.samples([{session:"b",t:7,voltage:3},{session:"a",t:10}]);
 const merged=K.mergeSamples(a,b);
 assert.deepEqual(K.sessionSamples(merged,"a").map(x=>x.t),[5,10,20]);
 assert.equal(K.sessionSamples(merged,"b").length,1);
 assert.equal(K.sessionSamples(merged,"b")[0].voltage,3);
 assert.deepEqual(K.sessionSummaries(merged),[{session:"a",count:3,start:5,end:20},{session:"b",count:1,start:7,end:7}]);
});
