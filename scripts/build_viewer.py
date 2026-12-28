"""Export the model as a single phone-safe interactive HTML viewer (no external files)."""
import json, os, sys, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_3d as b

def r3(v):
    return round(float(v), 3)

data = {
    "colors": b.C,
    "boxes": [[r3(x["cx"]), r3(x["cy"]), r3(x["cz"]), r3(x["sx"]), r3(x["sy"]), r3(x["sz"]),
               x["color"], r3(x["rz"]), r3(x["ry"]), x["group"], r3(x.get("rx", 0.0))]
              for x in b.boxes if x["group"] != "chairs"],
    "cyls": [[r3(c["cx"]), r3(c["cz"]), r3(c["r"]), r3(c["y0"]), r3(c["y1"]), c["color"]]
             for c in b.cyls],
    "chair": [[r3(v) if isinstance(v, float) else v for v in part] for part in b.CHAIR],
    "chairs": [[r3(x), r3(y), r3(z), r3(yaw), 1 if len(v) else 0] for x, y, z, yaw, *v in b.chair_positions],
}

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>Church Auditorium 3D — 689 seats, two gallery floors</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#d6e2e8;
    font-family:-apple-system,system-ui,'Segoe UI',Roboto,sans-serif}
  #c{position:fixed;top:0;left:0;right:0;bottom:0;width:100%;height:100%;touch-action:none;display:block}
  #loading{position:fixed;top:45%;left:0;right:0;text-align:center;color:#0a2a6b;font-size:17px;font-weight:700;z-index:5}
  #err{display:none;position:fixed;left:12px;right:12px;top:70px;background:#fff3f3;color:#7a1010;border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.45;z-index:6;box-shadow:0 4px 18px rgba(0,0,0,.2)}
  #fallback{display:none;position:fixed;top:0;left:0;width:100%;height:100%;object-fit:contain;background:#d6e2e8}
  .panel{position:fixed;left:12px;top:12px;background:rgba(255,255,255,.92);border-radius:14px;
    padding:12px 14px;max-width:330px;width:calc(100vw - 48px);box-shadow:0 4px 18px rgba(0,0,0,.18);color:#17323a}
  .panel h1{font-size:17px;margin:0 0 4px}
  .panel p{font-size:13px;line-height:1.45;margin:0;color:#3c5a63}
  .bar{position:fixed;left:0;right:0;bottom:14px;display:flex;gap:8px;justify-content:center;
    flex-wrap:wrap;padding:0 10px}
  button{border:0;border-radius:999px;padding:10px 16px;min-height:44px;font-size:14px;font-weight:600;
    background:rgba(255,255,255,.94);color:#0a5c5b;box-shadow:0 3px 12px rgba(0,0,0,.2);cursor:pointer}
  button.on{background:#0e7c7b;color:#fff}
  .hint{position:fixed;right:12px;top:12px;background:rgba(23,50,58,.75);color:#fff;font-size:12px;
    padding:7px 11px;border-radius:999px}
  @media(max-width:560px){.hint{display:none}.panel p{display:none}}
</style></head><body>
<canvas id="c"></canvas>
<img id="fallback" alt="Church 3D aerial view" src="data:image/png;base64,__FALLBACK__">
<div id="loading">Loading church 3D…</div>
<div id="err"></div>
<div class="panel"><h1>Church Auditorium — 3D</h1>
<p><b>689 congregation seats</b> — 362 on the ground floor in 3 blocks (8/17/8) with 1m walkways and 1.2m rows, plus 156 in the first-floor gallery (media box in front, chairs behind it) and 171 on the replicated second floor, where chairs replace the media box. Red choir seats face the pulpit, band instruments on the other side of the stage.
Hall 25.375m × 21.55m, built to scale from the ground floor plan. Blue block walls, blue pitched roof — tap Walkthrough for a tour of all floors, Music for soft background music, or Cutaway walls to see inside.</p></div>
<div class="hint">Drag to rotate · pinch or scroll to zoom</div>
<div class="bar">
  <button data-v="aerial" class="on">Aerial</button>
  <button data-v="top">Top plan</button>
  <button data-v="interior">Inside</button>
  <button data-v="stage">Stage</button>
  <button data-v="gallery">Gallery</button>
  <button id="cut" class="on">Cutaway walls</button>
  <button id="spin">Auto-rotate</button>
  <button id="tour">▶ Walkthrough</button>
  <button id="music">🎵 Music</button>
</div>
<script>
const DATA = __DATA__;
const canvas = document.getElementById('c');
function showErr(msg){
  const e=document.getElementById('err');
  e.style.display='block';
  e.innerHTML='<b>The 3D view could not start on this phone.</b><br>'+msg+
   '<br><br>On iPhone, open this file in <b>Safari</b> (not the Files/WhatsApp preview): tap Share, then Open in Safari. The picture below is the church aerial view.';
  document.getElementById('fallback').style.display='block';
  document.getElementById('loading').style.display='none';
}
window.addEventListener('error',ev=>{ if(!window.__started) showErr(ev.message||'Script error'); });
let gl=null;
try{
  gl = canvas.getContext('webgl',{antialias:true,failIfMajorPerformanceCaveat:false}) ||
       canvas.getContext('experimental-webgl',{antialias:true}) ||
       canvas.getContext('webgl2',{antialias:true});
}catch(e){ gl=null; }
if(!gl){ showErr('WebGL is blocked or unavailable in this browser/preview.'); throw new Error('no webgl'); }

// ---- build geometry (boxes + cylinders + chairs) into two buffers: rest / upper walls
function pushBox(arr, cx,cy,cz,sx,sy,sz,col,rz,ry,rx=0){
  const hx=sx/2, hy=sy/2, hz=sz/2;
  const quads=[
    [[-hx,-hy,-hz],[-hx,hy,-hz],[-hx,hy,hz],[-hx,-hy,hz]],
    [[hx,-hy,hz],[hx,hy,hz],[hx,hy,-hz],[hx,-hy,-hz]],
    [[-hx,-hy,hz],[hx,-hy,hz],[hx,-hy,-hz],[-hx,-hy,-hz]],
    [[-hx,hy,-hz],[hx,hy,-hz],[hx,hy,hz],[-hx,hy,hz]],
    [[-hx,-hy,hz],[-hx,hy,hz],[hx,hy,hz],[hx,-hy,hz]],
    [[hx,-hy,-hz],[hx,hy,-hz],[-hx,hy,-hz],[-hx,-hy,-hz]]];
  const czr=Math.cos(rz), szr=Math.sin(rz), cyr=Math.cos(ry), syr=Math.sin(ry);
  const cxr=Math.cos(rx), sxr=Math.sin(rx);
  const rot=p=>{ let[x,y,z]=p;
    [y,z]=[y*cxr-z*sxr, y*sxr+z*cxr];
    [x,y]=[x*czr-y*szr, x*szr+y*czr];
    [x,z]=[x*cyr+z*syr, -x*syr+z*cyr];
    return [x+cx, y+cy, z+cz]; };
  for(const q of quads){
    const p=q.map(rot);
    const u=[p[1][0]-p[0][0],p[1][1]-p[0][1],p[1][2]-p[0][2]];
    const v=[p[2][0]-p[1][0],p[2][1]-p[1][1],p[2][2]-p[1][2]];
    let n=[u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]];
    const l=Math.hypot(...n)||1; n=n.map(x=>x/l);
    for(const i of [0,1,2,0,2,3]) arr.push(...p[i], ...n, ...col);
  }
}
function pushCyl(arr,cx,cz,r,y0,y1,col){
  const seg=16;
  for(let i=0;i<seg;i++){
    const a0=2*Math.PI*i/seg, a1=2*Math.PI*(i+1)/seg;
    const P=(a,y)=>[cx+r*Math.cos(a),y,cz+r*Math.sin(a)];
    const q=[P(a0,y0),P(a0,y1),P(a1,y1),P(a1,y0)];
    const n=[Math.cos((a0+a1)/2),0,Math.sin((a0+a1)/2)];
    for(const i2 of [0,1,2,0,2,3]) arr.push(...q[i2],...n,...col);
    const top=[cx,y1,cz];
    for(const p of [top,P(a1,y1),P(a0,y1)]) arr.push(...p,0,1,0,...col);
  }
}
const rest=[], upper=[];
for(const b of DATA.boxes){
  const arr = b[9]==='upper' ? upper : rest;
  pushBox(arr,b[0],b[1],b[2],b[3],b[4],b[5],DATA.colors[b[6]],b[7],b[8],b[10]||0);
}
for(const c of DATA.cyls) pushCyl(rest,c[0],c[1],c[2],c[3],c[4],DATA.colors[c[5]]);
for(const [cx,fy,cz,yaw,red] of DATA.chairs){
  const cs=Math.cos(yaw), sn=Math.sin(yaw);
  for(const [dx,dy,dz,sx,sy,sz,col,rz] of DATA.chair){
    pushBox(rest, cx+dx*cs+dz*sn, fy+dy, cz-dx*sn+dz*cs, sx,sy,sz, DATA.colors[red&&col==='teal'?'red':col], rz*cs, yaw);
  }
}
function makeBuffer(arr){
  const buf=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buf);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.STATIC_DRAW);
  return {buf, count:arr.length/9};
}
const bufRest=makeBuffer(rest), bufUpper=makeBuffer(upper);

// ---- shaders
function shader(type,src){ const s=gl.createShader(type); gl.shaderSource(s,src); gl.compileShader(s); return s; }
const prog=gl.createProgram();
gl.attachShader(prog,shader(gl.VERTEX_SHADER,`
  attribute vec3 aPos; attribute vec3 aNor; attribute vec3 aCol;
  uniform mat4 uMVP; varying vec3 vNor; varying vec3 vCol;
  void main(){ gl_Position=uMVP*vec4(aPos,1.0); vNor=aNor; vCol=aCol; }`));
gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,`
  precision mediump float; varying vec3 vNor; varying vec3 vCol;
  void main(){ vec3 L=normalize(vec3(-0.45,0.85,0.35));
    float d=max(dot(normalize(vNor),L),0.0);
    gl_FragColor=vec4(vCol*(0.55+0.5*d),1.0); }`));
gl.linkProgram(prog); gl.useProgram(prog);
const aPos=gl.getAttribLocation(prog,'aPos'), aNor=gl.getAttribLocation(prog,'aNor'),
      aCol=gl.getAttribLocation(prog,'aCol'), uMVP=gl.getUniformLocation(prog,'uMVP');
gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);

// ---- matrices
function persp(fov,asp,n,f){ const t=1/Math.tan(fov/2);
  return [t/asp,0,0,0, 0,t,0,0, 0,0,(f+n)/(n-f),-1, 0,0,2*f*n/(n-f),0]; }
function mul(a,b){ const o=new Array(16).fill(0);
  for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];
  return o; }
function lookAt(e,t){
  let z=[e[0]-t[0],e[1]-t[1],e[2]-t[2]]; const zl=Math.hypot(...z); z=z.map(v=>v/zl);
  let x=[z[2],0,-z[0]]; // cross(up, z) for up=[0,1,0], sign checked against still renders
  const xl=Math.hypot(...x)||1; x=x.map(v=>v/xl);
  const y=[z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]];
  return [x[0],y[0],z[0],0, x[1],y[1],z[1],0, x[2],y[2],z[2],0,
          -(x[0]*e[0]+x[1]*e[1]+x[2]*e[2]), -(y[0]*e[0]+y[1]*e[1]+y[2]*e[2]),
          -(z[0]*e[0]+z[1]*e[1]+z[2]*e[2]), 1];
}

// ---- camera state + presets
let cam={az:0.79, el:0.56, dist:47, target:[8,0,10.8]};
let cutaway=true, spin=false, tour=false, tourT0=0;
const VIEWS={
  aerial:  {az:0.79, el:0.56, dist:68, target:[8,1.5,10.8], cut:true},
  top:     {az:0.79, el:1.45, dist:68, target:[8,0,10.8], cut:true},
  interior:{az:1.73, el:0.08, dist:27, target:[-2,1.4,11.8], cut:false},
  stage:   {az:0.99, el:0.07, dist:16.5, target:[1,1.7,10], cut:false},
  gallery: {az:1.73, el:0.16, dist:19, target:[-2,2.2,10.8], cut:false},
};
function setView(name){
  const v=VIEWS[name]; cam={az:v.az,el:v.el,dist:v.dist,target:[...v.target]};
  cutaway=v.cut; document.getElementById('cut').classList.toggle('on',cutaway);
  document.querySelectorAll('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===name));
}
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>setView(b.dataset.v));
document.getElementById('cut').onclick=e=>{cutaway=!cutaway;e.target.classList.toggle('on',cutaway);};
document.getElementById('spin').onclick=e=>{spin=!spin;e.target.classList.toggle('on',spin);};
// walkthrough: camera tour through ground, first and second floors
const TOUR=[
 {az:0.79,el:0.35,dist:58,target:[8,3,10.8],cut:false},   // blue exterior
 {az:1.73,el:0.06,dist:27,target:[-2,1.6,11],cut:false},  // ground floor
 {az:0.99,el:0.07,dist:16.5,target:[1,1.7,10],cut:false}, // stage
 {az:1.73,el:0.16,dist:19,target:[-2,2.2,10.8],cut:false},// first floor gallery + media
 {az:1.95,el:0.22,dist:20,target:[0,4.5,10.8],cut:false}, // side galleries
 {az:1.73,el:0.18,dist:19,target:[-2,6.0,10.8],cut:false},// second floor
 {az:0.79,el:0.56,dist:68,target:[8,1.5,10.8],cut:true},  // aerial cutaway
];
const TOUR_SEG=4200;
document.getElementById('tour').onclick=e=>{
  tour=!tour; tourT0=performance.now();
  e.target.classList.toggle('on',tour);
  e.target.textContent=tour?'■ Stop walkthrough':'▶ Walkthrough';
};
function tourStep(now){
  const total=TOUR_SEG*(TOUR.length-1);
  let t=(now-tourT0)%(total+2500);
  if(t>total)t=total;
  const seg=Math.min(TOUR.length-2,Math.floor(t/TOUR_SEG));
  let f=(t-seg*TOUR_SEG)/TOUR_SEG; f=f*f*(3-2*f);
  const a=TOUR[seg],b=TOUR[seg+1],L=(x,y)=>x+(y-x)*f;
  cam={az:L(a.az,b.az),el:L(a.el,b.el),dist:L(a.dist,b.dist),
       target:[L(a.target[0],b.target[0]),L(a.target[1],b.target[1]),L(a.target[2],b.target[2])]};
  cutaway=f<0.5?a.cut:b.cut;
  document.getElementById('cut').classList.toggle('on',cutaway);
}


// ---- light background music: soft generated chords + gentle arpeggio
let audioCtx=null, musicOn=false, musicTimer=null, chordIdx=0;
const CHORDS=[[261.63,329.63,392.00],[220.00,261.63,329.63],[174.61,220.00,261.63],[196.00,246.94,293.66]];
function playChord(){
  if(!musicOn||!audioCtx)return;
  const t=audioCtx.currentTime+0.05, chord=CHORDS[chordIdx%CHORDS.length]; chordIdx++;
  const master=audioCtx.createGain(); master.gain.value=0.5; master.connect(audioCtx.destination);
  chord.forEach((f,i)=>{
    const o=audioCtx.createOscillator(), g=audioCtx.createGain();
    o.type='sine'; o.frequency.value=f;
    g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(0.055,t+0.8);
    g.gain.linearRampToValueAtTime(0.0001,t+3.9);
    o.connect(g); g.connect(master); o.start(t); o.stop(t+4.0);
    const o2=audioCtx.createOscillator(), g2=audioCtx.createGain();   // soft piano-like note
    o2.type='triangle'; o2.frequency.value=f*2;
    const t2=t+0.45*i;
    g2.gain.setValueAtTime(0.045,t2); g2.gain.exponentialRampToValueAtTime(0.0001,t2+1.6);
    o2.connect(g2); g2.connect(master); o2.start(t2); o2.stop(t2+1.7);
  });
}
document.getElementById('music').onclick=e=>{
  musicOn=!musicOn;
  e.target.classList.toggle('on',musicOn);
  e.target.textContent=musicOn?'🎵 Music on':'🎵 Music';
  if(musicOn){
    if(!audioCtx)audioCtx=new (window.AudioContext||window.webkitAudioContext)();
    audioCtx.resume(); playChord();
    musicTimer=setInterval(playChord,4000);
  }else{
    clearInterval(musicTimer);
    if(audioCtx)audioCtx.suspend();
  }
};

// ---- touch / mouse controls
const pointers=new Map(); let pinchDist=0;
canvas.addEventListener('pointerdown',e=>{if(tour)document.getElementById('tour').click();canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,[e.clientX,e.clientY]);});
canvas.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId))return;
  const prev=pointers.get(e.pointerId);
  pointers.set(e.pointerId,[e.clientX,e.clientY]);
  if(pointers.size===1){
    cam.az-=(e.clientX-prev[0])*0.005;
    cam.el=Math.min(1.5,Math.max(0.03,cam.el+(e.clientY-prev[1])*0.005));
  }else if(pointers.size===2){
    const pts=[...pointers.values()];
    const d=Math.hypot(pts[0][0]-pts[1][0],pts[0][1]-pts[1][1]);
    if(pinchDist) cam.dist=Math.min(90,Math.max(6,cam.dist*pinchDist/d));
    pinchDist=d;
  }
});
const endPointer=e=>{pointers.delete(e.pointerId); pinchDist=0;};
canvas.addEventListener('pointerup',endPointer);
canvas.addEventListener('pointercancel',endPointer);
canvas.addEventListener('wheel',e=>{e.preventDefault();
  cam.dist=Math.min(90,Math.max(6,cam.dist*(e.deltaY>0?1.1:0.9)));},{passive:false});

function resize(){
  const dpr=Math.min(1.5,window.devicePixelRatio||1);
  const w=document.documentElement.clientWidth||innerWidth;
  const h=document.documentElement.clientHeight||innerHeight;
  canvas.width=Math.round(w*dpr); canvas.height=Math.round(h*dpr);
  gl.viewport(0,0,canvas.width,canvas.height);
}
addEventListener('resize',resize); resize();

function drawBuf(b){
  gl.bindBuffer(gl.ARRAY_BUFFER,b.buf);
  const stride=36;
  gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos,3,gl.FLOAT,false,stride,0);
  gl.enableVertexAttribArray(aNor); gl.vertexAttribPointer(aNor,3,gl.FLOAT,false,stride,12);
  gl.enableVertexAttribArray(aCol); gl.vertexAttribPointer(aCol,3,gl.FLOAT,false,stride,24);
  gl.drawArrays(gl.TRIANGLES,0,b.count);
}
function frame(){
  if(tour) tourStep(performance.now());
  if(spin) cam.az+=0.0035;
  const eye=[cam.target[0]+cam.dist*Math.sin(cam.az)*Math.cos(cam.el),
             cam.target[1]+cam.dist*Math.sin(cam.el),
             cam.target[2]+cam.dist*Math.cos(cam.az)*Math.cos(cam.el)];
  const mvp=mul(persp(0.75,canvas.width/canvas.height,0.1,220), lookAt(eye,cam.target));
  gl.clearColor(0.84,0.89,0.91,1); gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.uniformMatrix4fv(uMVP,false,mvp);
  drawBuf(bufRest);
  if(!cutaway) drawBuf(bufUpper);
  if(!window.__started){ window.__started=true;
    document.getElementById('loading').style.display='none'; }
  requestAnimationFrame(frame);
}
frame();
</script></body></html>
"""

html = HTML.replace("__DATA__", json.dumps(data, separators=(",", ":")))
_fb = os.path.join(b.OUT, "view-gallery-aerial.png")
html = html.replace("__FALLBACK__", base64.b64encode(open(_fb,"rb").read()).decode() if os.path.exists(_fb) else "")
out = os.path.join(b.OUT, "church-3d-second-floor.html")
with open(out, "w") as f:
    f.write(html)
print(f"viewer {out}: {os.path.getsize(out)/1024:.0f} KB, "
      f"{len(data['boxes'])} building boxes, {len(data['chairs'])} chairs")
assert "http://" not in html and "https://" not in html, "external reference found"
print("no external references - phone-safe offline")
