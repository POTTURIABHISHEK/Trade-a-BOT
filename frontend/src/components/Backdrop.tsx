/*
Backdrop.tsx

WHAT IT DOES : Draws the moving 3D surface behind the screens.
WHY NEEDED   : Gives the screens depth.
CHANGE IT    : when you want another background. Keep it quiet: words must stay easy to read.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). DECORATION ONLY: it is a formula, not market data.

It draws at most about 30 pictures a second, stands still when movement is off, and rests when the window is
hidden. If the device cannot draw 3D quickly (no graphics card help), the plain dark background stays; if pictures
come out slowly, movement stops by itself. It starts only after the screen's words are shown.
*/
import { useEffect, useRef } from "react";
import * as THREE from "three";

const COLUMNS = 120;
const ROWS = 64;
const WIDTH = 60;
const DEPTH = 36;
const FRAME_MILLISECONDS = 32;
const SLOW_FRAME_MILLISECONDS = 40; // one picture taking longer than this is slow
const SLOW_FRAMES_ALLOWED = 5; // after this many slow pictures, movement stops by itself

const VERTEX = `
  uniform float time;
  uniform float pixelRatio;
  varying float height;
  varying float fade;
  void main() {
    vec3 p = position;
    float wave = sin(p.x * 0.23 + time * 0.55) * cos(p.z * 0.31 + time * 0.38)
               + 0.55 * sin((p.x + p.z) * 0.14 - time * 0.30)
               + 0.28 * sin(p.x * 0.61 - time * 0.72) * sin(p.z * 0.47);
    p.y += wave * 1.25;
    height = wave;
    vec4 view = modelViewMatrix * vec4(p, 1.0);
    fade = smoothstep(46.0, 12.0, -view.z) * smoothstep(30.0, 18.0, abs(p.x));
    gl_PointSize = pixelRatio * 34.0 / -view.z;
    gl_Position = projectionMatrix * view;
  }`;

const FRAGMENT = `
  uniform float strength;
  uniform float round;
  varying float height;
  varying float fade;
  void main() {
    if (round > 0.5 && length(gl_PointCoord - 0.5) > 0.5) discard;
    vec3 low = vec3(0.16, 0.31, 0.72);
    vec3 high = vec3(0.30, 0.86, 0.82);
    vec3 colour = mix(low, high, smoothstep(-0.9, 1.5, height));
    gl_FragColor = vec4(colour, fade * strength);
  }`;

export default function Backdrop({ moving }: { moving: boolean }) {
  const holder = useRef<HTMLDivElement>(null);
  const live = useRef({ moving, restart: () => {} });
  live.current.moving = moving;
  useEffect(() => live.current.restart(), [moving]);

  useEffect(() => {
    const box = holder.current;
    if (!box) return;
    let renderer: THREE.WebGLRenderer;
    try {
      // failIfMajorPerformanceCaveat: no 3D at all when the PC would draw it slowly in software (that froze a tab)
      renderer = new THREE.WebGLRenderer({
        antialias: false,
        alpha: true,
        powerPreference: "low-power",
        failIfMajorPerformanceCaveat: true,
      });
    } catch {
      return; // the plain background stays
    }
    const pixelRatio = Math.min(window.devicePixelRatio, 1.5);
    renderer.setPixelRatio(pixelRatio);
    box.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(52, 1, 0.1, 100);

    const spots = new Float32Array(COLUMNS * ROWS * 3);
    for (let row = 0, i = 0; row < ROWS; row++)
      for (let column = 0; column < COLUMNS; column++, i += 3) {
        spots[i] = (column / (COLUMNS - 1) - 0.5) * WIDTH;
        spots[i + 2] = (row / (ROWS - 1) - 0.5) * DEPTH;
      }
    const points = new THREE.BufferGeometry();
    points.setAttribute("position", new THREE.BufferAttribute(spots, 3));
    const links: number[] = [];
    for (let row = 0; row < ROWS; row += 3)
      for (let column = 0; column < COLUMNS - 1; column++) {
        const at = row * COLUMNS + column;
        links.push(at, at + 1);
      }
    const lines = new THREE.BufferGeometry();
    lines.setAttribute("position", points.getAttribute("position"));
    lines.setIndex(links);

    const time = { value: 4 };
    const look = (strength: number, round: number) =>
      new THREE.ShaderMaterial({
        vertexShader: VERTEX,
        fragmentShader: FRAGMENT,
        uniforms: {
          time,
          pixelRatio: { value: pixelRatio },
          strength: { value: strength },
          round: { value: round },
        },
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      });
    const dotLook = look(0.9, 1);
    const lineLook = look(0.22, 0);
    scene.add(new THREE.Points(points, dotLook), new THREE.LineSegments(lines, lineLook));

    let lean = 0;
    let wanted = 0;
    let slowFrames = 0;
    let tooSlow = false; // set for good once drawing is slow: the background then stands still
    const draw = () => {
      const start = performance.now();
      lean += (wanted - lean) * 0.04;
      camera.position.set(lean * 2.2, 7.5, 21);
      camera.lookAt(0, -1.5, -2);
      renderer.render(scene, camera);
      if (performance.now() - start > SLOW_FRAME_MILLISECONDS && ++slowFrames >= SLOW_FRAMES_ALLOWED) tooSlow = true;
    };

    let frame = 0;
    let before = 0;
    const tick = (now: number) => {
      frame = requestAnimationFrame(tick);
      const passed = now - before;
      if (passed < FRAME_MILLISECONDS) return;
      before = now;
      time.value += Math.max(0, Math.min(passed, 100)) / 1000;
      draw();
      if (tooSlow) cancelAnimationFrame(frame);
    };
    live.current.restart = () => {
      cancelAnimationFrame(frame);
      if (live.current.moving && !tooSlow) {
        before = performance.now();
        frame = requestAnimationFrame(tick);
      } else draw();
    };

    const resize = () => {
      const width = window.innerWidth;
      const height = window.innerHeight;
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      draw();
    };
    const follow = (e: PointerEvent) => {
      wanted = e.clientX / window.innerWidth - 0.5;
    };
    window.addEventListener("resize", resize);
    window.addEventListener("pointermove", follow);
    // start after the words and warnings are on screen, never before
    const idle = window.requestIdleCallback ?? ((run: () => void) => window.setTimeout(run, 300));
    const cancelIdle = window.cancelIdleCallback ?? window.clearTimeout;
    const starting = idle(
      () => {
        resize();
        live.current.restart();
      },
      { timeout: 1500 },
    );

    return () => {
      cancelIdle(starting);
      cancelAnimationFrame(frame);
      live.current.restart = () => {};
      window.removeEventListener("resize", resize);
      window.removeEventListener("pointermove", follow);
      [points, lines, dotLook, lineLook, renderer].forEach((thing) => thing.dispose());
      renderer.forceContextLoss();
      renderer.domElement.remove();
    };
  }, []);

  return <div ref={holder} className="backdrop-canvas" />;
}
