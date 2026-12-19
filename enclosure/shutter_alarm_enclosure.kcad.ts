// Smart Shutter Alarm Lite - 3D-printed enclosure (base + screw lid)
// Board 90 x 56 mm, origin top-left, Y down (KiCad). Enclosure: X right, Y up, Z up.
const wall = 2.5, gap = 1.0, floor = 2.5, stand = 5.0, pcbT = 1.6, above = 23.0, lidT = 2.5;
const BW = 90, BH = 56;
const off = wall + gap;                    // board corner inside the box
const L = BW + 2 * off;                    // 97
const W = BH + 2 * off;                    // 63
const zPcb = floor + stand;                // PCB underside
const zTop = zPcb + pcbT;                  // PCB top surface
const H = zTop + above;                    // base height
const bx = (x: number) => off + x;         // board -> enclosure X
const by = (y: number) => off + (BH - y);  // board -> enclosure Y (flip)
const col = 8;                             // corner screw columns

const arm = assembly('shutter-alarm-enclosure');

// ---------- base
let base = box(L, W, H).subtract(box(L - 2 * wall, W - 2 * wall, H).translate(wall, wall, floor));
const cols: [number, number][] = [[-2, -2], [L + 2, -2], [-2, W + 2], [L + 2, W + 2]];
for (const [cx, cy] of cols) base = base.union(box(col, col, H).translate(cx - col / 2, cy - col / 2, 0));
// wall-mounting ears, left and right, centred
for (const ex of [-6, L + 6]) base = base.union(box(12.5, 16, 3).translate(ex - 6.25, W / 2 - 8, 0));
// PCB standoffs at the board's M3 holes (heat-set insert pilot 4.0 mm)
const pcbHoles: [number, number][] = [[4, 27], [86, 27], [4, 52], [86, 52]];
for (const [hx, hy] of pcbHoles) base = base.union(cylinder(stand + 0.5, 3.5).translate(bx(hx), by(hy), floor - 0.5));
for (const [hx, hy] of pcbHoles) base = base.subtract(cylinder(5.1, 2.0).translate(bx(hx), by(hy), zPcb - 5));
// lid screw pilots (M3 self-tapping, 2.5 mm, 12 deep)
for (const [cx, cy] of cols) base = base.subtract(cylinder(12.1, 1.25).translate(cx, cy, H - 12));
// mounting ear holes 4.5 mm
for (const ex of [-6, L + 6]) base = base.subtract(cylinder(5, 2.25).translate(ex, W / 2, -1));
// USB-C opening (stadium 12.5 x 7) in the front wall, centred on J1
const usbX = bx(62.5), usbZ = zTop + 1.6;
const stadium = box(5.5, 12, 7, true)
  .union(cylinder(12, 3.5).translate(0, 0, -6).rotateX(90).translate(-2.75, 0, 0))
  .union(cylinder(12, 3.5).translate(0, 0, -6).rotateX(90).translate(2.75, 0, 0));
base = base.subtract(stadium.translate(usbX, wall / 2, usbZ));
// siren cable hole (left wall, beside J3) and floor-contact cable hole (right wall, beside J5)
base = base.subtract(cylinder(12, 3.5).translate(0, 0, -6).rotateY(90).translate(wall / 2, by(42.5), zTop + 4));
base = base.subtract(cylinder(12, 3.0).translate(0, 0, -6).rotateY(90).translate(L - wall / 2, by(38), zTop + 4));
arm.part('base', base.finish('abs', { color: '#2f3640' }));

// ---------- lid
let lid = box(L, W, lidT);
for (const [cx, cy] of cols) lid = lid.union(box(col, col, lidT).translate(cx - col / 2, cy - col / 2, 0));
// locating lip that drops inside the walls (0.2 mm clearance)
const lipO = box(L - 2 * wall - 0.4, W - 2 * wall - 0.4, 2.5).translate(wall + 0.2, wall + 0.2, -2);
const lipI = box(L - 2 * wall - 3.4, W - 2 * wall - 3.4, 4).translate(wall + 1.7, wall + 1.7, -3);
lid = lid.union(lipO.subtract(lipI));
// tamper post: presses SW4 (top 1.5 mm above PCB) by `preload` when the lid is closed.
// Rev A: 0.4 mm (two 0.2 mm layers). 0.2 mm was a single print layer, too little margin.
const preload = 0.4;
const swX = bx(71), swY = by(33.5);
const postBottom = zTop + 1.5 - preload - H;   // relative to lid underside (lid sits at z = H)
lid = lid.union(cylinder(-postBottom + 0.5, 2.5).translate(swX, swY, postBottom));
for (const [cx, cy] of cols) lid = lid.subtract(cylinder(lidT + 2, 1.7).translate(cx, cy, -1));
// LED windows for 3 mm light pipes: LED3 status, and a slot over LED1 + LED2 (charging / full)
lid = lid.subtract(cylinder(lidT + 6, 1.6).translate(bx(42), by(28.2), -4));
lid = lid.subtract(box(3.4, 4.2, lidT + 6).translate(bx(71.5) - 1.7, 4.4, -4));
arm.part('lid', lid.translate(0, 0, H).finish('abs', { color: '#dfe4ea' }));

// ---------- reference geometry (not printed): PCB, battery, receiver, USB-C
arm.part('pcb_ref', box(BW, BH, pcbT).translate(off, off, zPcb).finish('pcb-green'));
arm.part('cell_ref', box(77.1, 20.7, 20.5).translate(bx(45) - 38.55, by(11.5) - 10.35, zTop).finish('paint-matte', { color: '#c0392b' }));
arm.part('rx480e_ref', box(17.8, 2.5, 8.5).translate(bx(63.5) - 8.9, by(24.8) - 1.25, zTop)
  .union(box(28, 1.6, 12).translate(bx(63.5) - 14, by(24.8) - 0.8, zTop + 8.4)).finish('paint-matte', { color: '#2980b9' }));
arm.part('usbc_ref', box(8.94, 7.35, 3.2).translate(usbX - 4.47, off, zTop).finish('steel'));

return arm.model();
