// Phase Transducer 高质量 3D 渲染（服务器端 Playwright + Three.js）
// 用法: node server_render.mjs <glb> <out.png> <az_deg> <el_deg> <size>
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SERVE_ROOT = process.env.RENDER_ROOT || '/work/liuyuanjie/render3d';
const [glbArg, outArg, azArg, elArg, sizeArg] = process.argv.slice(2);
if (!glbArg || !outArg) { console.error('usage: node server_render.mjs <glb> <out.png> [az] [el] [size]'); process.exit(2); }
const az = Number(azArg ?? 35), el = Number(elArg ?? 22), size = Number(sizeArg ?? 1600);
const glbAbs = path.resolve(glbArg);
const outAbs = path.resolve(outArg);
const glbRel = path.relative(SERVE_ROOT, glbAbs);
const glbUrl = fs.existsSync(path.join(SERVE_ROOT, path.basename(glbAbs)))
  ? '/' + path.basename(glbAbs) : '/' + glbRel.replace(/^.*?\//, '');

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;overflow:hidden;background:#eef2f7}
canvas{display:block}
</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
</head><body><script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const q = new URLSearchParams(location.search);
const renderer = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const c = document.createElement('canvas'); c.width=16; c.height=256;
const g = c.getContext('2d'); const grd = g.createLinearGradient(0,0,0,256);
grd.addColorStop(0,'#f8fafc'); grd.addColorStop(0.64,'#eef2f7'); grd.addColorStop(1,'#dfe6ee');
g.fillStyle = grd; g.fillRect(0,0,16,256);
const bgTex = new THREE.CanvasTexture(c); bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.85;
const key = new THREE.DirectionalLight(0xffffff, 2.6);
key.position.set(260,420,320); key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.camera.near=10; key.shadow.camera.far=1500;
key.shadow.camera.left=-260; key.shadow.camera.right=260;
key.shadow.camera.top=260; key.shadow.camera.bottom=-260;
key.shadow.bias=-0.0003; key.shadow.radius=4;
scene.add(key);
const fill = new THREE.DirectionalLight(0xdfe9ff, 0.85); fill.position.set(-300,200,200); scene.add(fill);
const rim = new THREE.DirectionalLight(0xbfd7ff, 0.95); rim.position.set(-120,260,-380); scene.add(rim);
const loader = new GLTFLoader();
loader.load(q.get('glb'), (gltf) => {
  const root = gltf.scene;
  const box = new THREE.Box3().setFromObject(root);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const radius = Math.max(size.x,size.y,size.z)*0.5;
  const ground = new THREE.Mesh(new THREE.CircleGeometry(radius*4.2,96),
    new THREE.MeshStandardMaterial({color:0xe9eef5, roughness:0.95, transparent:true, opacity:0.92}));
  ground.rotation.x = -Math.PI/2;
  ground.position.set(center.x, box.min.y - radius*0.01, center.z);
  ground.receiveShadow = true; scene.add(ground);
  root.traverse(o => {
    if (o.isMesh) {
      o.castShadow = true; o.receiveShadow = true;
      if (o.material) {
        if (Array.isArray(o.material)) o.material.forEach(m=>{if(m.transparent) m.depthWrite=false;});
        else if (o.material.transparent) o.material.depthWrite=false;
      }
    }
  });
  scene.add(root);
  const az = Number(q.get('az')||35)*Math.PI/180, el = Number(q.get('el')||22)*Math.PI/180;
  const cam = new THREE.PerspectiveCamera(32, window.innerWidth/window.innerHeight, radius*0.01, radius*100);
  const d = radius*3.6;
  cam.position.set(center.x + d*Math.cos(el)*Math.sin(az), center.y + d*Math.sin(el), center.z + d*Math.cos(el)*Math.cos(az));
  cam.lookAt(center);
  for (let i=0;i<4;i++) renderer.render(scene,cam);
  document.body.dataset.done='1';
}, undefined, (err)=>{ console.error(err); document.body.dataset.done='error'; });
</script></body></html>`;

const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://127.0.0.1');
  if (u.pathname === '/render.html') {
    res.setHeader('Content-Type','text/html'); res.end(HTML); return;
  }
  const fp = path.join(SERVE_ROOT, decodeURIComponent(u.pathname));
  if (!fp.startsWith(SERVE_ROOT)) { res.statusCode=403; res.end(); return; }
  if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {
    const ext = path.extname(fp);
    const mime = ext==='.glb' ? 'model/gltf-binary'
      : ext==='.js' || ext==='.mjs' ? 'text/javascript'
      : ext==='.json' ? 'application/json'
      : ext==='.png' ? 'image/png' : 'application/octet-stream';
    res.setHeader('Content-Type', mime);
    fs.createReadStream(fp).pipe(res); return;
  }
  res.statusCode=404; res.end();
});

await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const browser = await chromium.launch({headless:true,
  executablePath: process.env.CHROME_PATH || '/root/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome',
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--enable-webgl']});
const page = await browser.newPage({viewport:{width:size,height:size}, deviceScaleFactor:1});
const url = `http://127.0.0.1:${port}/render.html?glb=${encodeURIComponent(glbUrl)}&az=${az}&el=${el}`;
page.on('console', m => { if (m.type()==='error') console.error('BROWSER:', m.text()); });
await page.goto(url, {waitUntil:'load', timeout:120000});
await page.waitForFunction(() => document.body.dataset.done === '1' || document.body.dataset.done === 'error', null, {timeout:300000});
const done = await page.evaluate(() => document.body.dataset.done);
if (done !== '1') { console.error('RENDER_FAILED', done); await browser.close(); server.close(); process.exit(1); }
const buf = await page.locator('canvas').screenshot({type:'png', animations:'disabled'});
fs.writeFileSync(outAbs, buf);
console.log('RENDERED', outAbs, buf.length, 'az', az, 'el', el, 'size', size);
await browser.close();
server.close();
