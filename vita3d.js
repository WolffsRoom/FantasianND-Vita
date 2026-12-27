(() => {
  const TEX = window.VITA_3D_TEX;
  const canvas = document.getElementById('vita3dCanvas');
  if (!TEX || !canvas || typeof THREE === 'undefined') return;

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.88;
  renderer.outputEncoding = THREE.sRGBEncoding;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 2, 0.1, 40);
  camera.position.set(0, 0.02, 3.05);

  // Studio softbox environment map so the 3D silver chrome edge gleams realistically
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x1f1c19);

  function addPanel(w, h, col, pos, rot) {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide })
    );
    m.position.set(pos[0], pos[1], pos[2]);
    m.rotation.set(rot[0], rot[1], rot[2]);
    envScene.add(m);
  }
  addPanel(10, 5, 0xfff8ee, [0, 6, 2], [Math.PI / 2, 0, 0]);
  addPanel(6, 5, 0xe4f1ff, [-7, 2, 3], [0, Math.PI / 2.4, 0]);
  addPanel(6, 5, 0xffebd2, [7, 1.5, 3], [0, -Math.PI / 2.4, 0]);
  addPanel(12, 8, 0x6b5f50, [0, -5, 0], [-Math.PI / 2, 0, 0]);

  const envRT = pmrem.fromScene(envScene, 0.04);
  scene.environment = envRT.texture;
  pmrem.dispose();

  scene.add(new THREE.AmbientLight(0xfff8f0, 0.28));
  const key = new THREE.DirectionalLight(0xfff6ea, 0.82);
  key.position.set(-2.5, 3.5, 4.5);
  scene.add(key);

  const rim = new THREE.DirectionalLight(0xd4ebff, 0.48);
  rim.position.set(3.5, 1.0, 2.2);
  scene.add(rim);

  // Stadium shape matching PSVita_Screen.png silhouette (2.219 : 1)
  function stadiumShape(w, h) {
    const r = h * 0.5;
    const s = Math.max(0.001, w * 0.5 - r);
    const sh = new THREE.Shape();
    sh.absarc(s, 0, r, -Math.PI / 2, Math.PI / 2, false);
    sh.absarc(-s, 0, r, Math.PI / 2, Math.PI * 1.5, false);
    sh.closePath();
    return sh;
  }

  const vita = new THREE.Group();
  scene.add(vita);

  const H = 1.04;
  const W = H * (TEX.aspect || 2.2191);

  const matChrome = new THREE.MeshPhysicalMaterial({
    color: 0xa2a7b0,
    roughness: 0.2,
    metalness: 0.92,
    clearcoat: 0.28,
    clearcoatRoughness: 0.16,
    envMapIntensity: 1.05,
  });

  const matBackBlack = new THREE.MeshPhysicalMaterial({
    color: 0x09090c,
    roughness: 0.18,
    metalness: 0.08,
    clearcoat: 0.75,
    clearcoatRoughness: 0.12,
    envMapIntensity: 0.8,
  });

  // 1. Gleaming 3D metallic silver perimeter edge (slightly inset so it hugs behind the real photo cleanly)
  const rimGeo = new THREE.ExtrudeGeometry(stadiumShape(W * 0.986, H * 0.968), {
    depth: 0.078,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.016,
    bevelSegments: 5,
    curveSegments: 48,
  });
  rimGeo.center();
  const rimMesh = new THREE.Mesh(rimGeo, matChrome);
  rimMesh.position.z = -0.025;
  vita.add(rimMesh);

  // 2. Rounded glossy piano-black rear body behind the silver chrome edge
  const backGeo = new THREE.ExtrudeGeometry(stadiumShape(W * 0.968, H * 0.945), {
    depth: 0.055,
    bevelEnabled: true,
    bevelThickness: 0.036,
    bevelSize: 0.032,
    bevelSegments: 5,
    curveSegments: 48,
  });
  backGeo.center();
  const backMesh = new THREE.Mesh(backGeo, matBackBlack);
  backMesh.position.z = -0.088;
  vita.add(backMesh);

  // 3. Exact photorealistic PSVita_Screen.png front face (cores e pretos fiéis, sem estourar)
  const frontMat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff,
    transparent: true,
    alphaTest: 0.08,
    roughness: 0.24,
    metalness: 0.0,
    clearcoat: 0.32,
    clearcoatRoughness: 0.14,
    envMapIntensity: 0.32,
  });

  const img = new Image();
  img.onload = () => {
    const tex = new THREE.Texture(img);
    tex.encoding = THREE.sRGBEncoding;
    tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    tex.needsUpdate = true;
    frontMat.map = tex;
    frontMat.needsUpdate = true;
  };
  img.src = TEX.png;

  const frontPlane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), frontMat);
  frontPlane.position.z = 0.036;
  vita.add(frontPlane);

  // 4. Crossfading OLED Slideshow (ReleasePost1..5) aligned inside the Vita's screen bezel
  const SLIDES_DATA = window.VITA_SCREEN_SLIDES;
  let slideTextures = [];
  let screenMatA = null;
  let screenMatB = null;
  let slideIdxA = 0;
  let slideIdxB = 1;
  let slidePhase = 'hold'; // 'hold' | 'fade'
  let slidePhaseStart = performance.now();
  const SLIDE_HOLD_MS = 3800;
  const SLIDE_FADE_MS = 1100;

  if (SLIDES_DATA && SLIDES_DATA.slides && SLIDES_DATA.slides.length > 0) {
    const r = SLIDES_DATA.rect;
    const sw = W * r.w;
    const sh = H * r.h;
    const sx = W * r.cx;
    const sy = H * r.cy;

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

    const screenMeshA = new THREE.Mesh(screenGeo, screenMatA);
    screenMeshA.position.set(sx, sy, 0.0372);
    vita.add(screenMeshA);

    const screenMeshB = new THREE.Mesh(screenGeo, screenMatB);
    screenMeshB.position.set(sx, sy, 0.0378);
    vita.add(screenMeshB);
  }

  // Subtle interactive tilt + smooth floating showcase (mantém sempre o ângulo bonito de frente/3-4)
  let hoverX = 0, hoverY = 0;
  let curYaw = 0, curPitch = 0;

  canvas.addEventListener('pointermove', (e) => {
    const r = canvas.getBoundingClientRect();
    hoverX = ((e.clientX - r.left) / r.width - 0.5) * 2;
    hoverY = ((e.clientY - r.top) / r.height - 0.5) * 2;
  });

  canvas.addEventListener('pointerleave', () => {
    hoverX = 0;
    hoverY = 0;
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

    const idleYaw = Math.sin(t * 0.68) * 0.22;    // ±12.5° suave para exibir a borda cromada 3D
    const idlePitch = 0.06 + Math.cos(t * 0.55) * 0.05;

    const goalYaw = idleYaw + hoverX * 0.30;
    const goalPitch = idlePitch + hoverY * 0.18;
    curYaw += (goalYaw - curYaw) * 0.08;
    curPitch += (goalPitch - curPitch) * 0.08;

    vita.rotation.y = curYaw;
    vita.rotation.x = curPitch;

    // Smooth fade-in / fade-out between ReleasePost1..5 on the Vita OLED screen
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
