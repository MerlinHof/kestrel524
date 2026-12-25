const assert = require("node:assert/strict");
const test = require("node:test");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname, "../../docs/ground-station/sw.js"), "utf8");

function harness({failInstall=false, missing=false}={}) {
  const handlers = {}, fetched = [], deleted = [], installed = [];
  let claims = 0, skipped = 0;
  const scope = "https://example.test/workspace/ground/";
  const cache = {
    addAll: async requests => {
      if (failInstall) throw Error("offline");
      installed.push(...requests);
    },
    match: async href => missing ? undefined : "cached:"+href
  };
  vm.runInNewContext(source, {
    URL, Request,
    self: {
      registration: {scope},
      addEventListener: (type, f) => handlers[type]=f,
      clients: {claim: async()=>{claims++}},
      skipWaiting: async()=>{skipped++}
    },
    caches: {
      keys: async()=>["other-app", "kestrel-ground-v3", "kestrel-ground-v4"],
      open: async name=>{assert.equal(name,"kestrel-ground-v4");return cache},
      delete: async name=>{deleted.push(name);return true}
    },
    fetch: async request=>{fetched.push(request);return "network"}
  });
  const lifecycle = name => {
    let promise;handlers[name]({waitUntil:p=>{promise=p}});
    return promise;
  };
  const load=(href,method="GET")=>{
    let response;handlers.fetch({request:{url:new URL(href,scope).href,method},respondWith:p=>{response=p}});
    return response;
  };
  return {scope,installed,deleted,fetched,lifecycle,load,claims:()=>claims,skipped:()=>skipped};
}
test("install downloads the complete shell and waits for old clients",async()=>{
  const h=harness();await h.lifecycle("install");
  assert.equal(h.installed.length,6);
  assert.ok(h.installed.every(r=>r.url.startsWith(h.scope)&&r.cache==="reload"));
  assert.equal(h.skipped(),0);
  assert.equal(h.claims(),0);
});
test("failed replacement does not trigger old-cache deletion",async()=>{
  const h=harness({failInstall:true});
  await assert.rejects(h.lifecycle("install"),/offline/);
  assert.deepEqual(h.deleted,[]);
  assert.equal(h.skipped(),0);
});
test("activation removes only earlier ground station releases",async()=>{
  const h=harness();await h.lifecycle("activate");
  assert.deepEqual(h.deleted,["kestrel-ground-v3"]);
  assert.equal(h.claims(),1);
});
test("offline assets use the current complete shell, never other caches",async()=>{
  const h=harness();
  assert.equal(await h.load("./"),"cached:"+h.scope);
  assert.equal(await h.load("model.js?v=4"),"cached:"+h.scope+"model.js");
  assert.deepEqual(h.fetched,[]);
});
test("API, non-GET and unrelated requests bypass the shell",()=>{
  const h=harness();
  for (const [url,method] of [["api/status"],["api/config","POST"],["../other/index.html"],["https://else.test/index.html"],["index.html","POST"]]) {
    assert.equal(h.load(url,method),undefined);
  }
  assert.deepEqual(h.fetched,[]);
});
test("a missing cached asset falls back to network rather than fabricated data",async()=>{
  const h=harness({missing:true});
  assert.equal(await h.load("app.js"),"network");
  assert.equal(h.fetched.length,1);
});
