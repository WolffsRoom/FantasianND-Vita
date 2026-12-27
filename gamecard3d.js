(() => {
  const DATA = window.GAMECARD_3D_DATA;
  const canvas = document.getElementById('gamecard3dCanvas');
  if (!DATA || !canvas || typeof THREE === 'undefined') return;

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.LinearToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputEncoding = THREE.sRGBEncoding;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 30);
  camera.position.set(0, -0.02, 4.75);

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x000000);
  function addPanel(w, h, col, pos, rot) {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide })
    );
    m.position.set(pos[0], pos[1], pos[2]);
    m.rotation.set(rot[0], rot[1], rot[2]);
    envScene.add(m);
  }
  addPanel(12, 2.0, 0xffffff, [0, 6, 1.5], [Math.PI / 2, 0, 0]);
  addPanel(2.8, 7, 0xf0f0f0, [-6.8, 1.0, 2.2], [0, Math.PI / 2.2, 0]);
  addPanel(2.8, 7, 0xf0f0f0, [6.8, 1.0, 2.2], [0, -Math.PI / 2.2, 0]);
  const envRT = pmrem.fromScene(envScene, 0.04);
  scene.environment = envRT.texture;
  pmrem.dispose();

  scene.add(new THREE.AmbientLight(0xffffff, 0.52));
  const key = new THREE.DirectionalLight(0xffffff, 0.85);
  key.position.set(-2.4, 3.2, 4.0);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xffffff, 0.62);
  rim.position.set(3.2, 1.5, 2.4);
  scene.add(rim);
  const backLight = new THREE.DirectionalLight(0xffffff, 0.78);
  backLight.position.set(1.2, 2.0, -4.0);
  scene.add(backLight);

  // Exact PS Vita Game Card physical dimensions: 30 x 22 x 2 mm
  const H = 1.62;
  const W = H * (22 / 30);          // 1.188
  const THICKNESS = H * (2 / 30);   // 0.108 (exact 2mm!)
  const RECESS = THICKNESS * 0.34;  // ~0.68mm INTERNAL recess depth inside the 2mm shell
  const BEVEL = 0.006;

  function makeCardShape() {
    const sh = new THREE.Shape();
    const pts = DATA.contour;
    for (let i = 0; i < pts.length; i += 1) {
      const x = pts[i][0] * W * 0.996;
      const y = pts[i][1] * H * 0.996;
      if (i === 0) sh.moveTo(x, y);
      else sh.lineTo(x, y);
    }
    sh.closePath();
    return sh;
  }

  function makeHole(r) {
    // Remember backGroup is rotated 180° on Y, so hole X is mirrored (-x1..-x0) in front-facing shape space!
    const p = new THREE.Path();
    const x0 = -r.x1 * W;
    const x1 = -r.x0 * W;
    const y0 = r.y0 * H;
    const y1 = r.y1 * H;
    p.moveTo(x0, y0);
    p.lineTo(x1, y0);
    p.lineTo(x1, y1);
    p.lineTo(x0, y1);
    p.closePath();
    return p;
  }

  const cardGroup = new THREE.Group();
  scene.add(cardGroup);

  const bCanvas = document.createElement('canvas');
  bCanvas.width = 96; bCanvas.height = 96;
  const bCtx = bCanvas.getContext('2d');
  const bImg = bCtx.createImageData(96, 96);
  for (let i = 0; i < bImg.data.length; i += 4) {
    const v = 120 + ((Math.random() * 16) | 0);
    bImg.data[i] = v; bImg.data[i + 1] = v; bImg.data[i + 2] = v; bImg.data[i + 3] = 255;
  }
  bCtx.putImageData(bImg, 0, 0);
  const microBump = new THREE.CanvasTexture(bCanvas);
  microBump.wrapS = microBump.wrapT = THREE.RepeatWrapping;
  microBump.repeat.set(6, 8);

  const bodyMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0x282828).convertSRGBToLinear(),
    roughness: 0.68,
    metalness: 0.04,
    bumpMap: microBump,
    bumpScale: 0.0007,
    envMapIntensity: 0.22,
  });

  const innerWallMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0x181818).convertSRGBToLinear(),
    roughness: 0.78,
    metalness: 0.03,
    envMapIntensity: 0.14,
  });

  const goldPinMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0x9e7d22).convertSRGBToLinear(),
    roughness: 0.28,
    metalness: 0.84,
    envMapIntensity: 1.15,
  });

  // 1. Solid front core: spans from z = +THICKNESS/2 inward to z = -THICKNESS/2 + RECESS
  // (This forms the solid floor behind all the internal rear cavities!)
  const frontCoreDepth = THICKNESS - RECESS - BEVEL;
  const frontCoreGeo = new THREE.ExtrudeGeometry(makeCardShape(), {
    depth: frontCoreDepth,
    bevelEnabled: true,
    bevelThickness: BEVEL,
    bevelSize: BEVEL * 0.7,
    bevelSegments: 2,
    curveSegments: 12,
  });
  // Extrude goes from z=0 to z=frontCoreDepth; shift so front bevel sits at +THICKNESS/2
  frontCoreGeo.translate(0, 0, -THICKNESS * 0.5 + RECESS);
  cardGroup.add(new THREE.Mesh(frontCoreGeo, bodyMat));

  // 2. Rear flush shell (exact 2mm outer thickness) with INTERNAL cavities punched out for pins & side grooves!
  const pr = DATA.pinRect || { x0: -0.3463, x1: 0.3583, y0: -0.4733, y1: -0.3119 };
  const lg = DATA.leftGroove || { x0: -0.455, x1: -0.368, y0: -0.495, y1: -0.125 };
  const rg = DATA.rightGroove || { x0: 0.380, x1: 0.460, y0: -0.455, y1: -0.225 };

  const rearShellShape = makeCardShape();
  rearShellShape.holes.push(makeHole(pr));
  rearShellShape.holes.push(makeHole(lg));
  rearShellShape.holes.push(makeHole(rg));

  const rearShellGeo = new THREE.ExtrudeGeometry(rearShellShape, {
    depth: RECESS,
    bevelEnabled: false,
    curveSegments: 12,
  });
  // Spans strictly from z = -THICKNESS/2 (flush back!) to z = -THICKNESS/2 + RECESS (meets front core!)
  rearShellGeo.translate(0, 0, -THICKNESS * 0.5);
  cardGroup.add(new THREE.Mesh(rearShellGeo, bodyMat));

  function makeFaceMat(dataUri, roughnessVal) {
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      transparent: true,
      alphaTest: 0.15,
      roughness: roughnessVal,
      metalness: 0.03,
      envMapIntensity: 0.25,
    });
    const img = new Image();
    img.onload = () => {
      const tex = new THREE.Texture(img);
      tex.encoding = THREE.sRGBEncoding;
      tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
      tex.needsUpdate = true;
      mat.map = tex;
      mat.needsUpdate = true;
    };
    img.src = dataUri;
    return mat;
  }

  // 3. Front face (flush at +THICKNESS/2)
  const frontMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(W, H),
    makeFaceMat(DATA.front, 0.38)
  );
  frontMesh.position.z = THICKNESS * 0.5 + 0.0012;
  cardGroup.add(frontMesh);

  // 4. Back face (flush at -THICKNESS/2, with transparent cutouts over the 3 internal cavities!)
  const backGroup = new THREE.Group();
  backGroup.rotation.y = Math.PI;
  backGroup.position.z = -THICKNESS * 0.5;
  cardGroup.add(backGroup);

  const backMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(W, H),
    makeFaceMat(DATA.back, 0.58)
  );
  backMesh.position.z = 0.0012;
  backGroup.add(backMesh);

  // 5. INTERNAL 3D recessed contact pins & divider fins (STRICTLY INSIDE the 2mm card, z in [-RECESS, 0]!)
  const px0 = pr.x0 * W;
  const px1 = pr.x1 * W;
  const py0 = pr.y0 * H;
  const py1 = pr.y1 * H;
  const pw = px1 - px0;
  const ph = py1 - py0;
  const pcx = (px0 + px1) * 0.5;
  const pcy = (py0 + py1) * 0.5;

  // Dark inner floor inside the recessed pin bay (at z = -RECESS + 0.002)
  const bayFloor = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), innerWallMat);
  bayFloor.position.set(pcx, pcy, -RECESS + 0.0015);
  backGroup.add(bayFloor);

  // 10 metallic gold pins resting on the recessed inner floor (never protruding past the back!)
  const PIN_COUNT = 10;
  const slotW = pw / PIN_COUNT;
  const ribW = slotW * 0.24;
  const pinW = slotW - ribW;
  const pinGeo = new THREE.BoxGeometry(pinW * 0.92, ph * 0.94, 0.005);
  for (let i = 0; i < PIN_COUNT; i += 1) {
    const cx = px0 + (i + 0.5) * slotW;
    const pin = new THREE.Mesh(pinGeo, goldPinMat);
    pin.position.set(cx, pcy, -RECESS + 0.0045);
    backGroup.add(pin);
  }

  // 9 INTERNAL plastic divider ribs between the pins, flush with the 2mm outer back surface (z = 0)!
  const ribGeo = new THREE.BoxGeometry(ribW, ph, RECESS);
  for (let i = 1; i < PIN_COUNT; i += 1) {
    const rx = px0 + i * slotW;
    const rib = new THREE.Mesh(ribGeo, bodyMat);
    rib.position.set(rx, pcy, -RECESS * 0.5);
    backGroup.add(rib);
  }

  // Dark inner floors for the left & right recessed vertical guide grooves
  [lg, rg].forEach((gr) => {
    const gw = (gr.x1 - gr.x0) * W;
    const gh = (gr.y1 - gr.y0) * H;
    const gcx = (gr.x0 + gr.x1) * 0.5 * W;
    const gcy = (gr.y0 + gr.y1) * 0.5 * H;
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(gw, gh), innerWallMat);
    floor.position.set(gcx, gcy, -RECESS + 0.0015);
    backGroup.add(floor);
  });

  // Interactive drag-to-spin + smooth automatic 360° turntable showcase
  let dragging = false;
  let lastX = 0, lastY = 0;
  let autoYaw = 0.35;
  let userYaw = 0;
  let userPitch = 0.08;
  let velYaw = 0;

  canvas.style.cursor = 'grab';
  canvas.addEventListener('pointerdown', (e) => {
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    velYaw = 0;
    canvas.style.cursor = 'grabbing';
    canvas.setPointerCapture?.(e.pointerId);
  });

  canvas.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    userYaw += dx * 0.012;
    userPitch = Math.max(-0.65, Math.min(0.65, userPitch + dy * 0.009));
    velYaw = dx * 0.004;
    lastX = e.clientX;
    lastY = e.clientY;
  });

  const endDrag = () => {
    dragging = false;
    canvas.style.cursor = 'grab';
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  function resize() {
    const w = canvas.clientWidth || 240;
    const h = canvas.clientHeight || 212;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
  }
  resize();
  window.addEventListener('resize', resize);

  let prev = performance.now();
  function animate(now) {
    const dt = Math.min(0.05, (now - prev) * 0.001);
    prev = now;
    const t = now * 0.001;

    if (!dragging) {
      autoYaw += dt * 0.65;
      userYaw += velYaw;
      velYaw *= 0.94;
      userPitch += (0.08 - userPitch) * 0.03;
    }

    cardGroup.position.y = 0.07 + Math.sin(t * 1.6) * 0.04;
    cardGroup.rotation.y = autoYaw + userYaw;
    cardGroup.rotation.x = userPitch + Math.cos(t * 0.9) * 0.04;

    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
})();
