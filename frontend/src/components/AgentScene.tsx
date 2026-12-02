/*
AgentScene.tsx

WHAT IT DOES : Draws the system in 3D: matching glass modules around the master orchestrator's core, joined by
               data paths, with light pulses showing the order of work.
WHY NEEDED   : The design is easier to understand when you can see and turn it.
CHANGE IT    : when you want the 3D view to look or move differently.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). An illustration: it shows NO live activity.

Drag to turn it; press a module to choose it. A part that is not built is only a dashed outline. With movement
off, it draws still pictures only. If the device cannot draw 3D, the list beside it still shows everything.
*/
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { AGENTS, MASTER, type AgentInfo, type BuildState } from "../services/agentInfo";

const COLOURS: Record<BuildState, number> = { built: 0x2ebd85, partly: 0xe0a93b, not_built: 0x64748b };
const ACCENT = 0x5aa2ff;
const ORBIT = 5;
const FLOOR = -1.7;

interface Props {
  chosen: string;
  moving: boolean;
  onChoose: (id: string) => void;
}

interface Module3d {
  info: AgentInfo;
  group: THREE.Group;
  body: THREE.Mesh;
  edges: THREE.LineBasicMaterial;
  mark: THREE.MeshBasicMaterial;
  home: number;
}

export default function AgentScene({ chosen, moving, onChoose }: Props) {
  const holder = useRef<HTMLDivElement>(null);
  const live = useRef({ chosen, moving, onChoose, redraw: () => {} });
  const [failed, setFailed] = useState(false);

  live.current.chosen = chosen;
  live.current.moving = moving;
  live.current.onChoose = onChoose;
  useEffect(() => live.current.redraw(), [chosen, moving]);

  useEffect(() => {
    const box = holder.current;
    if (!box) return;
    let renderer: THREE.WebGLRenderer;
    try {
      // no slow software 3D: it can freeze the tab, so the page's fallback shows instead
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, failIfMajorPerformanceCaveat: true });
    } catch {
      setFailed(true);
      return;
    }
    const made: { dispose(): void }[] = [renderer];
    const keep = <T extends { dispose(): void }>(thing: T): T => {
      made.push(thing);
      return thing;
    };
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    box.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x070b13, 17, 34);
    const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
    scene.add(new THREE.HemisphereLight(0xaac4ff, 0x05070d, 1.4));
    const sun = new THREE.DirectionalLight(0xffffff, 1.8);
    sun.position.set(5, 9, 6);
    scene.add(sun);
    const coreLight = new THREE.PointLight(ACCENT, 24, 12);
    scene.add(coreLight);

    const world = new THREE.Group();
    scene.add(world);

    const flat = (colour: number, opacity: number) =>
      keep(new THREE.MeshBasicMaterial({ color: colour, transparent: true, opacity, depthWrite: false }));
    const stroke = (colour: number, opacity: number) =>
      keep(new THREE.LineBasicMaterial({ color: colour, transparent: true, opacity }));
    const glass = () =>
      keep(
        new THREE.MeshPhysicalMaterial({
          color: 0x1a2740,
          metalness: 0.45,
          roughness: 0.22,
          clearcoat: 1,
          transparent: true,
          opacity: 0.88,
        }),
      );

    // floor: a fine grid and rings that give the picture its depth
    const grid = new THREE.GridHelper(40, 40, 0x1d2a44, 0x131c30);
    grid.position.y = FLOOR;
    const gridLook = grid.material as THREE.Material;
    gridLook.transparent = true;
    gridLook.opacity = 0.55;
    keep(grid.geometry);
    keep(gridLook);
    world.add(grid);
    const flatRing = (inner: number, outer: number, colour: number, opacity: number, y: number) => {
      const ring = new THREE.Mesh(keep(new THREE.RingGeometry(inner, outer, 96)), flat(colour, opacity));
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = y;
      world.add(ring);
      return ring;
    };
    flatRing(2.18, 2.2, ACCENT, 0.45, FLOOR + 0.02);
    flatRing(ORBIT - 0.012, ORBIT + 0.012, ACCENT, 0.28, FLOOR + 0.02);
    flatRing(ORBIT + 1.35, ORBIT + 1.37, ACCENT, 0.14, FLOOR + 0.02);

    const modules: Module3d[] = [];
    const addModule = (info: AgentInfo, radius: number, thick: number, at: THREE.Vector3) => {
      const planned = info.state === "not_built";
      const shape = keep(new THREE.CylinderGeometry(radius, radius, thick, 6));
      const body = new THREE.Mesh(shape, glass());
      if (planned) (body.material as THREE.MeshPhysicalMaterial).opacity = 0.12;
      body.userData["id"] = info.id;

      const outline = keep(new THREE.EdgesGeometry(shape));
      const edges = planned
        ? keep(new THREE.LineDashedMaterial({ color: COLOURS[info.state], dashSize: 0.14, gapSize: 0.1 }))
        : stroke(COLOURS[info.state], 0.9);
      const frame = new THREE.LineSegments(outline, edges);
      if (planned) frame.computeLineDistances();

      const mark = flat(COLOURS[info.state], planned ? 0.18 : 0.92);
      const top = new THREE.Mesh(keep(new THREE.RingGeometry(radius * 0.42, radius * 0.52, 6, 1, Math.PI / 2)), mark);
      top.rotation.x = -Math.PI / 2;
      top.position.y = thick / 2 + 0.012;

      const group = new THREE.Group();
      group.position.copy(at);
      group.add(body, frame, top);
      world.add(group);
      modules.push({ info, group, body, edges, mark, home: at.y });
      return group;
    };

    // the core: three plates with a lit centre, turned slowly by two thin rings
    addModule(MASTER, 1.35, 0.34, new THREE.Vector3(0, 0, 0));
    const plates = [-0.52, 0.52].map((y) => {
      const plateShape = keep(new THREE.CylinderGeometry(0.95, 0.95, 0.08, 6));
      const plate = new THREE.Group();
      plate.add(
        new THREE.Mesh(plateShape, glass()),
        new THREE.LineSegments(keep(new THREE.EdgesGeometry(plateShape)), stroke(ACCENT, 0.75)),
      );
      plate.position.y = y;
      world.add(plate);
      return plate;
    });
    const heart = new THREE.Mesh(keep(new THREE.OctahedronGeometry(0.28)), flat(0xcfe3ff, 0.95));
    heart.position.y = 1.05;
    world.add(heart);
    const orbits = [1.85, 2.05].map((radius, i) => {
      const ring = new THREE.Mesh(keep(new THREE.TorusGeometry(radius, 0.008, 6, 128)), flat(ACCENT, 0.55 - i * 0.2));
      world.add(ring);
      return ring;
    });

    const places = AGENTS.map((_, i) => {
      const angle = (i / AGENTS.length) * Math.PI * 2 - Math.PI / 2;
      return new THREE.Vector3(Math.cos(angle) * ORBIT, 0, Math.sin(angle) * ORBIT);
    });
    AGENTS.forEach((info, i) => {
      const at = places[i]!;
      addModule(info, 0.78, 0.3, at);
      // a stand from the floor to the module
      const stand = new THREE.Line(
        keep(
          new THREE.BufferGeometry().setFromPoints([
            new THREE.Vector3(at.x, FLOOR, at.z),
            new THREE.Vector3(at.x, -0.2, at.z),
          ]),
        ),
        stroke(COLOURS[info.state], 0.3),
      );
      world.add(stand);
      const toCore = new THREE.QuadraticBezierCurve3(
        new THREE.Vector3(),
        at.clone().multiplyScalar(0.5).setY(-0.9),
        at,
      );
      world.add(
        new THREE.Line(
          keep(new THREE.BufferGeometry().setFromPoints(toCore.getPoints(40))),
          stroke(info.state === "not_built" ? COLOURS.not_built : ACCENT, info.state === "not_built" ? 0.12 : 0.28),
        ),
      );
    });

    // the order of work: one curve from each agent to the next
    const steps = places.slice(1).map((to, i) => {
      const from = places[i]!;
      const middle = from.clone().add(to).multiplyScalar(0.5).multiplyScalar(1.14).setY(0.75);
      return new THREE.QuadraticBezierCurve3(from, middle, to);
    });
    const path = new THREE.CurvePath<THREE.Vector3>();
    steps.forEach((step) => {
      path.add(step);
      world.add(
        new THREE.Line(keep(new THREE.BufferGeometry().setFromPoints(step.getPoints(40))), stroke(ACCENT, 0.42)),
      );
    });

    // pulses with short tails travel along that path (an illustration, not real activity)
    const pulseShape = keep(new THREE.SphereGeometry(0.055, 10, 10));
    const pulses = [0, 1 / 3, 2 / 3].map((start) => ({
      start,
      parts: Array.from({ length: 12 }, (_, i) => {
        const part = new THREE.Mesh(pulseShape, flat(0xbfe9ff, (1 - i / 12) * 0.95));
        part.scale.setScalar(1 - i / 18);
        world.add(part);
        return part;
      }),
    }));

    const picked = flatRing(1, 1.05, 0xdbeaff, 0.9, FLOOR + 0.04);

    const labels = modules.map((module) => {
      const label = document.createElement("span");
      label.className = `scene-label ${module.info.state}`;
      label.append(document.createElement("i"), module.info.name);
      box.appendChild(label);
      return label;
    });

    let turn = 0.35;
    let tilt = 0.5;
    let time = 0;
    let distance = 16;
    const spot = new THREE.Vector3();

    const draw = () => {
      world.rotation.y = turn;
      camera.position.set(0, Math.sin(tilt) * distance, Math.cos(tilt) * distance);
      camera.lookAt(0, -1.1, 0);
      orbits[0]!.rotation.set(Math.PI / 2 + Math.sin(time * 0.3) * 0.28, time * 0.22, 0);
      orbits[1]!.rotation.set(Math.PI / 2 + Math.cos(time * 0.24) * 0.34, -time * 0.16, 0);
      heart.rotation.y = time * 0.8;
      heart.position.y = 1.05 + Math.sin(time * 1.1) * 0.07;
      plates.forEach((plate, i) => (plate.rotation.y = time * (i ? -0.2 : 0.2)));
      modules.forEach((module, i) => {
        const on = module.info.id === live.current.chosen;
        if (i > 0) module.group.position.y = module.home + Math.sin(time * 0.9 + i * 0.9) * 0.07 + (on ? 0.3 : 0);
        module.edges.color.setHex(on ? 0xdbeaff : COLOURS[module.info.state]);
        if (on) {
          picked.position.set(module.group.position.x, FLOOR + 0.04, module.group.position.z);
          picked.scale.setScalar((i === 0 ? 1.65 : 1) * (1 + Math.sin(time * 2.4) * 0.03));
        }
      });
      pulses.forEach((pulse) => {
        const head = (time * 0.075 + pulse.start) % 1;
        pulse.parts.forEach((part, i) => {
          const at = head - i * 0.0065;
          part.visible = at >= 0;
          if (part.visible) path.getPointAt(at, part.position);
        });
      });
      renderer.render(scene, camera);
      modules.forEach((module, i) => {
        module.group.getWorldPosition(spot);
        spot.y -= i === 0 ? 1 : 0.55;
        spot.project(camera);
        const label = labels[i]!;
        // kept inside the picture, so a name is never cut off on a narrow screen
        const half = label.offsetWidth / 2 + 4;
        const across = Math.min(box.clientWidth - half, Math.max(half, ((spot.x + 1) / 2) * box.clientWidth));
        label.style.transform = `translate(-50%, 0) translate(${across}px, ${((1 - spot.y) / 2) * box.clientHeight}px)`;
        label.classList.toggle("picked", module.info.id === live.current.chosen);
      });
    };

    let frame = 0;
    let before = 0;
    let dragging = false;
    const tick = (now: number) => {
      // the browser's first frame time can be slightly BEFORE `before`, so never let time run backwards
      const passed = Math.max(0, Math.min((now - before) / 1000, 0.05));
      before = now;
      time += passed;
      if (!dragging) turn += passed * 0.07;
      draw();
      frame = requestAnimationFrame(tick);
    };
    live.current.redraw = () => {
      cancelAnimationFrame(frame);
      if (live.current.moving) {
        before = performance.now();
        frame = requestAnimationFrame(tick);
      } else draw();
    };

    const resize = () => {
      const width = box.clientWidth || 300;
      const height = box.clientHeight || 300;
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      distance = Math.max(15.5, 17.5 / camera.aspect); // step back on a narrow screen so everything fits
      scene.fog = new THREE.Fog(0x070b13, distance + 1, distance + 18);
      draw();
    };
    const watcher = new ResizeObserver(resize);
    watcher.observe(box);

    let start = { x: 0, y: 0 };
    let last = { x: 0, y: 0 };
    const canvas = renderer.domElement;
    const down = (e: PointerEvent) => {
      dragging = true;
      start = last = { x: e.clientX, y: e.clientY };
      canvas.setPointerCapture(e.pointerId);
    };
    const move = (e: PointerEvent) => {
      if (!dragging) return;
      turn += (e.clientX - last.x) * 0.007;
      tilt = Math.min(1.2, Math.max(0.14, tilt + (e.clientY - last.y) * 0.004));
      last = { x: e.clientX, y: e.clientY };
      if (!live.current.moving) draw();
    };
    const up = (e: PointerEvent) => {
      dragging = false;
      if (Math.hypot(e.clientX - start.x, e.clientY - start.y) > 6) return;
      const area = canvas.getBoundingClientRect();
      const pointer = new THREE.Vector2(
        ((e.clientX - area.left) / area.width) * 2 - 1,
        -((e.clientY - area.top) / area.height) * 2 + 1,
      );
      const ray = new THREE.Raycaster();
      ray.setFromCamera(pointer, camera);
      const hit = ray.intersectObjects(modules.map((m) => m.body))[0];
      if (hit) live.current.onChoose(String(hit.object.userData["id"]));
    };
    const cancel = () => {
      dragging = false;
    };
    canvas.addEventListener("pointerdown", down);
    canvas.addEventListener("pointermove", move);
    canvas.addEventListener("pointerup", up);
    canvas.addEventListener("pointercancel", cancel);

    resize();
    live.current.redraw();
    return () => {
      cancelAnimationFrame(frame);
      live.current.redraw = () => {};
      watcher.disconnect();
      made.forEach((thing) => thing.dispose());
      renderer.forceContextLoss();
      canvas.remove();
      labels.forEach((label) => label.remove());
    };
  }, []);

  if (failed)
    return (
      <p className="warnings">This device cannot draw the 3D picture. The list beside it shows the same information.</p>
    );
  return (
    <div
      ref={holder}
      className="scene-3d"
      role="img"
      aria-label="3D picture of the system around the master orchestrator. The list beside it has the same information."
    />
  );
}
