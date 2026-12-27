(() => {
  const DATA = window.FANTASIAN_DIORAMA_3D;
  const canvas = document.getElementById('diorama3dCanvas');
  if (!DATA || !canvas) return;

  const gl = canvas.getContext('webgl', { antialias: true, alpha: false, powerPreference: 'high-performance' });
  if (!gl) return;

  // Decode base64 binary buffers
  function b64ToUint16(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i += 1) bytes[i] = bin.charCodeAt(i);
    return new Uint16Array(bytes.buffer);
  }

  const vq = b64ToUint16(DATA.vertsB64);
  const tris = b64ToUint16(DATA.trisB64);
  const vCount = vq.length / 3;
  const verts = new Float32Array(vq.length);
  const vmin = DATA.vmin;
  const vspan = [
    Math.max(DATA.vmax[0] - vmin[0], 1e-6),
    Math.max(DATA.vmax[1] - vmin[1], 1e-6),
    Math.max(DATA.vmax[2] - vmin[2], 1e-6),
  ];
  for (let i = 0; i < vCount; i += 1) {
    verts[i * 3 + 0] = vmin[0] + (vq[i * 3 + 0] / 65535) * vspan[0];
    verts[i * 3 + 1] = vmin[1] + (vq[i * 3 + 1] / 65535) * vspan[1];
    verts[i * 3 + 2] = vmin[2] + (vq[i * 3 + 2] / 65535) * vspan[2];
  }

  // Shaders: projective texture mapping onto real 3D diorama mesh
  const VS = `
    attribute vec3 aPos;
    uniform mat4 uRenderVP;
    varying vec3 vWorldPos;
    void main() {
      vWorldPos = aPos;
      gl_Position = uRenderVP * vec4(aPos, 1.0);
    }
  `;

  const FS = `
    precision highp float;
    varying vec3 vWorldPos;
    uniform mat4 uCamA_VP;
    uniform mat4 uCamB_VP;
    uniform sampler2D uTexA;
    uniform sampler2D uTexB;
    uniform float uBlend;

    vec4 sampleProj(mat4 vp, sampler2D tex, vec3 wp) {
      vec4 clip = vp * vec4(wp, 1.0);
      if (clip.w <= 0.1) return vec4(0.0);
      vec2 ndc = clip.xy / clip.w;
      vec2 uv = vec2(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5);
      // Soft feather near texture borders
      float ex = smoothstep(0.0, 0.035, uv.x) * smoothstep(0.0, 0.035, 1.0 - uv.x);
      float ey = smoothstep(0.0, 0.035, uv.y) * smoothstep(0.0, 0.035, 1.0 - uv.y);
      float w = ex * ey;
      if (w <= 0.001) return vec4(0.0);
      vec3 col = texture2D(tex, clamp(uv, 0.002, 0.998)).rgb;
      return vec4(col, w);
    }

    void main() {
      vec4 a = sampleProj(uCamA_VP, uTexA, vWorldPos);
      vec4 b = sampleProj(uCamB_VP, uTexB, vWorldPos);
      float wa = a.a * (1.0 - uBlend);
      float wb = b.a * uBlend;
      float wSum = wa + wb;
      vec3 color = vec3(0.74, 0.62, 0.47);
      if (wSum > 0.001) {
        color = (a.rgb * wa + b.rgb * wb) / wSum;
      } else if (a.a > 0.001) {
        color = a.rgb;
      } else if (b.a > 0.001) {
        color = b.rgb;
      }
      gl_FragColor = vec4(color, 1.0);
    }
  `;

  function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      console.error(gl.getShaderInfoLog(s));
    }
    return s;
  }

  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, VS));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  gl.useProgram(prog);

  // Upload 3D diorama mesh
  const vbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
  gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW);

  const ibo = gl.createBuffer();
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, tris, gl.STATIC_DRAW);

  // Build MapProjectionSkybox enclosing sphere (igual ao jogo: preenche qualquer fresta atrás da malha)
  const skyVerts = [];
  const skyTris = [];
  const cx = (vmin[0] + DATA.vmax[0]) * 0.5;
  const cy = (vmin[1] + DATA.vmax[1]) * 0.5;
  const cz = (vmin[2] + DATA.vmax[2]) * 0.5;
  const rad = 165.0;
  const latN = 16, lonN = 24;
  for (let i = 0; i <= latN; i += 1) {
    const th = (i / latN) * Math.PI;
    const st = Math.sin(th), ct = Math.cos(th);
    for (let j = 0; j <= lonN; j += 1) {
      const ph = (j / lonN) * Math.PI * 2;
      skyVerts.push(cx + rad * st * Math.cos(ph), cy + rad * ct, cz + rad * st * Math.sin(ph));
    }
  }
  for (let i = 0; i < latN; i += 1) {
    for (let j = 0; j < lonN; j += 1) {
      const a = i * (lonN + 1) + j;
      const b = a + lonN + 1;
      skyTris.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const skyVbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, skyVbo);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(skyVerts), gl.STATIC_DRAW);
  const skyIbo = gl.createBuffer();
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, skyIbo);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(skyTris), gl.STATIC_DRAW);

  const aPos = gl.getAttribLocation(prog, 'aPos');
  gl.enableVertexAttribArray(aPos);

  const uRenderVP = gl.getUniformLocation(prog, 'uRenderVP');
  const uCamA_VP = gl.getUniformLocation(prog, 'uCamA_VP');
  const uCamB_VP = gl.getUniformLocation(prog, 'uCamB_VP');
  const uTexA = gl.getUniformLocation(prog, 'uTexA');
  const uTexB = gl.getUniformLocation(prog, 'uTexB');
  const uBlend = gl.getUniformLocation(prog, 'uBlend');

  // Math helpers: Unity LH Euler ZXY -> quaternion & 3x3 rotation matrix
  const DEG = Math.PI / 180;

  function eulerZXYToQuat(rxDeg, ryDeg, rzDeg) {
    const hx = rxDeg * DEG * 0.5;
    const hy = ryDeg * DEG * 0.5;
    const hz = rzDeg * DEG * 0.5;
    const cx = Math.cos(hx), sx = Math.sin(hx);
    const cy = Math.cos(hy), sy = Math.sin(hy);
    const cz = Math.cos(hz), sz = Math.sin(hz);
    // q = qy * qx * qz
    return [
      cy * sx * cz + sy * cx * sz,
      sy * cx * cz - cy * sx * sz,
      cy * cx * sz - sy * sx * cz,
      cy * cx * cz + sy * sx * sz,
    ];
  }

  function quatSlerp(a, b, t) {
    let bx = b[0], by = b[1], bz = b[2], bw = b[3];
    let dot = a[0] * bx + a[1] * by + a[2] * bz + a[3] * bw;
    if (dot < 0) {
      dot = -dot;
      bx = -bx; by = -by; bz = -bz; bw = -bw;
    }
    if (dot > 0.9995) {
      const rx = a[0] + (bx - a[0]) * t;
      const ry = a[1] + (by - a[1]) * t;
      const rz = a[2] + (bz - a[2]) * t;
      const rw = a[3] + (bw - a[3]) * t;
      const inv = 1 / Math.hypot(rx, ry, rz, rw);
      return [rx * inv, ry * inv, rz * inv, rw * inv];
    }
    const theta = Math.acos(dot);
    const s = Math.sin(theta);
    const w1 = Math.sin((1 - t) * theta) / s;
    const w2 = Math.sin(t * theta) / s;
    return [
      a[0] * w1 + bx * w2,
      a[1] * w1 + by * w2,
      a[2] * w1 + bz * w2,
      a[3] * w1 + bw * w2,
    ];
  }

  function quatToMat3(q) {
    const [x, y, z, w] = q;
    const xx = x * x, yy = y * y, zz = z * z;
    const xy = x * y, xz = x * z, yz = y * z;
    const wx = w * x, wy = w * y, wz = w * z;
    // Rows of R (local -> world)
    return [
      1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy),
      2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx),
      2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy),
    ];
  }

  // Build WebGL column-major 4x4 View-Projection matrix for Unity LH camera (+Z forward)
  function buildVP(pos, quat, fovDeg, aspect, projOff, near = 1.0, far = 260.0) {
    const R = quatToMat3(quat);
    // Right, Up, Forward columns of R
    const rx = R[0], ry = R[3], rz = R[6];
    const ux = R[1], uy = R[4], uz = R[7];
    const fx = R[2], fy = R[5], fz = R[8];

    const tx = -(rx * pos[0] + ry * pos[1] + rz * pos[2]);
    const ty = -(ux * pos[0] + uy * pos[1] + uz * pos[2]);
    const tz = -(fx * pos[0] + fy * pos[1] + fz * pos[2]);

    const sy = 1.0 / Math.tan((fovDeg * DEG) * 0.5);
    const sx = sy / aspect;
    const ox = projOff[0] / 2048.0;
    const oy = projOff[1] / 1024.0;
    const a = (far + near) / (far - near);
    const b = (-2 * far * near) / (far - near);

    // P * V (column-major)
    // clip.x = sx * cam.x + ox * cam.z
    // clip.y = sy * cam.y + oy * cam.z
    // clip.z = a * cam.z + b
    // clip.w = cam.z
    const m = new Float32Array(16);
    m[0] = sx * rx + ox * fx;
    m[1] = sy * ux + oy * fx;
    m[2] = a * fx;
    m[3] = fx;

    m[4] = sx * ry + ox * fy;
    m[5] = sy * uy + oy * fy;
    m[6] = a * fy;
    m[7] = fy;

    m[8] = sx * rz + ox * fz;
    m[9] = sy * uz + oy * fz;
    m[10] = a * fz;
    m[11] = fz;

    m[12] = sx * tx + ox * tz;
    m[13] = sy * ty + oy * tz;
    m[14] = a * tz + b;
    m[15] = tz;
    return m;
  }

  const CAM_ASPECT = DATA.aspect || (16 / 9);

  // Load camera textures & precompute projection matrices (true 16:9 studio aspect!)
  const cams = DATA.cameras.map((c) => {
    const q = eulerZXYToQuat(c.rot[0], c.rot[1], c.rot[2]);
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([188, 158, 120, 255]));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);

    const img = new Image();
    img.onload = () => {
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    };
    img.src = c.jpg;

    return {
      name: c.name,
      pos: c.pos,
      quat: q,
      fov: c.fov,
      fovScale: c.fovScale || 0.84,
      projOff: c.projOff,
      vp: buildVP(c.pos, q, c.fov, CAM_ASPECT, c.projOff),
      tex,
    };
  });

  // Camera transition state (transições mais suaves e cinematográficas)
  let camA = 0;
  let camB = 1 % cams.length;
  let phase = 'hold'; // 'hold' | 'fly'
  let phaseStart = performance.now();
  const HOLD_MS = 5800;
  const FLY_MS = 3800;

  // Mouse interactive 3D orbit offset
  let mouseTargetX = 0;
  let mouseTargetY = 0;
  let mouseX = 0;
  let mouseY = 0;

  const hero = document.getElementById('hero');
  if (hero) {
    hero.addEventListener('pointermove', (e) => {
      const r = hero.getBoundingClientRect();
      mouseTargetX = ((e.clientX - r.left) / r.width - 0.5) * 2;
      mouseTargetY = ((e.clientY - r.top) / r.height - 0.5) * 2;
    });
    hero.addEventListener('pointerleave', () => {
      mouseTargetX = 0;
      mouseTargetY = 0;
    });
  }

  // Hook into diorama camera dots in footer bar (sem texto de legenda)
  const dots = document.querySelectorAll('.d-dot[data-diorama-idx]');

  function updateCamUI(idx) {
    dots.forEach((d) => d.classList.toggle('is-active', Number(d.dataset.dioramaIdx) === idx));
  }

  function flyToCamera(targetIdx) {
    const t = ((targetIdx % cams.length) + cams.length) % cams.length;
    if (t === camA && phase === 'hold') return;
    if (phase === 'fly') camA = camB;
    camB = t;
    phase = 'fly';
    phaseStart = performance.now();
    updateCamUI(camB);
  }

  dots.forEach((dot) => {
    dot.addEventListener('click', () => {
      flyToCamera(Number(dot.dataset.dioramaIdx));
    });
  });

  updateCamUI(0);

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.floor(canvas.clientWidth * dpr));
    const h = Math.max(1, Math.floor(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
  }

  gl.enable(gl.DEPTH_TEST);
  gl.disable(gl.CULL_FACE);
  gl.clearColor(0.74, 0.62, 0.47, 1.0);

  function smootherstep(x) {
    const c = Math.max(0, Math.min(1, x));
    return c * c * c * (c * (c * 6 - 15) + 10);
  }

  function render(now) {
    resize();
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

    // Advance camera hold / 3D fly transition
    let blend = 0;
    const elapsed = now - phaseStart;
    if (phase === 'hold') {
      blend = 0;
      if (elapsed >= HOLD_MS) {
        camB = (camA + 1) % cams.length;
        phase = 'fly';
        phaseStart = now;
        updateCamUI(camB);
      }
    } else {
      const raw = elapsed / FLY_MS;
      blend = smootherstep(raw);
      if (raw >= 1) {
        camA = camB;
        phase = 'hold';
        phaseStart = now;
        blend = 0;
      }
    }

    // Smooth, tightly clamped mouse parallax (sem distorcer a projeção fotográfica)
    const idleX = Math.sin(now * 0.0004) * 0.18;
    const idleY = Math.cos(now * 0.00033) * 0.14;
    const clampedTargetX = Math.max(-1, Math.min(1, mouseTargetX));
    const clampedTargetY = Math.max(-1, Math.min(1, mouseTargetY));
    mouseX += (clampedTargetX * 0.75 + idleX * 0.25 - mouseX) * 0.055;
    mouseY += (clampedTargetY * 0.75 + idleY * 0.25 - mouseY) * 0.055;

    const A = cams[camA];
    const B = cams[camB];

    // Interpolate 3D camera pose between Cam A and Cam B
    const pos = [
      A.pos[0] + (B.pos[0] - A.pos[0]) * blend,
      A.pos[1] + (B.pos[1] - A.pos[1]) * blend,
      A.pos[2] + (B.pos[2] - A.pos[2]) * blend,
    ];
    const quat = quatSlerp(A.quat, B.quat, blend);
    const fov = A.fov + (B.fov - A.fov) * blend;
    const fovScale = A.fovScale + (B.fovScale - A.fovScale) * blend;
    const projOff = [
      A.projOff[0] + (B.projOff[0] - A.projOff[0]) * blend,
      A.projOff[1] + (B.projOff[1] - A.projOff[1]) * blend,
    ];

    // Deslocamento 3D sutil e limitado ao redor do eixo óptico (sem distorcer paredes)
    const R = quatToMat3(quat);
    const right = [R[0], R[3], R[6]];
    const up = [R[1], R[4], R[7]];

    const shiftRight = mouseX * 0.42;
    const shiftUp = -mouseY * 0.26;

    const livePos = [
      pos[0] + right[0] * shiftRight + up[0] * shiftUp,
      pos[1] + right[1] * shiftRight + up[1] * shiftUp,
      pos[2] + right[2] * shiftRight + up[2] * shiftUp,
    ];

    const qYaw = eulerZXYToQuat(mouseY * 0.4, -mouseX * 0.55, 0);
    const liveQuat = [
      quat[3] * qYaw[0] + quat[0] * qYaw[3] + quat[1] * qYaw[2] - quat[2] * qYaw[1],
      quat[3] * qYaw[1] - quat[0] * qYaw[2] + quat[1] * qYaw[3] + quat[2] * qYaw[0],
      quat[3] * qYaw[2] + quat[0] * qYaw[1] - quat[1] * qYaw[0] + quat[2] * qYaw[3],
      quat[3] * qYaw[3] - quat[0] * qYaw[0] - quat[1] * qYaw[1] - quat[2] * qYaw[2],
    ];

    const screenAspect = canvas.width / Math.max(1, canvas.height);
    // Cover-mode FOV: em telas ultrawide (screenAspect > 16:9), ajusta o FOV vertical
    // para preencher 100% da largura sem nunca mostrar bordas laterais vazias
    const coverFactor = screenAspect > CAM_ASPECT ? (CAM_ASPECT / screenAspect) : 1.0;
    const effectiveFov = fov * fovScale * coverFactor;
    const renderVP = buildVP(livePos, liveQuat, effectiveFov, screenAspect, projOff);

    gl.uniformMatrix4fv(uRenderVP, false, renderVP);
    gl.uniformMatrix4fv(uCamA_VP, false, A.vp);
    gl.uniformMatrix4fv(uCamB_VP, false, B.vp);
    gl.uniform1f(uBlend, blend);

    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, A.tex);
    gl.uniform1i(uTexA, 0);

    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, B.tex);
    gl.uniform1i(uTexB, 1);

    // 1. Draw MapProjectionSkybox behind the 3D mesh (zero empty triangles/borders)
    gl.depthMask(false);
    gl.bindBuffer(gl.ARRAY_BUFFER, skyVbo);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, skyIbo);
    gl.drawElements(gl.TRIANGLES, skyTris.length, gl.UNSIGNED_SHORT, 0);

    // 2. Draw real 3D diorama mesh on top
    gl.depthMask(true);
    gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
    gl.drawElements(gl.TRIANGLES, tris.length, gl.UNSIGNED_SHORT, 0);

    requestAnimationFrame(render);
  }

  requestAnimationFrame(render);
})();
