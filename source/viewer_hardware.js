// Display geometry only. Do not feed these illustrative meshes into CAD.
const detailParts = {};
const detailColors = {};
function addDetail(name,v,f,color){
  detailParts[name]=[v,f]; detailColors[name]=color;
}
// Display-only paperclip linkage. Keep the original CAD reference gauges and
// their clearance study intact; the preview uses one continuous bent wire.
function paperclipWire(side){
  const a=geom.armBall,b=geom.hornBall;
  const path=[plus(a,[0,-4,0]),a,b,plus(b,[0,4.8,0])];
  // Round the illustrated bends with short quadratic transitions.
  const points=[path[0]];
  for(let i=1;i<path.length-1;i++){
    const p=path[i], before=plus(p,times(unit(minus(path[i-1],p)),.7)),
      after=plus(p,times(unit(minus(path[i+1],p)),.7));
    for(let j=0;j<=6;j++){
      const t=j/6,u=1-t;
      points.push(plus(plus(times(before,u*u),times(p,2*u*t)),times(after,t*t)));
    }
  }
  points.push(path[path.length-1]);
  const normal=unit(cross([0,1,0],minus(b,a))),n=12,v=[],f=[];
  for(let i=0;i<points.length;i++){
    const tangent=unit(minus(points[Math.min(i+1,points.length-1)],points[Math.max(0,i-1)]));
    const across=unit(cross(tangent,normal));
    for(let j=0;j<n;j++){
      const angle=2*Math.PI*j/n;
      const p=plus(points[i],times(plus(times(normal,Math.cos(angle)),times(across,Math.sin(angle))),.45));
      v.push([p[0],side*p[1],p[2]]);
    }
  }
  for(let i=0;i<points.length-1;i++)for(let j=0;j<n;j++){
    const a=i*n+j,b=i*n+(j+1)%n,c=b+n,d=a+n;
    f.push([a,b,c],[a,c,d]);
  }
  for(let j=1;j<n-1;j++)f.push([0,j+1,j],[(points.length-1)*n,(points.length-1)*n+j,(points.length-1)*n+j+1]);
  return [v,side===1?f:f.map(tri=>tri.slice().reverse())];
}
const paperclipMeshes={left_rod:paperclipWire(1),right_rod:paperclipWire(-1)};
const legacyLinkagePart=n=>/^(left|right)_(stud|pin)(?:_section)?$/.test(n);
// Rings have outward winding and are ordered along the positive extrusion axis.
function rings(name, rows, color){
  const n=rows[0].length, v=rows.flat(), f=[];
  for(let k=0;k<rows.length-1;k++)for(let i=0;i<n;i++){
    const a=k*n+i,b=k*n+(i+1)%n,c=b+n,d=a+n;
    f.push([a,b,c],[a,c,d]);
  }
  for(let i=1;i<n-1;i++)f.push([0,i+1,i],[(rows.length-1)*n,(rows.length-1)*n+i,(rows.length-1)*n+i+1]);
  addDetail(name,v,f,color);
}
function barrel(name, profile, y,z,color,n=36){
  rings(name,profile.map(([x,r])=>Array.from({length:n},(_,i)=>{
    const a=2*Math.PI*i/n; return [x,y+r*Math.cos(a),z+r*Math.sin(a)];
  })),color);
}
function block(name,x,y,z,X,Y,Z,color){
  // Axis X; perimeter CCW in YZ.
  rings(name,[x,X].map(a=>[[a,y,z],[a,Y,z],[a,Y,Z],[a,y,Z]]),color);
}
function across(name,y1,y2,x,z,r,color,n=30,bevel=.35){
  rings(name,[[y1,r-bevel],[y1+bevel,r],[y2-bevel,r],[y2,r-bevel]].map(([y,b])=>
    Array.from({length:n},(_,i)=>{const a=2*Math.PI*i/n;return [x+b*Math.sin(a),y,z+b*Math.cos(a)]})),color);
}
function board(name,x,y,z,L,W,color){
  block(name,x,y,z,x+L,y+W,z+1,color);
  block(name+'_chip',x+L*.30,y+W*.28,z+1,x+L*.65,y+W*.68,z+2.6,[38,43,50]);
  for(let i=0;i<5;i++){
    const u=y+W*(.18+i*.16);
    block(name+'_pad_'+i,x+L-2.2,u,z+1,x+L-.5,u+.8,z+1.18,[220,172,78]);
  }
}
for(const [i,x] of [34,56].entries()){
  across('show_pack_cell'+i,-35.5,35.5,x,.75,10.85,[44,111,178]);
  across('show_pack_end'+i,34.8,35.6,x,.45,8.8,[169,188,198]);
  across('show_pack_cap'+i,-35.7,-34.9,x,.45,9.1,[32,65,112]);
}
block('show_pack_band',24,-7,8.7,66,7,10.95,[32,61,97]);
for(let i=0;i<2;i++)across('show_pack_wire'+i,35.15,38.5,35+i*2.35,.8,.67,i?[38,44,52]:[203,65,48],12,.13);
block('show_pack_plug',32.7,38.2,-1.2,40,42.4,2.4,[249,177,49]);
board('show_esc',89,-14,-9,17,28,[34,80,81]);
for(let i=0;i<4;i++)block('show_esc_fet'+i,90+i*3.15,-7,-7.95,92+i*3.15,-2,-6.8,[36,43,54]);
for(let i=0;i<3;i++)across('show_esc_wire'+i,-16.2,-13,92+i*3.6,-7.9,.45,[[221,75,47],[49,55,64],[222,168,62]][i],12,.08);
board('show_receiver',73,10,-10.65,13.4,23.8,[46,107,82]);
block('show_receiver_header',73.3,12,-9.6,76,25,-7.15,[37,45,54]);
for(let i=0;i<6;i++)block('show_receiver_pin'+i,73.6,12.6+i*1.9,-7.13,75.2,13.3+i*1.9,-6.6,[211,167,78]);
board('show_fc',72,-43,-6.9,37,26,[35,61,76]);
board('show_fc_upper',73,-42,-2.0,35,24,[29,111,102]);
for(const [i,x] of [74,105].entries())for(const [j,y] of [-40,-21].entries())
  block('show_fc_post'+i+j,x,y,-6,x+1.5,y+1.5,-1,[175,151,108]);
block('show_fc_usb',105,-33,-.9,110,-26,1.3,[180,190,195]);
block('show_fc_socket',109.9,-32.4,-.54,110.04,-26.6,.89,[21,31,42]);
block('show_camera_board',8,-6.5,-5.5,14,6.5,6.5,[40,103,84]);
barrel('show_camera_body',[[-.7,4.4],[.0,5.1],[4.3,5.1],[4.8,4.4]],0,1,[46,55,68]);
barrel('show_camera_glass',[[-1,3.8],[-.62,4.25],[0,4.3]],0,1,[70,128,154]);
barrel('show_motor_base',[[163.2,8.3],[163.9,9.55],[166.2,9.55],[166.55,9.2]],0,0,[192,195,195]);
barrel('show_motor_bell',[[167.35,8.9],[168.05,9.55],[177.75,9.55],[179.2,7.15],[180.2,3.4]],0,0,[54,71,85]);
barrel('show_motor_ring',[[170,9.53],[170.35,9.63],[172,9.63],[172.25,9.53]],0,0,[229,158,59]);
for(let i=0;i<8;i++){
  const a=i*Math.PI/4;
  barrel('show_motor_copper'+i,[[166.28,.6],[167.32,.62]],7.65*Math.cos(a),7.65*Math.sin(a),[216,126,69],12);
}
barrel('show_motor_shaft',[[180,.78],[184.4,.78]],0,0,[199,207,213],16);
barrel('show_prop_hub',[[182,4.0],[182.65,5.1],[185.6,5.1],[186.5,4.0]],0,0,[65,82,92]);
for(const sign of [-1,1]){
  // Closed loft with swept, tapering, progressively twisted blade sections.
  // Reference-class 4-inch visual, not a manufacturer scan or printable prop.
  const stations=[[3,5,.3,.76],[8,8.4,.6,.61],[17,9.9,1.3,.46],
    [28,8.7,2.1,.33],[39,6.7,3.3,.28],[46,4.5,4.4,.24],[50,2.3,5.1,.20],[51,.5,5.6,.18]];
  rings('show_prop_blade'+sign,stations.map(([r,c,s,p])=>
    Array.from({length:18},(_,i)=>{
      const a=i*Math.PI/9,t=.5*c*Math.cos(a),h=Math.max(.12,.10*c)*Math.sin(a);
      return [184+t*Math.sin(p)+h*Math.cos(p),sign*r,sign*(s-t*Math.cos(p)+h*Math.sin(p))];
    }).reverse()),[66,91,108]);
}
