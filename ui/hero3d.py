"""Interactive 3D agent network rendered with Three.js inside a Streamlit component iframe."""
import json

_TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
html,body{margin:0;height:100%;background:transparent;overflow:hidden;font-family:'Figtree','Segoe UI',system-ui,sans-serif}
#stage{position:relative;width:100%;height:100%;touch-action:pan-y;cursor:crosshair}
canvas{display:block;width:100%;height:100%}
.lbl{position:absolute;left:0;top:0;padding:5px 11px;border-radius:12px;white-space:nowrap;pointer-events:none;
  background:rgba(8,14,36,.62);border:1px solid rgba(130,165,255,.25);color:#dbe7ff;text-align:center;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);transition:border-color .2s,background .2s}
.lbl b{display:block;font-size:12px;font-weight:600}
.lbl small{display:none;font-size:11px;color:#9fb2d8;margin-top:2px}
.lbl.on{border-color:var(--c);background:rgba(10,18,44,.85)}
.lbl.on small{display:block}
.msg{color:#8aa0c8;padding:24px;font-size:13px}
</style></head>
<body><div id="stage"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
const AGENTS=__AGENTS__;
const POS=[[-3.7,.9,.3],[-1.25,-1.1,-.7],[1.3,1.0,.6],[3.75,-.8,-.2]];
const stage=document.getElementById('stage');
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!window.THREE){stage.innerHTML='<div class="msg">3D view could not load. Check your connection.</div>';return;}
let renderer;
try{renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});}
catch(e){stage.innerHTML='<div class="msg">3D view is unavailable on this device.</div>';return;}
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.75));
stage.appendChild(renderer.domElement);

const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(42,1,.1,100);
const net=new THREE.Group(), far=new THREE.Group();
scene.add(far,net);

// soft additive glow sprite
const gc=document.createElement('canvas');gc.width=gc.height=128;
const gx=gc.getContext('2d'),gg=gx.createRadialGradient(64,64,0,64,64,64);
gg.addColorStop(0,'rgba(255,255,255,.9)');gg.addColorStop(.25,'rgba(255,255,255,.3)');gg.addColorStop(1,'rgba(255,255,255,0)');
gx.fillStyle=gg;gx.fillRect(0,0,128,128);
const GLOW=new THREE.CanvasTexture(gc);
function glow(color,size,op){
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOW,color:color,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false}));
  s.scale.set(size,size,1);return s;
}

// agent nodes
const nodes=AGENTS.map(function(a,i){
  const col=new THREE.Color(a.color), g=new THREE.Group();
  g.position.set(POS[i][0],POS[i][1],POS[i][2]);
  const core=new THREE.Mesh(new THREE.IcosahedronGeometry(.5,1),new THREE.MeshBasicMaterial({color:col,wireframe:true,transparent:true,opacity:.85}));
  const inner=new THREE.Mesh(new THREE.SphereGeometry(.24,20,20),new THREE.MeshBasicMaterial({color:col}));
  const ring=new THREE.Mesh(new THREE.TorusGeometry(.78,.012,6,72),new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:.55}));
  ring.rotation.x=Math.PI/2.4;
  g.add(core,inner,ring,glow(col,2.7,.55));
  net.add(g);
  return {g:g,core:core,ring:ring,col:col,s:1};
});

// edges (sequential pipeline + faint cross links); positions refreshed each frame
const EDGES=[[0,1],[1,2],[2,3],[0,2],[1,3]];
const edges=EDGES.map(function(e,k){
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(6),3));
  const line=new THREE.Line(geo,new THREE.LineBasicMaterial({color:0x6f8cff,transparent:true,opacity:k<3?.5:.17}));
  net.add(line);return {a:e[0],b:e[1],geo:geo};
});

// data pulses travelling along the pipeline
const pulses=[0,1.5].map(function(off){
  const s=glow(0xffffff,.55,.95);net.add(s);return {s:s,off:off};
});

// orbiting satellites and distant star field (depth / parallax)
function cloud(n,rMin,rMax,size,color,op){
  const p=new Float32Array(n*3);
  for(let i=0;i<n;i++){
    const r=rMin+Math.random()*(rMax-rMin),u=Math.random()*2-1,t=Math.random()*Math.PI*2,q=Math.sqrt(1-u*u);
    p[i*3]=r*q*Math.cos(t);p[i*3+1]=r*u*.7;p[i*3+2]=r*q*Math.sin(t);
  }
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(p,3));
  return new THREE.Points(geo,new THREE.PointsMaterial({size:size,color:color,transparent:true,opacity:op,depthWrite:false}));
}
const sats=cloud(60,2.6,6.4,.07,0x9fd8ff,.8); net.add(sats);
far.add(cloud(300,9,24,.06,0x7aa2ff,.6));

// labels (HTML overlay, always legible)
const labels=AGENTS.map(function(a){
  const d=document.createElement('div');d.className='lbl';d.style.setProperty('--c',a.color);
  const b=document.createElement('b');b.textContent=a.name;
  const s=document.createElement('small');s.textContent=a.desc;
  d.appendChild(b);d.appendChild(s);stage.appendChild(d);return d;
});

// interaction: pointer parallax + hover
const ray=new THREE.Raycaster(), ndc=new THREE.Vector2();
let tx=0,ty=0,hov=-1;
function onMove(e){
  const r=stage.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;
  tx=x*2-1;ty=y*2-1;
  ndc.set(tx,-ty);ray.setFromCamera(ndc,camera);
  const hit=ray.intersectObjects(nodes.map(function(n){return n.core;}),false)[0];
  hov=hit?nodes.findIndex(function(n){return n.core===hit.object;}):-1;
  labels.forEach(function(l,i){l.classList.toggle('on',i===hov);});
  if(reduce)draw();
}
stage.addEventListener('pointermove',onMove);
stage.addEventListener('pointerleave',function(){tx=ty=0;hov=-1;labels.forEach(function(l){l.classList.remove('on');});});

function resize(){
  const w=stage.clientWidth,h=stage.clientHeight||1,a=w/h;
  renderer.setSize(w,h,false);camera.aspect=a;
  camera.position.set(0,0,a<.9?19:a<1.4?15:a<1.9?12.8:11.2);
  camera.lookAt(0,0,0);camera.updateProjectionMatrix();
}

const clock=new THREE.Clock(), v=new THREE.Vector3(), c3=new THREE.Color();
function draw(){
  const t=clock.getElapsedTime();
  net.rotation.y+=((tx*.5+Math.sin(t*.18)*.18)-net.rotation.y)*.04;
  net.rotation.x+=((ty*.25)-net.rotation.x)*.04;
  far.rotation.y=-net.rotation.y*.4+t*.01;far.rotation.x=-net.rotation.x*.4;
  sats.rotation.y=t*.05;
  nodes.forEach(function(n,i){
    n.g.position.y=POS[i][1]+Math.sin(t*.8+i*1.7)*.14;
    n.core.rotation.y=t*.35+i;n.core.rotation.x=t*.2;n.ring.rotation.z=t*.5+i;
    n.s+=((hov===i?1.28:1)-n.s)*.15;n.g.scale.setScalar(n.s);
  });
  edges.forEach(function(e){
    const p=e.geo.attributes.position.array,A=nodes[e.a].g.position,B=nodes[e.b].g.position;
    p[0]=A.x;p[1]=A.y;p[2]=A.z;p[3]=B.x;p[4]=B.y;p[5]=B.z;e.geo.attributes.position.needsUpdate=true;
  });
  pulses.forEach(function(p){
    const u=((t*.45+p.off)%3+3)%3,k=Math.floor(u),f=u-k,A=nodes[k],B=nodes[k+1];
    p.s.position.lerpVectors(A.g.position,B.g.position,f);
    c3.copy(A.col).lerp(B.col,f);p.s.material.color.copy(c3);
  });
  renderer.render(scene,camera);
  const w=stage.clientWidth,h=stage.clientHeight;
  nodes.forEach(function(n,i){
    n.g.getWorldPosition(v);v.project(camera);
    const x=(v.x*.5+.5)*w,y=(-v.y*.5+.5)*h+40;
    labels[i].style.transform='translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px) translate(-50%,0)';
  });
}

// run only while visible (saves battery / CPU)
let vis=true,raf=0;
function tick(){raf=0;if(!vis||document.hidden)return;draw();raf=requestAnimationFrame(tick);}
function start(){if(!raf&&!reduce)raf=requestAnimationFrame(tick);}
new IntersectionObserver(function(es){vis=es[0].isIntersecting;if(vis)start();}).observe(stage);
document.addEventListener('visibilitychange',function(){if(!document.hidden)start();});
new ResizeObserver(function(){resize();draw();}).observe(stage);
resize();draw();start();
})();
</script></body></html>"""


def hero_html(agents: list) -> str:
    payload = [{k: a[k] for k in ("name", "desc", "color")} for a in agents]
    return _TEMPLATE.replace("__AGENTS__", json.dumps(payload))
