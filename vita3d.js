(() => {
  const canvas = document.getElementById('vita3dCanvas');
  if (!canvas || typeof THREE === 'undefined' || !THREE.GLTFLoader) return;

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
  const camera = new THREE.PerspectiveCamera(26, 2, 0.1, 40);
  camera.position.set(0, 0.02, 3.05);

  // Pitch-black studio with side & top rim strips ONLY (zero front wash!):
  // keeps front face deep matte black while carving smooth satin highlights along the rounded grips!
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
  addPanel(14, 2.4, 0xffffff, [0, 6.4, 1.4], [Math.PI / 2.1, 0, 0]);
  addPanel(4.2, 8.5, 0xf8f8f8, [-6.8, 0.8, 2.2], [0, Math.PI / 2.2, 0]);
  addPanel(4.2, 8.5, 0xf8f8f8, [6.8, 0.8, 2.2], [0, -Math.PI / 2.2, 0]);
  addPanel(8, 1.6, 0xd8d8d8, [0, -5.2, 2.8], [-Math.PI / 2.5, 0, 0]);

  const envRT = pmrem.fromScene(envScene, 0.035);
  scene.environment = envRT.texture;
  pmrem.dispose();

  scene.add(new THREE.AmbientLight(0xffffff, 0.24));
  const key = new THREE.DirectionalLight(0xffffff, 1.25);
  key.position.set(-3.4, 3.6, 3.6);
  scene.add(key);

  const rim = new THREE.DirectionalLight(0xffffff, 1.05);
  rim.position.set(3.6, 2.4, 2.8);
  scene.add(rim);

  const backRim = new THREE.DirectionalLight(0xffffff, 0.65);
  backRim.position.set(0, 2.5, -4.0);
  scene.add(backRim);

  // Subtle micro-grain plastic texture so surfaces have physical life instead of looking flat
  function createMicroBump() {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 128;
    const ctx = c.getContext('2d');
    const img = ctx.createImageData(128, 128);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 120 + ((Math.random() * 16) | 0);
      img.data[i] = v; img.data[i + 1] = v; img.data[i + 2] = v; img.data[i + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    const t = new THREE.CanvasTexture(c);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(14, 14);
    return t;
  }
  const microBump = createMicroBump();

  const vita = new THREE.Group();
  scene.add(vita);

  // Exact alignment constants for ps_vita_slim.glb (PCH-2000)
  // Raw GLB axes: +X = front, +Y = right (width 0.1825), +Z = up (height 0.0835)
  const SCALE = 12.2;
  const CENTER_X = 0.01031;

  const loader = new THREE.GLTFLoader();
  function onGltfLoaded(gltf) {
    const model = gltf.scene;
    const maxAniso = renderer.capabilities.getMaxAnisotropy();
    let screenObj = null;

    model.traverse((obj) => {
      if (!obj.isMesh || !obj.material) return;
      const srcMat = obj.material;
      if (srcMat.map) srcMat.map.anisotropy = maxAniso;
      if (srcMat.normalMap) srcMat.normalMap.anisotropy = maxAniso;

      // Clean matte/satin PBR materials matching official matte-black PS Vita Slim (no milky clearcoat veil!)
      const phys = new THREE.MeshStandardMaterial({
        name: srcMat.name,
        color: srcMat.color ? srcMat.color.clone() : new THREE.Color(0xffffff),
        map: srcMat.map || null,
        normalMap: srcMat.normalMap || null,
        normalScale: srcMat.normalScale ? srcMat.normalScale.clone() : new THREE.Vector2(1, 1),
        roughnessMap: srcMat.roughnessMap || null,
        metalnessMap: srcMat.metalnessMap || null,
        roughness: 0.45,
        metalness: 0.1,
        side: THREE.DoubleSide,
      });

      if (srcMat.name === 'Screen') {
        screenObj = obj;
        // Deep matte-black front glass bezel with crisp bright SONY & PS VITA logos
        phys.emissiveMap = null;
        phys.emissive = new THREE.Color(0x000000);
        phys.color = new THREE.Color(0xffffff);
        phys.roughness = 0.26;
        phys.metalness = 0.05;
        phys.envMapIntensity = 0.35;
      } else if (srcMat.name === 'PS-Vita_Body') {
        // Smooth matte-satin black shell (no harsh rear specular artifacts, crisp concave D-pad/button wells)
        phys.color = new THREE.Color(0x9a9a9a);
        phys.roughness = 0.54;
        phys.metalness = 0.08;
        phys.normalScale = new THREE.Vector2(0.85, 0.85);
        phys.envMapIntensity = 0.68;
      } else if (srcMat.name === 'See_Through_Buttons') {
        // Smoked-black semi-transparent acrylic D-pad, △○×□ and L/R shoulder buttons
        // FrontSide + depthWrite:false completely eliminates checkered self-sorting artifacts on L/R triggers!
        phys.color = new THREE.Color(0x0a0a0a).convertSRGBToLinear();
        phys.transparent = true;
        phys.opacity = 0.52;
        phys.side = THREE.FrontSide;
        phys.depthWrite = false;
        phys.roughness = 0.14;
        phys.metalness = 0.14;
        phys.envMapIntensity = 1.15;
      } else {
        // Full-contrast crisp white △○×□, PS, Select, Start icons on deep matte-black buttons & sticks
        phys.color = new THREE.Color(0xffffff);
        phys.roughness = 0.38;
        phys.metalness = 0.12;
        phys.bumpMap = microBump;
        phys.bumpScale = 0.0006;
        phys.envMapIntensity = 0.65;
      }

      phys.needsUpdate = true;
      obj.material = phys;
    });

    const inner = new THREE.Group();
    inner.add(model);
    inner.rotation.order = 'YXZ';
    inner.rotation.set(-Math.PI / 2, -Math.PI / 2, 0);

    const holder = new THREE.Group();
    holder.add(inner);
    holder.rotation.z = Math.PI / 2;
    // Natural balanced Z depth (keeps vertex normals smooth without distorting curved bevels)
    holder.scale.set(SCALE, SCALE, SCALE * 1.24);
    holder.updateMatrixWorld(true);

    // Auto-center the model at (0, 0, 0) BEFORE adding to vita (so vita's live rotation never skews Box3!)
    const box = new THREE.Box3().setFromObject(holder);
    const center = box.getCenter(new THREE.Vector3());
    holder.position.sub(center);
    holder.updateMatrixWorld(true);

    // Align the 5" LCD slideshow plane flush & balanced vertically between SONY and PS VITA
    if (screenObj && screenMeshA && screenMeshB) {
      const sBox = new THREE.Box3().setFromObject(screenObj);
      const sCenter = sBox.getCenter(new THREE.Vector3());
      const frontZ = sBox.max.z + 0.0007;
      const lcdY = sCenter.y + 0.00145 * SCALE;
      screenMeshA.position.set(sCenter.x, lcdY, frontZ);
      screenMeshB.position.set(sCenter.x, lcdY, frontZ + 0.0005);
    }

    vita.add(holder);
  }

  if (window.VITA_GLB_B64) {
    const bin = atob(window.VITA_GLB_B64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i += 1) bytes[i] = bin.charCodeAt(i);
    loader.parse(bytes.buffer, '', onGltfLoaded, (err) => console.error('GLB parse error:', err));
  } else {
    loader.load('assets/ps_vita_slim.glb', onGltfLoaded, undefined, (err) => console.error('GLB load error:', err));
  }

  // Crossfading LCD Slideshow (ReleasePost1..5) aligned flush to the PCH-2000 5" screen
  const SLIDES_DATA = window.VITA_SCREEN_SLIDES;
  let slideTextures = [];
  let screenMatA = null;
  let screenMatB = null;
  let screenMeshA = null;
  let screenMeshB = null;
  let slideIdxA = 0;
  let slideIdxB = 1;
  let slidePhase = 'hold';
  let slidePhaseStart = performance.now();
  const SLIDE_HOLD_MS = 3800;
  const SLIDE_FADE_MS = 1100;

  if (SLIDES_DATA && SLIDES_DATA.slides && SLIDES_DATA.slides.length > 0) {
    // Clean 5" LCD proportion (exact 960x544) balanced between SONY & PS VITA logos
    const sw = 0.1095 * SCALE;
    const sh = sw * (544 / 960);
    const sy = 0.00145 * SCALE;
    const sz = (-0.00602 + CENTER_X) * SCALE + 0.0007;

    slideTextures = SLIDES_DATA.slides.map((src) => {
      const t = new THREE.Texture();
      t.encoding = THREE.sRGBEncoding;
      t.anisotropy = renderer.capabilities.getMaxAnisotropy();
      const sImg = new Image();
      sImg.onload = () => {
        t.image = sImg;
        t.needsUpdate = true;
      };
      sImg.src = src;
      return t;
    });

    const screenGeo = new THREE.PlaneGeometry(sw, sh);
    screenMatA = new THREE.MeshBasicMaterial({ map: slideTextures[0], transparent: false });
    screenMatB = new THREE.MeshBasicMaterial({ map: slideTextures[1 % slideTextures.length], transparent: true, opacity: 0 });

    screenMeshA = new THREE.Mesh(screenGeo, screenMatA);
    screenMeshA.position.set(0, sy, sz);
    vita.add(screenMeshA);

    screenMeshB = new THREE.Mesh(screenGeo, screenMatB);
    screenMeshB.position.set(0, sy, sz + 0.0012);
    vita.add(screenMeshB);
  }

  // Interactive 3D tilt + smooth floating showcase (and drag to inspect full 3D model!)
  let hoverX = 0, hoverY = 0;
  let dragYaw = 0, dragPitch = 0;
  let dragging = false, lastX = 0, lastY = 0;
  let curYaw = 0, curPitch = 0;

  canvas.style.cursor = 'grab';
  canvas.addEventListener('pointerdown', (e) => {
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    canvas.style.cursor = 'grabbing';
    canvas.setPointerCapture?.(e.pointerId);
  });

  canvas.addEventListener('pointermove', (e) => {
    const r = canvas.getBoundingClientRect();
    hoverX = ((e.clientX - r.left) / r.width - 0.5) * 2;
    hoverY = ((e.clientY - r.top) / r.height - 0.5) * 2;
    if (dragging) {
      dragYaw += (e.clientX - lastX) * 0.008;
      dragPitch = Math.max(-0.65, Math.min(0.65, dragPitch + (e.clientY - lastY) * 0.006));
      lastX = e.clientX;
      lastY = e.clientY;
    }
  });

  const endDrag = () => {
    dragging = false;
    canvas.style.cursor = 'grab';
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);
  canvas.addEventListener('pointerleave', () => {
    hoverX = 0;
    hoverY = 0;
    if (!dragging) {
      dragYaw *= 0.85;
      dragPitch *= 0.85;
    }
  });

  function resize() {
    const w = canvas.clientWidth || 720;
    const h = canvas.clientHeight || 360;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
  }
  resize();
  window.addEventListener('resize', resize);

  function animate(now) {
    const t = now * 0.001;
    vita.position.y = Math.sin(t * 1.4) * 0.04;

    if (!dragging) {
      dragYaw *= 0.965;
      dragPitch *= 0.965;
    }

    const idleYaw = Math.sin(t * 0.68) * 0.24;
    const idlePitch = 0.06 + Math.cos(t * 0.55) * 0.05;

    const goalYaw = idleYaw + hoverX * 0.28 + dragYaw;
    const goalPitch = idlePitch + hoverY * 0.16 + dragPitch;
    curYaw += (goalYaw - curYaw) * 0.08;
    curPitch += (goalPitch - curPitch) * 0.08;

    vita.rotation.y = curYaw;
    vita.rotation.x = curPitch;

    // Smooth fade-in / fade-out between ReleasePost1..5 on the Vita screen
    if (screenMatA && screenMatB && slideTextures.length > 1) {
      const elapsed = now - slidePhaseStart;
      if (slidePhase === 'hold') {
        screenMatB.opacity = 0;
        if (elapsed >= SLIDE_HOLD_MS) {
          slideIdxB = (slideIdxA + 1) % slideTextures.length;
          screenMatB.map = slideTextures[slideIdxB];
          screenMatB.needsUpdate = true;
          slidePhase = 'fade';
          slidePhaseStart = now;
        }
      } else {
        const p = Math.min(1, elapsed / SLIDE_FADE_MS);
        const eased = p * p * (3 - 2 * p);
        screenMatB.opacity = eased;
        if (p >= 1) {
          slideIdxA = slideIdxB;
          screenMatA.map = slideTextures[slideIdxA];
          screenMatA.needsUpdate = true;
          screenMatB.opacity = 0;
          slidePhase = 'hold';
          slidePhaseStart = now;
        }
      }
    }

    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
})();
