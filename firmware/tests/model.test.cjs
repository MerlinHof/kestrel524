const assert=require("node:assert/strict");const test=require("node:test");
const K=require("../../docs/ground-station/model.js");
test("default profile has no configured pins",()=>{const p=K.profile({});for(const [k] of K.pinFields)assert.equal(p[k],-1)});
test("reject duplicate and incomplete bus assignments",()=>{assert.throws(()=>K.profile({servo_left:25,servo_right:25}));assert.throws(()=>K.profile({i2c_sda:21}));assert.equal(K.profile({i2c_sda:21,i2c_scl:22}).i2c_scl,22)});
test("invalid calibration/profile rejected",()=>{assert.throws(()=>K.profile({shunt_ohms:0}));assert.throws(()=>K.profile({left_center_us:2500}));assert.throws(()=>K.profile({gps_rx:NaN}))});
test("routes survive JSON export/import and invalid coordinates rejected",()=>{const plan=K.plan({name:"Example",points:[{lat:47,lon:12,alt:10},{lat:48,lon:13,alt:20}]});assert.deepEqual(K.plan(JSON.parse(JSON.stringify(plan))),plan);assert.throws(()=>K.plan({points:[{lat:100,lon:12}]}));assert.throws(()=>K.waypoint({lat:null,lon:12}))});
test("archives retain missing values and dedupe sessions",()=>{const a=K.samples({samples:[{session:"a",t:0,voltage:null},{session:"a",t:1,voltage:3.9}]});assert.equal(a[0].voltage,null);assert.equal(K.mergeSamples(a,a).length,2);assert.throws(()=>K.samples([{session:"a",t:-1}]))});
