// The studio set: an original, stylized founder bust (not a likeness of anyone)
// behind a boom mic, in front of an acoustic-foam wall. Built from primitives.
import * as THREE from "three";

const SKIN = 0xc99a7c;
const HAIR = 0x3a2a1f;
const JACKET = 0x2a2b31;
const SHIRT = 0x0f1013;
const FOAM = 0x2b2119;

const lerp = (a, b, t) => a + (b - a) * t;
const damp = (a, b, rate, dt) => lerp(a, b, 1 - Math.exp(-rate * dt));

export function createStage(canvas, { vuEl, reducedMotion = false } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "low-power" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x17130f, 6, 11);
  const camera = new THREE.PerspectiveCamera(28, 1, 0.1, 50);

  // ---------- Foam wall ----------
  const wedge = new THREE.ConeGeometry(0.15, 0.2, 4, 1);
  wedge.rotateX(Math.PI / 2); // tip toward the camera
  const foamMat = new THREE.MeshStandardMaterial({ color: FOAM, roughness: 1, flatShading: true });
  const cols = 34, rows = 20, step = 0.21;
  const foam = new THREE.InstancedMesh(wedge, foamMat, cols * rows);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  let n = 0;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      // Alternating wedge orientation, like real acoustic panels.
      const block = (Math.floor(r / 2) + Math.floor(c / 2)) % 2;
      e.set(0, 0, block ? 0 : Math.PI / 4);
      q.setFromEuler(e);
      m.compose(new THREE.Vector3((c - cols / 2) * step, r * step - 0.3, -2.1), q, new THREE.Vector3(1, 1, 1));
      foam.setMatrixAt(n++, m);
    }
  }
  foam.receiveShadow = true;
  scene.add(foam);

  // ---------- Desk ----------
  // Walnut grain, drawn once into a canvas texture.
  const grain = document.createElement("canvas");
  grain.width = 1024; grain.height = 256;
  const g = grain.getContext("2d");
  g.fillStyle = "#4a2f1e"; g.fillRect(0, 0, 1024, 256);
  for (let i = 0; i < 140; i++) {
    const y0 = Math.random() * 256, amp = 2 + Math.random() * 6, f = 0.004 + Math.random() * 0.01, ph = Math.random() * 6;
    g.strokeStyle = Math.random() < 0.6 ? `rgba(30,16,8,${0.15 + Math.random() * 0.3})` : `rgba(140,92,56,${0.08 + Math.random() * 0.18})`;
    g.lineWidth = 0.5 + Math.random() * 2.2;
    g.beginPath();
    for (let x = 0; x <= 1024; x += 16) g.lineTo(x, y0 + Math.sin(x * f + ph) * amp + Math.sin(x * f * 3.1) * amp * 0.3);
    g.stroke();
  }
  const grainTex = new THREE.CanvasTexture(grain);
  grainTex.colorSpace = THREE.SRGBColorSpace;
  grainTex.wrapS = grainTex.wrapT = THREE.RepeatWrapping;
  grainTex.anisotropy = 4;
  const walnut = new THREE.MeshStandardMaterial({ map: grainTex, roughness: 0.42, metalness: 0.02 });
  const desk = new THREE.Mesh(new THREE.BoxGeometry(7, 0.08, 1.5), walnut);
  desk.position.set(0, 0.56, 0.95);
  desk.receiveShadow = true;
  scene.add(desk);
  // Rounded, lit front edge.
  const edge = new THREE.Mesh(
    new THREE.CylinderGeometry(0.05, 0.05, 7, 12, 1),
    new THREE.MeshStandardMaterial({ color: 0x6e4429, roughness: 0.55 })
  );
  edge.rotation.z = Math.PI / 2;
  edge.position.set(0, 0.55, 1.7);
  scene.add(edge);

  // ---------- The figure ----------
  const figure = new THREE.Group();
  scene.add(figure);

  const skinMat = new THREE.MeshStandardMaterial({ color: SKIN, roughness: 0.62, flatShading: true });
  const hairMat = new THREE.MeshStandardMaterial({ color: HAIR, roughness: 0.85, flatShading: true });
  const jacketMat = new THREE.MeshStandardMaterial({ color: JACKET, roughness: 0.75, flatShading: true });
  const shirtMat = new THREE.MeshStandardMaterial({ color: SHIRT, roughness: 0.9 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x140e0b, roughness: 0.25 });
  const mouthMat = new THREE.MeshStandardMaterial({ color: 0x3a1512, roughness: 0.8 });

  const add = (parent, geo, mat, [x, y, z], [sx, sy, sz] = [1, 1, 1]) => {
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, y, z);
    mesh.scale.set(sx, sy, sz);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
    return mesh;
  };

  // Torso: broad shoulders in a dark jacket over a black tee.
  const torso = new THREE.Group();
  figure.add(torso);
  add(torso, new THREE.CapsuleGeometry(0.5, 0.55, 6, 14), jacketMat, [0, 0.82, 0], [1.42, 1, 0.62]);
  // Tee collar and the V of shirt between the jacket fronts.
  add(torso, new THREE.CylinderGeometry(0.17, 0.24, 0.22, 14), shirtMat, [0, 1.22, 0.06]);
  add(torso, new THREE.IcosahedronGeometry(1, 1), shirtMat, [0, 1.0, 0.24], [0.2, 0.3, 0.08]);
  // Lapels: flattened wedges lying on the jacket surface, meeting below the V.
  const lapelMat = new THREE.MeshStandardMaterial({ color: 0x2b2e36, roughness: 0.6, flatShading: true });
  const lapelGeo = new THREE.IcosahedronGeometry(1, 0);
  const lapelL = add(torso, lapelGeo, lapelMat, [-0.17, 0.98, 0.27], [0.08, 0.3, 0.05]); lapelL.rotation.z = -0.42;
  const lapelR = add(torso, lapelGeo, lapelMat, [0.17, 0.98, 0.27], [0.08, 0.3, 0.05]); lapelR.rotation.z = 0.42;

  // Neck, and a head pivot at its top so the head can turn and nod.
  add(figure, new THREE.CylinderGeometry(0.15, 0.17, 0.34, 12), skinMat, [0, 1.36, 0.02]);
  const head = new THREE.Group();
  head.position.set(0, 1.46, 0.03);
  figure.add(head);

  const ico = new THREE.IcosahedronGeometry(1, 2);
  add(head, ico, skinMat, [0, 0.36, 0], [0.34, 0.44, 0.38]); // cranium and face
  add(head, ico, skinMat, [-0.335, 0.35, -0.02], [0.05, 0.1, 0.07]); // ears
  add(head, ico, skinMat, [0.335, 0.35, -0.02], [0.05, 0.1, 0.07]);
  // Nose: one faceted wedge, in the head's low-poly language.
  const nose = add(head, new THREE.ConeGeometry(0.06, 0.17, 4), skinMat, [0, 0.33, 0.405], [1, 1, 0.8]);
  nose.rotation.set(Math.PI / 2 + 0.45, Math.PI / 4, 0);

  // Hair: a swept cap over the crown, with a raised front.
  const cap = new THREE.SphereGeometry(1, 18, 10, 0, Math.PI * 2, 0, Math.PI * 0.4);
  const hair = add(head, cap, hairMat, [0, 0.39, -0.02], [0.365, 0.47, 0.41]);
  hair.rotation.x = -0.32;
  add(head, ico, hairMat, [0.02, 0.73, 0.12], [0.24, 0.09, 0.2]);

  // Brows and eyes.
  const browGeo = new THREE.BoxGeometry(0.12, 0.024, 0.04);
  const browL = add(head, browGeo, hairMat, [-0.12, 0.5, 0.33]); browL.rotation.z = 0.06;
  const browR = add(head, browGeo, hairMat, [0.12, 0.5, 0.33]); browR.rotation.z = -0.06;
  const eyeGeo = new THREE.SphereGeometry(0.032, 12, 8);
  const eyeL = add(head, eyeGeo, darkMat, [-0.12, 0.43, 0.335]);
  const eyeR = add(head, eyeGeo, darkMat, [0.12, 0.43, 0.335]);

  // Jaw on a hinge, carrying the mouth.
  const jaw = new THREE.Group();
  jaw.position.set(0, 0.26, -0.06);
  head.add(jaw);
  add(jaw, ico, skinMat, [0, -0.17, 0.11], [0.27, 0.16, 0.29]);
  const mouth = add(jaw, new THREE.BoxGeometry(0.15, 0.014, 0.03), mouthMat, [0, -0.095, 0.385]);

  // ---------- Boom mic ----------
  const micGroup = new THREE.Group();
  scene.add(micGroup);
  const metal = new THREE.MeshStandardMaterial({ color: 0x2a2a2c, roughness: 0.35, metalness: 0.8 });
  const micPos = new THREE.Vector3(0.34, 1.3, 0.66);
  const mic = add(micGroup, new THREE.CapsuleGeometry(0.075, 0.2, 6, 14), metal, [0, 0, 0]);
  add(mic, new THREE.SphereGeometry(0.09, 14, 10), new THREE.MeshStandardMaterial({ color: 0x2e2622, roughness: 1 }), [0, 0.16, 0]);
  mic.position.copy(micPos);
  mic.lookAt(new THREE.Vector3(0.02, 1.64, 0.36));
  mic.rotateX(Math.PI / 2);
  const armEnd = new THREE.Vector3(1.9, 2.95, 0.2);
  const armLen = micPos.distanceTo(armEnd);
  const arm = add(micGroup, new THREE.CylinderGeometry(0.018, 0.018, armLen, 8), metal, [0, 0, 0]);
  arm.position.copy(micPos.clone().add(armEnd).multiplyScalar(0.5));
  arm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), armEnd.clone().sub(micPos).normalize());

  // ---------- Lights ----------
  scene.add(new THREE.HemisphereLight(0xffdcb4, 0x120c08, 0.35));
  const key = new THREE.SpotLight(0xffc68a, 38, 14, 0.5, 0.65, 1.4);
  key.position.set(-2.4, 3.6, 3.4);
  key.target.position.set(0, 1.55, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.bias = -0.0005;
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xffa36e, 2.8);
  rim.position.set(2.2, 2.8, -1.6);
  scene.add(rim);
  // Cool back light: separates the shoulders and head from the foam.
  const back = new THREE.SpotLight(0xe6dccd, 20, 7, 0.32, 0.7, 1.2);
  back.position.set(-1.4, 2.8, -1.6);
  back.target.position.set(0.15, 1.55, 0);
  scene.add(back, back.target);
  const fill = new THREE.DirectionalLight(0x9fb2d0, 0.35);
  fill.position.set(3, 1.6, 3);
  scene.add(fill);
  const wash = new THREE.PointLight(0xffb070, 4, 6, 1.6); // warm pool on the foam
  wash.position.set(0, 2.2, -1.2);
  scene.add(wash);
  const tallyLight = new THREE.PointLight(0xff3a28, 0, 5, 1.5);
  tallyLight.position.set(-1.7, 2.6, -1.1);
  scene.add(tallyLight);

  // ---------- Framing ----------
  const lookAt = new THREE.Vector3();
  function frame(w, h) {
    const aspect = w / h;
    camera.aspect = aspect;
    if (aspect < 1.25) {
      // Tall or square: centre the figure, keep head and shoulders.
      camera.fov = aspect < 0.8 ? 34 : 30;
      camera.position.set(0, 1.9, 5.6);
      lookAt.set(0, 1.42, 0);
      figure.position.x = 0.15;
    } else {
      // Wide (phones in the stacked layout, wide desktop windows).
      camera.fov = 24;
      camera.position.set(0, 1.85, 5.8);
      lookAt.set(-0.55, 1.5, 0);
      figure.position.x = 0.15;
    }
    micGroup.position.x = figure.position.x;
    camera.lookAt(lookAt);
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
  }
  const ro = new ResizeObserver(([entry]) => {
    const { width, height } = entry.contentRect;
    if (width && height) frame(width, height);
  });
  ro.observe(canvas.parentElement);

  // ---------- Behaviour ----------
  let state = "idle";
  const pointer = { x: 0, y: 0 };
  const onPointer = (ev) => {
    pointer.x = (ev.clientX / window.innerWidth) * 2 - 1;
    pointer.y = (ev.clientY / window.innerHeight) * 2 - 1;
  };
  window.addEventListener("pointermove", onPointer, { passive: true });

  const cur = { yaw: 0, pitch: 0, roll: 0, mouth: 0, brow: 0, tally: 0, vu: 0 };
  let speech = 0; // 0..1, pulsed by the app for each revealed word
  let nextBlink = 2.5, blinkT = -1;
  const motion = reducedMotion ? 0.25 : 1;
  const clock = new THREE.Clock();
  let raf = 0;

  function tick() {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;

    let yaw = pointer.x * 0.35, pitch = pointer.y * 0.12, roll = 0, brow = 0, tally = 0, vu = 0.03;
    if (state === "thinking") {
      yaw = 0.28 + Math.sin(t * 0.7) * 0.05;
      pitch = -0.14 + Math.sin(t * 1.3) * 0.02;
      roll = 0.09;
      brow = 1;
      tally = 0.75 + Math.sin(t * 5.7) * 0.25;
      vu = 0.1 + Math.abs(Math.sin(t * 3.1)) * 0.08;
    } else if (state === "talking") {
      yaw = pointer.x * 0.15 + Math.sin(t * 1.7) * 0.06;
      pitch = 0.02 + Math.sin(t * 2.3) * 0.035 - speech * 0.04;
      roll = Math.sin(t * 1.1) * 0.03;
      brow = 0.3 + speech * 0.4;
      tally = 1;
      vu = 0.3 + speech * 0.65;
    } else if (state === "fault") {
      yaw = Math.sin(t * 9) * 0.12 * Math.max(0, 1 - (t % 2));
      vu = 0;
    }

    const rate = 5;
    cur.yaw = damp(cur.yaw, yaw * motion, rate, dt);
    cur.pitch = damp(cur.pitch, pitch * motion, rate, dt);
    cur.roll = damp(cur.roll, roll * motion, rate, dt);
    cur.brow = damp(cur.brow, brow, 6, dt);
    cur.tally = damp(cur.tally, tally, 8, dt);
    const mouthTarget = state === "talking" ? speech : 0;
    cur.mouth = damp(cur.mouth, mouthTarget, 22, dt);
    cur.vu = damp(cur.vu, vu, 14, dt);
    speech = Math.max(0, speech - dt * 6);

    head.rotation.set(cur.pitch, cur.yaw, cur.roll);
    jaw.rotation.x = cur.mouth * 0.22;
    mouth.scale.y = 1 + cur.mouth * 5;
    browL.position.y = browR.position.y = 0.5 + cur.brow * 0.025;
    torso.scale.y = 1 + Math.sin(t * 1.6) * 0.008 * motion;
    torso.position.y = Math.sin(t * 1.6) * 0.004 * motion;

    // Blink every few seconds.
    nextBlink -= dt;
    if (nextBlink <= 0) { blinkT = 0; nextBlink = 2.5 + Math.random() * 3; }
    if (blinkT >= 0) {
      blinkT += dt;
      const s = blinkT < 0.07 ? 1 - blinkT / 0.07 : Math.min(1, (blinkT - 0.07) / 0.08);
      eyeL.scale.y = eyeR.scale.y = Math.max(0.1, s);
      if (blinkT > 0.15) { blinkT = -1; eyeL.scale.y = eyeR.scale.y = 1; }
    }

    tallyLight.intensity = cur.tally * 9;
    key.intensity = 38 - cur.tally * 6;

    if (vuEl) vuEl.style.setProperty("--level", (cur.vu + (state === "idle" ? 0 : Math.random() * 0.05)).toFixed(3));
    renderer.render(scene, camera);
  }
  tick();

  return {
    setState(next) { state = next; },
    speak(strength = 1) { speech = Math.min(1, Math.max(speech, 0.35 + Math.random() * 0.65 * strength)); },
    destroy() {
      cancelAnimationFrame(raf);
      ro.disconnect();
      window.removeEventListener("pointermove", onPointer);
      renderer.dispose();
    },
  };
}
