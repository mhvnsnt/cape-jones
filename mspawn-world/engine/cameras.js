// Cameras for the world. 3D: a follow camera plus a few set shots for the proof take.
// 2D: a flat side-on cutaway (orthographic) that tracks him left-right, room on the left, lot on the right.
export function cameraFor(world, aspect, renderer) {
  const THREE = world.THREE;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  const cape = world.objects.cape_jones.state;
  const look = new THREE.Vector3(), want = new THREE.Vector3(), wantLook = new THREE.Vector3();

  if (world.view === '2d') {
    // Camera on the left-wall side looking across the room: room on the left of the
    // screen, lot on the right. The left wall is cut away so the room reads as a set.
    // Tighter in the room; wider and taller in the lot so the streetlight's lamp is in frame.
    const frame = { room: [4.2, 1.55], lot: [6.4, 2.95] };
    let [h, cy] = frame.room;
    const cam = new THREE.OrthographicCamera(-h * aspect / 2, h * aspect / 2, h / 2, -h / 2, 0.1, 80);
    renderer.clippingPlanes = [new THREE.Plane(new THREE.Vector3(1, 0, 0), 3.3)];      // keep x >= -3.3
    let cz = cape.pos.z, a = aspect;
    const place = () => {
      cam.left = -h * a / 2; cam.right = h * a / 2; cam.top = h / 2; cam.bottom = -h / 2; cam.updateProjectionMatrix();
      cam.position.set(-30, cy, cz); cam.lookAt(0, cy, cz);
    };
    place();
    return {
      camera: cam, cut() {},
      update(dt) {
        const k = Math.min(1, dt * 2.5), [th, tcy] = frame[world.zoneOf(cape.pos)];
        h += (th - h) * k; cy += (tcy - cy) * k;
        cz += (Math.max(-0.4, Math.min(15, cape.pos.z)) - cz) * Math.min(1, dt * 3); place();
      },
      resize(na) { a = na; place(); },
    };
  }

  const cam = new THREE.PerspectiveCamera(42, aspect, 0.05, 200);
  let shot = 'follow', snap = true;
  const shots = {
    room_wide: () => { want.set(2.35, 1.3, 2.55); wantLook.set(-0.1, 0.62, -0.9); },
    lot_wide: () => { want.set(-2.4, 1.5, 18.2); wantLook.set(0.7, 2.75, 9.6); },
    room_front: () => { want.set(2.2, 1.15, -1.75); wantLook.set(0.4, 0.75, 0.6); },
    follow: () => {
      const f = cape.facing;
      want.set(cape.pos.x - Math.sin(f) * 2.7 + Math.cos(f) * 0.5, 1.35, cape.pos.z - Math.cos(f) * 2.7 - Math.sin(f) * 0.5);
      wantLook.set(cape.pos.x + Math.sin(f) * 1.2, 0.7, cape.pos.z + Math.cos(f) * 1.2);
    },
  };
  return {
    camera: cam,
    cut(name) { shot = name; snap = true; },
    update(dt) {
      shots[shot]();
      const k = snap ? 1 : Math.min(1, dt * 2.5); snap = false;
      cam.position.lerp(want, k); look.lerp(wantLook, k);
      if (k === 1) look.copy(wantLook);
      cam.lookAt(look);
    },
    resize(a) { cam.aspect = a; cam.updateProjectionMatrix(); },
  };
}
