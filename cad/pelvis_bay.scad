// Unit-1: pelvis electronics bay (Craig-approved t331u at S; 2026-12-09 10:40 PM PT at M). Units: mm.
// Envelope study, not a finished part: the bay sits on the hip plane between the hip-yaw mounts, footprint
// hip width 0.191 H x depth 70 s (same footprint as sim/variants.py pelvis() and bom/pelvis_packaging.py).
// It holds the "core set" that fits: the pack (Nexus 6S2P on end at L and HD; at S and M the 6S1P pack is in the rear pod),
// 12 TDK i6A4W converters on two vertical decks, 6 OVP modules, the MEGA fuse and holder, two bus bars and the
// logic converter, plus (Craig, 2026-12-09 11:11 PM PT) the Enepaq TinyBMS s516 standing on edge in the free slot
// beside the pack (95 x 65 x 9 mm; replaces the DALY BMS). The Gigavac contactor and the five Blue Sea 5028 blocks do
// NOT fit and have no place yet (docs/DECISIONS.md needs-OK 1a, still open). Bay height = bom/pelvis_packaging.py
// core-set height at 75 % packing plus a 6 mm floor (ESTIMATE; the board stands in the slot, so it adds no height):
// 6S: S 106.0, M 106.0, L / HD 145.0 mm (4S before 3:27 AM PT: S 150, M 142, L / HD 117 mm). OVP, MEGA holder and bus-bar boxes are GUESSES. The TinyBMS cooling plate (12.4 mm) is not modelled.
// Mounts: four M3 heat-set bosses in the floor for the pack strap plate and four M4 bosses on the top flange for
// the torso shell; the hip-yaw interface and the bolt pattern to the hip blocks are TBD (hip interface not drawn).
//
// 6S UPDATE (Craig 12:36 AM PT: the S and M 6S1P pack sits in the rear pod; Craig 3:27 AM PT: apply the height data fix): the bay heights are now
// the 6S core sets of bom/pelvis_packaging.py core6() (S 106.0, M 106.0, L and HD 145.0 mm; the HD-S 123.1 and HD-M 145.0 mm rows live in
// sim/joint_stops.py EXTRA_SIZES). At S and M the pack is NOT in the bay (it was the 4S Rapid on end, 136 mm); the pack's old
// footprint is left empty so the converter decks and the TinyBMS do not move (the rule "contents are not moved"); the S and M bay is now set
// by the TinyBMS (95 mm + 5 mm) plus the 6 mm floor. L and HD now DRAW the 6S2P Nexus (4:05 AM PT, Jade's call, the pelvis-housing item): 139 x 48 x 72 mm
// (maker page nexusbatterysystems.com/products/6s2p-p50b, bom/pelvis_packaging.py NEXUS_6S2P) standing on end, 72 mm across the bay width and 48 mm deep (the 72 mm depth cut into the approved hip relief at L),
// against the -X wall, with the two converter decks beside it exactly as at S and M (they cannot sit on top: 5 + 139 + 2 + 22.9 mm is over the 145 mm bay).
// The bay height is unchanged (145.0 mm); the TinyBMS slot was 9.3 mm wide at L and HD (spare 0.3 mm) until Craig's 4:19 AM PT call (below).
// TinyBMS SLOT (Craig's call, 4:19 AM PT): widen the L and HD slot to about 1.0 mm spare. The outer bay, the pack and the 2 mm pack-to-deck
// gap stay where they are; the gap between the two converter decks along X goes from 2.0 to 1.344 mm at L and HD, so the slot is 10.000 mm
// (spare 1.000 mm; was 9.344 / 0.344). Growing the bay instead would move its side walls, which set the shoulder pivots and the thigh strips.
//
// HD-S AND HD-M DRAWN (Craig's call, 4:19 AM PT), same rules as the other sizes (1 mm to the walls, 2 mm between contents, contents centred
// front-back, wall + 0.5 mm from the hip relief):
// HD-S: the 6S1P build of 6 x P50B (Craig 11:43 PM PT), 67.65 x 46.1 x 73.15 mm, about 450 g (ESTIMATE), in the bay, 67.65 mm across. The two
//   converter decks side by side would not fit beside it (short by 14.6 mm) and no single column of decks fits either (short by 2.5 mm), and one layer of
//   6 x 2 on top of the pack would run 2.35 mm over the TinyBMS slot. So the 12 converters stand on the 12.1 mm side, flat, in a 2 x 2 x 3
//   stack on top of the pack (33 across x 22.9 deep each): 5 + 73.15 + 2 + 3 x 12.1 + 2 x 2 = 120.45 mm against the 123.1 mm bay.
// HD-M: the Nexus 6S2P P50B on end (docs/DECISIONS.md, 6S power entry: "HD-M stands it on end in the pelvis"), 72 x 48 x 139 mm, as at L and HD.
//   Two decks side by side do not fit beside it (short by 6.15 mm, and by 0.15 mm even with every X gap at 0), and on top 5 + 139 + 2 + 22.9 =
//   168.9 mm is over the 145.0 mm bay. So all 12 converters stand on end on the 33 mm side in one 12.1 mm column between the pack and
//   the TinyBMS: 3 along Y (22.9 mm each) x 4 levels, 5 + 4 x 33 + 3 x 2 = 143.0 mm against the 145.0 mm bay; the column sits 2 mm off the rear wall.
//
// Hip relief (Craig 2026-12-10 12:15 AM PT, docs/DECISIONS.md joint-stop decisions): the front-bottom edge is cut back over
// each thigh's strip for hip flexion (sim/joint_stops.py HIP_RELIEF, sized so the shell keeps its wall + 0.5 mm over every
// content box; contents are not moved). The +Y end is the front (Jade's call). The two front floor bosses move back behind
// the relief where it reaches them (Jade's call; the strap plate is not drawn).
// openscad -D 'variant="M"' -D 'part="bay"' -o pelvis_bay_M.stl pelvis_bay.scad
// part: "bay" (printed shell with bosses), "assembly" (shell + part envelopes, render check)
variant = "M";
part    = "assembly";
sec_z   = 20;             // plan-section height for part "top"
$fn = 32;

// [name, s, H, wall_k, core-set bay height (bom/pelvis_packaging.py)]
VARIANTS = [["S", 1.00, 449, 1.0, 106.0], ["HD-S", 1.075, 483, 1.5, 123.1], ["M", 1.15, 516, 1.0, 106.0], ["HD-M", 1.225, 550, 1.5, 145.0], ["L", 1.30, 584, 1.0, 145.0], ["HD", 1.30, 584, 1.5, 145.0]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1]; H = V[2];
W = 0.191 * H;            // inner width (hip width)
D = 70 * s;               // inner depth
bay_h = V[4];
wall = 2.0 * V[3];        // printed shell wall, resin (ESTIMATE; not stress-checked)
torso_h = 0.288 * H;

rapid = [44, 43.5, 136];  // on end (SYSTEMS_SPEC s5: 136 x 44 x 43.5); S and M: the old footprint only, the 6S1P pack is in the rear pod
hds_pack = [67.65, 46.1, 73.15];   // HD-S 6S1P build, 6 x Molicel P50B, 3 x 2 grid, cells upright (bom/pelvis_packaging.py PACK_6S1P_BUILD, ESTIMATE), about 450 g
nexus = [72, 48, 139];    // Nexus 6S2P P50B 10 Ah on end: 72 across (X), 48 deep (Y), 139 high (Z); the 72 mm side lies across the bay so the 48 mm depth clears the hip relief (48 deep keeps 0.5 mm; 72 deep did not) (was the 4S3P flat, 93 x 71 x 72, until 4:05 AM PT)
// (use_rapid, true since 4:05 AM PT, is replaced by deck_layout below)
pack_in_bay = (variant == "L" || variant == "HD" || variant == "HD-S" || variant == "HD-M");   // S, M: the 6S1P pack is in the rear pod; the Rapid footprint below only keeps the decks and the TinyBMS where they were
pk = variant == "HD-S" ? hds_pack : (pack_in_bay ? nexus : rapid);
// deck layout: "beside" = two decks side by side in X beside the pack (S, M, L, HD); "top" = 2 x 2 x 3 stack on top of the pack (HD-S);
// "tandem" = all 12 converters in one 12.1 mm column, 3 along Y x 4 levels, beside the pack (HD-M)
// Craig pick 10 (2026-12-10, 5:04 PM PT, JAD-83): move the HD-S pack back toward the 120 deg hip relief. hds_pack_back = 1 draws it against the
// rear (-Y) inner wall with the same 1 mm gap as the side wall: 13.575 mm back, all the bay allows (120 deg needs 23.7 mm). The flat converter
// stack on the pack moves back only until it keeps 1 mm to the rear top bosses (4.7 mm) and overhangs the pack front by the rest (deck tray,
// for the fabricator). Default 0 until the HD-S relief cut and the joint-stop update after the bench (joint-stop numbers unchanged until then);
// docs/articulation/CHEST_AND_ARMS.md section 5.
hds_pack_back = 0;
pack_back = (variant == "HD-S" && hds_pack_back == 1) ? D / 2 - 1 - pk[1] / 2 : 0;
deck_back = (variant == "HD-S" && hds_pack_back == 1) ? min(pack_back, (D / 2 - 4) - 4.5 - 1 - (2 * 22.9 + 1) / 2) : 0;
deck_layout = variant == "HD-S" ? "top" : (variant == "HD-M" ? "tandem" : "beside");
beside = deck_layout == "beside";
deck_gap_x = (variant == "L" || variant == "HD") ? 1.344 : 2;   // between the two decks along X (Craig 4:19 AM PT: 1.344 at L and HD, was 2)
tdk = [12.1, 33, 22.9];   // converter on edge (TDK 33 x 22.9 x 12.1)
gap = 1;                  // between converter rows
tiny = [9, 65, 95];       // Enepaq TinyBMS s516 on edge: 9 thick (X), 65 deep (Y), 95 high (Z), without the cooling plate
// free slot beside the pack and converter decks (the pack, or its empty footprint, plus two decks at every drawn size)
slot_x0 = beside ? 1 + pk[0] + 2 + 2 * tdk[0] + deck_gap_x : (deck_layout == "tandem" ? 1 + pk[0] + 2 + tdk[0] + 2 : 1 + pk[0]);   // from the -X wall
slot_w  = W - slot_x0 - 1;

assert(pk[0] <= W && pk[1] <= D, "pack does not fit the pelvis footprint");
assert(!pack_in_bay || pk[2] + 5 <= bay_h, "pack taller than the bay");
// converter decks must stay inside the bay
assert(2 + 2 * tdk[1] + gap <= D, "converter rows exceed the bay depth");
assert(beside ? (1 + pk[0] + 2 + 2 * tdk[0] + deck_gap_x <= W && 5 + 3 * (tdk[2] + 2) <= bay_h)
     : deck_layout == "tandem" ? (slot_x0 <= W && 2 + 3 * 22.9 + 2 * gap <= D && 5 + 4 * 33 + 3 * 2 <= bay_h)
                 : (2 * 33 + gap <= pk[0] && 5 + pk[2] + 2 + 3 * 12.1 + 2 * 2 <= bay_h), "converter decks do not fit");   // S, M: decks stay where the 4S layout put them
assert(slot_w >= tiny[0], "TinyBMS does not fit the slot");
assert(tiny[2] + 5 <= bay_h && tiny[1] + 2 <= D, "TinyBMS does not fit the bay height or depth");
echo(str("PELVIS_BAY ", variant, " TinyBMS slot ", slot_w, " mm, spare ", slot_w - tiny[0], " mm"));
echo(str("PELVIS_BAY ", variant, " inner ", W, " x ", D, " x ", bay_h, " mm; pack ", !pack_in_bay ? "in the rear pod (6S1P)" : (variant == "HD-S" ? "6S1P build 67.65 x 46.1 x 73.15 (drawn)" : "Nexus 6S2P on end (drawn)"),
         "; decks ", deck_layout,
         "; torso height ", torso_h, (bay_h > torso_h ? " (bay taller than the torso: flagged)" : "")));

// [name, relief along the floor cx, up the front face cz, strip width from the side wall's outer face] (outer shell, mm;
// sim/joint_stops.py HIP_RELIEF; strip = wall + thigh half width + skin). HD: no relief that fits the contents gains flexion.
HIP_RELIEF = [["S", 1.0, 0.58, 29.0], ["HD-S", 4.32, 0.76, 34.08], ["M", 7.31, 2.66, 29.51], ["HD-M", 7.2, 1.27, 34.85],
              ["L", 10.46, 7.32, 30.02], ["HD", 0, 0, 35.23]];
RL = HIP_RELIEF[search([variant], HIP_RELIEF)[0]];
rcx = RL[1]; rcz = RL[2]; rstrip = RL[3];
rlen = sqrt(rcx * rcx + rcz * rcz);
// outer relief face from A (on the outer floor) to B (on the outer front face), (Y, Z); inward normal n
rA = [D / 2 + wall - rcx, -wall];
rn = rcx > 0 ? [-rcz / rlen, rcx / rlen] : [0, 1];
function relief_keep(y, z) = rcx > 0 ? rn[0] * (y - rA[0]) + rn[1] * (z - rA[1]) - wall : 1e9;
// front face (Y) of the converter decks that stand on the floor: two rows of 33 beside the pack, or HD-M's 3 x 22.9 column 2 mm off the rear wall
deck_front_y = deck_layout == "tandem" ? -D / 2 + 2 + 3 * 22.9 + 2 * gap : -D / 2 + 2 + 2 * tdk[1] + gap;
// content front-bottom corners in a strip (the 5 mm mounting zone under them counts as content), +Y front
assert(!pack_in_bay || relief_keep(pk[1] / 2 - pack_back, 0) >= 0.5, "hip relief cuts into the pack");
assert(relief_keep(tiny[1] / 2, 0) >= 0.5, "hip relief cuts into the TinyBMS");
assert(deck_layout == "top" || relief_keep(deck_front_y, 0) >= 0.5, "hip relief cuts into the converter decks");
echo(str("PELVIS_BAY ", variant, " hip-relief keep (wall-less, >= 0.5): pack ", pack_in_bay ? relief_keep(pk[1] / 2 - pack_back, 0) : 1e9,
         ", TinyBMS ", relief_keep(tiny[1] / 2, 0), ", converter decks ", deck_layout == "top" ? 1e9 : relief_keep(deck_front_y, 0)));
// front floor bosses (r 4, 5 high) behind the relief's inner face + 0.5 mm
boss_yf = rcx > 0 ? min(D / 2 - 5, rA[0] + ((wall + 0.5) - rn[1] * (0 - rA[1])) / rn[0] - 4) : D / 2 - 5;
if (pack_back > 0) echo(str("PELVIS_BAY ", variant, " pack moved back ", pack_back, " mm (rear wall), decks moved back ", deck_back, " mm, deck overhang at the pack front ", pack_back - deck_back, " mm"));
echo(str("PELVIS_BAY ", variant, " hip relief ", rcx, " x ", rcz, " mm over ", rstrip, " mm strips; front bosses at y ", boss_yf));

module relief2d() { polygon([[D / 2 + wall - rcx, -wall], [D / 2 + wall + 0.01, -wall - 0.01], [D / 2 + wall, -wall + rcz]]); }
module yz_extrude(x0, x1) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = x1 - x0) children(); }

module boss(d, h, hole) { difference() { cylinder(d = d, h = h); translate([0, 0, -0.1]) cylinder(d = hole, h = h + 0.2); } }

module bay() {
    difference() {
        union() {
            difference() {
                translate([-W / 2 - wall, -D / 2 - wall, -wall]) cube([W + 2 * wall, D + 2 * wall, bay_h + wall]);
                translate([-W / 2, -D / 2, 0]) cube([W, D, bay_h + 1]);
                // cable pass-throughs to the hip branches (left, right) and up to the torso
                for (x = [-1, 1]) translate([x * (W / 2 + wall / 2), 0, bay_h * 0.25]) cube([wall + 2, 16, 12], center = true);
            }
            // relief wall: the shell follows the relief face inward (one wall thick), closed at the strip's inner end
            if (rcx > 0) for (x = [-1, 1]) intersection() {
                yz_extrude(x > 0 ? W / 2 + wall - rstrip - wall : -W / 2 - wall, x > 0 ? W / 2 + wall : -W / 2 - wall + rstrip + wall)
                    offset(delta = wall) relief2d();
                translate([-W / 2 - wall, -D / 2 - wall, -wall]) cube([W + 2 * wall, D + 2 * wall, bay_h + wall]);
            }
        }
        if (rcx > 0) for (x = [-1, 1])
            yz_extrude(x > 0 ? W / 2 + wall - rstrip : -W / 2 - wall - 0.1, x > 0 ? W / 2 + wall + 0.1 : -W / 2 - wall + rstrip) relief2d();
    }
    // floor bosses (M3 heat-set, 4.0 mm hole) for the pack strap plate; the front pair sits behind the hip relief
    for (x = [-1, 1], y = [-1, 1]) translate([x * (W / 2 - 5), y > 0 ? boss_yf : -(D / 2 - 5), 0]) boss(8, 5, 4.0);
    // top flange bosses (M4 heat-set, 5.6 mm hole) for the torso shell
    for (x = [-1, 1], y = [-1, 1]) translate([x * (W / 2 - 4), y * (D / 2 - 4), bay_h - 8]) boss(9, 8, 5.6);
}

module contents() {
    // pack against the -X wall (HD-S, HD-M, L, HD; at S and M the pack is in the rear pod and its old footprint stays empty)
    if (pack_in_bay) color("orange") translate([-W / 2 + 1, -pk[1] / 2 - pack_back, 5]) cube(pk);
    // TinyBMS on edge in the slot, against the +X wall
    color("red") translate([W / 2 - 1 - tiny[0], -tiny[1] / 2, 5]) cube(tiny);
    // converter decks: two vertical decks of 6 converters on edge side by side beside the pack (S, M, L, HD), a 2 x 2 x 3 stack on
    // top of the pack (HD-S), or all 12 in one column, 3 along Y x 4 levels, beside the pack (HD-M)
    if (beside) {
        for (k = [0, 1], j = [0 : 2], i = [0, 1])
            color("green") translate([-W / 2 + 1 + pk[0] + 2 + k * (tdk[0] + deck_gap_x), -D / 2 + 2 + i * (tdk[1] + gap), 5 + j * (tdk[2] + 2)]) cube(tdk);
    } else if (deck_layout == "tandem") {
        // HD-M: 12 converters on end (33 high), 3 along Y (22.9 deep), 4 levels, one 12.1 mm column, 2 mm off the rear inner wall
        for (j = [0 : 3], i = [0 : 2])
            color("green") translate([-W / 2 + 1 + pk[0] + 2, -D / 2 + 2 + i * (22.9 + gap), 5 + j * (33 + 2)]) cube([12.1, 22.9, 33]);
    } else {
        // HD-S: 12 converters flat on the 12.1 mm side, 2 across (33) x 2 deep (22.9) x 3 levels, on top of the pack, centred on it
        for (k = [0, 1], j = [0 : 2], i = [0, 1])
            color("green") translate([-W / 2 + 1 + (pk[0] - (2 * 33 + gap)) / 2 + k * (33 + gap), -(2 * 22.9 + gap) / 2 - deck_back + i * (22.9 + gap), 5 + pk[2] + 2 + j * (12.1 + 2)]) cube([33, 22.9, 12.1]);
    }
}

if (part == "bay") bay();
else if (part == "top") projection(cut = true) translate([0, 0, -sec_z]) { bay(); contents(); }   // plan section sec_z mm above the inner floor
else { bay(); %contents(); }
