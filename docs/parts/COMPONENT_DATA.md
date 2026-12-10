# COMPONENT_DATA.md — sourced component data for the open TBD rows (JAD-64; checklist items 59, 60, 133)

Written 2026-12-10, about 1:00–2:00 AM PT. Closes the TBD rows of `docs/overview/SYSTEMS_SPEC.md` section 15 for: servo temperature limits, C018 idle and all-moving no-load current, jaw and neck-tilt loads, STS3032 speed against the syllable rate, Ecoflex 00-30 elongation, and the skin material rows (fatigue, steel-disc adhesion, thermal conductivity) as far as a document could be opened. **Rule used: a number appears only if the document that carries it was opened on 2026-12-10 and its URL is in section 1. Anything else is TBD.** Estimates are labeled ESTIMATE. The head CAD does not exist, so every head load is an estimate from the scaled head box and masses of the sim model (`sim/mujoco/build_model.py`) and the repo's jaw, eye and neck choices; nothing was measured. No approved spec is changed.

## 1. Sources opened (2026-12-10)

| ID | Document | URL | Used for |
| :--- | :--- | :--- | :--- |
| F1 | Feetech STS3032-C001 specification V1.0 (2 pages) | https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf | STS3032 temperature range, speed, idle and no-load current |
| F1b | Feetech STS3032 product page | https://www.feetech.cn/en/6v-45kg-magnetic-code-360-degree-serial-bus-steering-gear | rated torque 1.5 kg.cm, stall 4.5 kg.cm, operating temperature |
| F2 | Feetech STS3215 specification A/1 (2023-06-23) | https://download.kamami.pl/p1198708-STS3215-C001-20230624.pdf | STS3215 temperature range, over-heat protection, speed, currents |
| F2b | Feetech STS3215 specification A/0 (2020-03-28) | https://www.mantech.co.za/Datasheets/Products/STS3215-200620A.pdf | same part, earlier edition (idle current differs) |
| F3 | Feetech STS3250 specification A/0 (2024-01-16) | https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772424007467984928587.pdf | stock ankle servo: temperature range, over-heat protection, currents |
| F4 | Feetech ST-3215-C018 specification A/0 (2023-07-20) | https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf | C018 temperature range, over-heat protection, idle and no-load current |
| R1 | ROBOTIS e-Manual XM540-W270 | https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/ | operating temperature, Temperature Limit default, standby current |
| R2 | ROBOTIS e-Manual XM430-W350 | https://emanual.robotis.com/docs/en/dxl/x/xm430-w350/ | same |
| R3 | ROBOTIS e-Manual MX-64 | https://emanual.robotis.com/docs/en/dxl/mx/mx-64/ | same |
| S1 | Smooth-On Dragon Skin series technical bulletin (040825PA) | https://www.smooth-on.com/tb/files/DRAGON_SKIN_SERIES_TB.pdf | Dragon Skin 10 properties, useful temperature range |
| S2 | Smooth-On Ecoflex series technical bulletin | https://www.smooth-on.com/tb/files/ECOFLEX_SERIES_TB.pdf | Ecoflex 00-30 properties incl. elongation 900 % |
| S3 | Smooth-On Ecoflex 00-30 product page | https://www.smooth-on.com/products/ecoflex-00-30/ | same values (cross-check of S2) |
| S4 | Smooth-On "Will this stick to ___?" article | https://support.smooth-on.com/knowledgebase.php?article=48 | bonding guidance (no numbers) |
| P1 | Pellegrino, Coupé, Marsico 2011, Language 87(3), Table 1 | https://gwern.net/doc/cs/algorithm/information/2011-pellegrino.pdf | syllables per second by language |
| P2 | de Carvalho et al. 2016, JBR Journal of Clinical Diagnosis and Research (electrognathography of speech; open access) | https://www.omicsonline.org/pdfdownload.php?aid=76466&download=open-access-pdfs%2Felectrognathographic-analysis-of-jaw-movements-during-speech-anexploratory-study-2376-0311-1000126.pdf | jaw opening during speech, jaw speed |
| P3 | Hertrich and Ackermann 1999, ICPhS (lip-jaw coordination, 3 and 5 syllables/s) | https://www.internationalphoneticassociation.org/icphs-proceedings/ICPhS1999/papers/p14_1781.pdf | the 3 and 5 syllables/s task rates |
| P4 | Barron, Williams, Wilcox, Ho, Bartlett 2024, J Polym Sci 62:3818, DOI 10.1002/pol.20230616 | https://bartlett.me.vt.edu/wp-content/uploads/2025/09/Liquid-metal-elastomer-composites-for-water-resilient-soft-electronics.pdf | measured thermal conductivity of the unfilled Ecoflex matrix |
| P5 | Lukomiak et al. 2026, Adv Funct Mater (Texoskeletons) | https://discovery.ucl.ac.uk/id/eprint/10228988/1/Adv%20Funct%20Materials%20%202026%20%20Texoskeletons%20%20Developing%20the%20Fundament.pdf | the only elastomer cycle-to-failure counts found (pneumatic tubes; not skin fatigue) |
| P6 | Rhodes, Riegler, Thomaier, Sarria (NuSil), 35th SAMPE 2003 | https://cdn.thomasnet.com/kc/1753/doc/0000100986_70_57351.pdf | lap-shear of an addition-cure silicone adhesive on stainless steel |
| P7 | Case, White, Kramer 2015, Soft Robotics 2(2), DOI 10.1089/soro.2015.0002 (soft material characterization) | https://faboratory.mae.princeton.edu/assets/publications/journal/2015/Case%20et%20al.%20-%202015%20-%20Soft%20Material%20Characterization%20for%20Robotic%20Applications.pdf | Ecoflex 00-30 pull-to-failure and cyclic (Mullins) behaviour, qualitative |

Opened but not usable as a source: the PNAS liquid-metal paper (https://www.pnas.org/doi/10.1073/pnas.1616377114) returned HTTP 403 and PubMed Central returned a bot check, so its 0.20 W/m.K for unfilled Ecoflex 00-30 was seen only in a search excerpt and is **not** relied on; the CubeMars AK45-10 values below are copied from the repo (`cad/ak45_knee_lib.scad`, `docs/thermal/KNEE_THERMAL.md`), not re-opened here.

## 2. Servo operating temperature limits (item 59)

Case temperatures are not given; the limits are the manufacturers' operating ranges. "Protection" is the electronic over-heat trip in the document.

| Servo (where) | Operating range | Storage | Protection / limit register | Source |
| :--- | :--- | :--- | :--- | :--- |
| Feetech STS3032 (50: toes, fingers, thumbs, forearm, wrist, head yaw, eyes, jaw) | **-15 to +70 C** | -30 to +80 C | the 2-page specification lists none: **TBD** (bench: read the temperature register) | F1, F1b |
| Feetech STS3215 (elbows x2, neck tilt) | **-20 to +60 C** | -30 to +80 C | over-heat: torque output off above **70 C** (A/1); A/0 leaves the row blank | F2, F2b |
| Feetech STS3250 (4 ankles, stock) | **-20 to +60 C** | -30 to +80 C | torque off above **70 C** | F3 |
| Feetech ST-3215-C018 (historical ankle; replaced by the STS3250, `docs/DECISIONS.md` SW3) | **-10 to +60 C** | -30 to +80 C | torque off above **70 C** | F4 |
| ROBOTIS XM540-W270 (hip roll) | **-5 to +80 C** | not listed | Temperature Limit(31) default **80 C**, range 0-100 C; at the limit the overheating error is set and torque goes off if the Shutdown bit is on | R1 |
| ROBOTIS XM430-W350 (hip yaw, shoulder yaw) | **-5 to +80 C** | not listed | same register, default 80 C | R2 |
| ROBOTIS MX-64 (hip pitch, shoulder pitch and roll) | **-5 to +80 C** | not listed | Temperature Limit(11) default 80 C | R3 |
| CubeMars AK45-10 V3.0 (knees) | ambient -20 to +50 C (repo copy of the CubeMars page) | n/a | driver limit 100 C and the firmware's 83 C trigger: see `docs/thermal/KNEE_THERMAL.md`, `docs/overview/SYSTEMS_SPEC.md` 16.5 | repo |

What it means for the design (ESTIMATE of the margins; no servo case temperature has been simulated):
- Three of the five Feetech classes are rated to **60 C only**, and their protection trips at 70 C, 10 C above the rating. The skin cap is 41 C (`docs/build/PHASE0.md`) and the PCM melts at 36.5 C, so the skin cap binds first; the servo ratings are 19–29 C above it. The STS3032, which is 50 of the 71 servos counted in `docs/overview/SYSTEMS_SPEC.md` section 10, has the widest window (70 C).
- The minimum is -20 C (STS3215, STS3250) or -15 C (STS3032); the robot is an indoor, skin-on unit, so the cold side does not bind. The dock case (storage -30 to +80 C for the Feetech parts) is covered.
- Jade's call for Craig's review (a proposal; nothing is applied): the firmware should treat the operating maximum (60 C; 70 C for the STS3032) as the continuous ceiling and the 70 C protection as the last resort, and set the warn and de-rate thresholds from the bench (B-series servo temperature read-back). The thresholds are TBD.

## 3. Idle and all-moving no-load current (item 60; `docs/overview/SCALE.md` section on rail currents)

Numbers are the datasheets' average values with the servo at its stated rail, no load, +/-10 % where the datasheet says so.

| Servo | Rail | Idle (stopped) | Running, no load | No-load speed | Source |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **ST-3215-C018** | 12 V | **30 mA** | **180 mA** | 0.222 s / 60 deg (45 rpm) | F4 (5-6, 5-3, 5-2) |
| STS3250 (current ankle) | 12 V | 24 mA | 280 mA | 0.133 s / 60 deg (75 rpm) | F3 |
| STS3215 (elbow, neck) | 6 V | 21 mA (A/1) or 6 mA (A/0) | 130 mA at 6 V (150 mA at 7.4 V) | 0.238 s / 60 deg | F2, F2b (the two editions disagree on idle; the larger one is used for a bound) |
| STS3032 | 6 V | 6 mA (4.8 mA at 4.8 V) | 150 mA (125 mA at 4.8 V) | 0.09 s / 60 deg (0.10 s at 4.8 V) | F1 |
| XM540-W270, XM430-W350 | 12 V | 40 mA standby | **TBD** (not in the e-Manual page) | | R1, R2 |
| MX-64 | 12 V | 100 mA standby | **TBD** | | R3 |

Derived (arithmetic on the rows above; ESTIMATES of a sum, not measurements):
- **C018 x 4:** idle 0.120 A, all moving no load 0.720 A at 12 V.
- **STS3250 x 4 (the actual ankles):** idle 0.096 A, all moving no load 1.120 A at 12 V. The stall of 4.2 A each is unchanged in `docs/overview/SYSTEMS_SPEC.md`.
- **12 V class servo standby, current design:** 6 x 100 + 2 x 40 + 4 x 40 mA (Dynamixel) + 4 x 24 mA (STS3250) = **0.936 A**. The Dynamixel no-load running current stays TBD, so the all-moving no-load row for the 12 V rail cannot be closed.
- The `docs/overview/SCALE.md` cells "C018 idle TBD" and "C018 TBD" in the idle / all-moving rows are now answered here; those two cells were updated on 2026-12-10 (about 1:47 AM PT) to 0.120 A and 0.720 A with a pointer to this section.

## 4. Skin material data (item 133; `docs/overview/SYSTEMS_SPEC.md` section 13)

### 4.1 Manufacturer values (S1, S2, S3; all measured after 7 days at 23 C)

| Property | Dragon Skin 10 (Medium and its siblings) | Ecoflex 00-30 |
| :--- | :--- | :--- |
| Shore hardness | 10A | 00-30 |
| Tensile strength | 475 psi (3.28 MPa) | 200 psi (1.38 MPa) |
| 100 % modulus | 22 psi (0.152 MPa) | 10 psi (0.069 MPa) |
| **Elongation at break** | 1000 % | **900 %** (closes the TBD in section 13) |
| Die B tear strength | 102 pli | 38 pli |
| Specific gravity | 1.07 | 1.07 |
| Useful temperature | -65 F to +450 F (-53 C to +232 C) | same range (S2 table; S3 lists -65 / 450 F) |
| Shrinkage | < 0.001 in/in | < 0.001 in/in |
| Other | skin-safe certified; UL-94 HB; dielectric strength > 350 V/mil | skin-safe certified |

The Smooth-On bulletins call the Ecoflex line suitable for "animatronics where repetitive motion is required" (S2, qualitative) and give **no fatigue life, no adhesion value and no thermal conductivity** for either material (the text of both bulletins was searched).

### 4.2 Fatigue: TBD (no usable published number)

- The only cycles-to-failure counts found are in P5, for **pneumatic tube actuators** inflated at 0.9 s on / 0.9 s off: Ecoflex 00-30 failed after **615** cycles (**181** with 1 % thickener), Dragon Skin 10 Slow after **2028** cycles (1719 with 5 % thinner, 1631 with 10 % thinner). The loading (inflation to a burst-limited pressure, strain not stated) is not a skin stretch, so **these are not a skin fatigue life and must not be used to size the skin**; they show only that the two materials differ and that Dragon Skin 10 outlasted Ecoflex 00-30 in the same test.
- P7 reports cyclic loading of Ecoflex 00-30 (10 cycles) and the Mullins stress softening of these silicones (qualitative). No life figure.
- **Skin fatigue life at the knee, hip and shoulder: TBD, bench** (see section 7).

### 4.3 Steel-disc adhesion: TBD for Dragon Skin 10 and Ecoflex 00-30

- Smooth-On gives no number; its guidance is to bond cured silicone to other surfaces with Sil-Poxy (S4).
- An analogous published value: NuSil R31-2186, a Shore A-30 platinum addition-cure silicone adhesive, lap shear on **stainless steel** (1 in x 1 in overlap, 5 mil bond line, ASTM D-1002 method): **34 psi (SD 6) unprimed, 157 psi (SD 70) with the SP-270 silicone primer** (P6, Table 3; aluminium 28 / 225 psi, titanium 46 / 89 psi). This is a different silicone (A-30, 900 psi tensile) and a different joint (lap shear of a thin bond), so it says only that **an unprimed steel disc is a weak bond (tens of psi) and that a primer raises it about 4.6x**. It is not a pull-out rating for a disc in Dragon Skin 10 (tensile 475 psi).
- Jade's call for Craig's review (a requirement, not a part pick): the skin's steel discs are primed, mechanically keyed (holes or an undercut) and embedded, not surface-bonded. The pull-out force is **TBD, bench**; the snap-magnet pull against skin tear is already on the open list (`docs/DECISIONS.md`).

### 4.4 Thermal conductivity

- **Ecoflex (unfilled), measured 0.18 W/m.K** by transient hot wire (P4, Section 2.3; the matrix value used in its fit). The repo's generic 0.2 W/m.K for silicone rubber (`bom/knee_skin_thermal.py`, from a Shin-Etsu catalogue) is consistent with it.
- **Dragon Skin 10: TBD.** Neither the manufacturer's bulletin (S1) nor any opened published source gives it. The K3 bench item in `docs/thermal/KNEE_THERMAL.md` (cast sample, 3 mm slab) is the way to close it. A nearby silicone is not a source for Dragon Skin 10, so 0.2 W/m.K stays an assumption for it, not a datum.

## 5. Jaw, neck-tilt and eye loads; STS3032 speed against the syllable rate (item 59)

Inputs, all sourced above: STS3032 no-load speed 0.09 s per 60 deg at 6 V (F1); rated 1.5 and stall 4.5 kg.cm (F1b); English 6.19, Japanese 7.84, Mandarin 5.18 syllables per second (P1, Table 1 means; Japanese is the fastest and Mandarin the slowest of the eight languages); human mouth opening 7–18 mm in speech, mean 10.8 mm, jaw speed 128.5 / 136.6 mm/s (P2); rate-controlled tasks at 3 and 5 syllables per second (P3). Estimates: the head box (0.11 H x 0.086 H), head masses (sim model, low / mid / high), jaw plate geometry and the skin model. **Run `python bom/component_data.py` to regenerate.**

<!-- component_data.py BEGIN (generated by bom/component_data.py; do not edit by hand) -->

### Generated: lip-sync feasibility and head loads (ESTIMATES; sourced inputs are named in the text above the block)

**STS3032 speed from the Feetech specification V1.0:** 0.09 s per 60 deg at 6 V = **667 deg/s** no load, 0.10 s per 60 deg at 4.8 V = 600 deg/s. Stall 4.5 kg.cm and rated 1.5 kg.cm at 6 V (product page). The datasheet speed is a no-load speed (+/-10 %); neither Feetech document gives a torque-speed curve, so the speed under load is TBD (bench).

**Jaw angle needed (ESTIMATE).** A human mouth opens 7-18 mm in normal speech (mean 10.8 mm, de Carvalho 2016). With the gape and the hinge-to-chin lever both scaled with head size (lever 0.7 head depth, head depth 0.11 H), the angle is size-independent: **4.6 deg** peak-to-peak at the mean gape, **3.0 deg** at 7 mm, **7.7 deg** at 18 mm. A cartoon-sized mouth of 15 or 20 deg is listed as an exaggeration case.

**Speed needed.** One open-close cycle per syllable, sinusoidal: peak speed = pi x f x A(pp). Ratio to the 6 V no-load speed (667 deg/s); anything above about 0.5 is flagged because no loaded speed is published (the 0.5 bar is my ESTIMATE, not a datasheet value).

| Syllable rate (syl/s) | A(pp) 4.6 deg | A(pp) 7.7 deg | A(pp) 15.0 deg | A(pp) 20.0 deg | A(pp) 30.0 deg |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 3.00 (Hertrich 1999 task) | 43 deg/s (0.06) | 72 deg/s (0.11) | 141 deg/s (0.21) | 188 deg/s (0.28) | 283 deg/s (0.42) |
| 5.00 (Hertrich 1999 task) | 72 deg/s (0.11) | 120 deg/s (0.18) | 236 deg/s (0.35) | 314 deg/s (0.47) | 471 deg/s (0.71) **>0.5** |
| 5.18 (Mandarin (slowest mean)) | 75 deg/s (0.11) | 125 deg/s (0.19) | 244 deg/s (0.37) | 325 deg/s (0.49) | 488 deg/s (0.73) **>0.5** |
| 6.19 (English) | 89 deg/s (0.13) | 149 deg/s (0.22) | 292 deg/s (0.44) | 389 deg/s (0.58) **>0.5** | 583 deg/s (0.88) **>0.5** |
| 7.84 (Japanese (fastest mean)) | 113 deg/s (0.17) | 189 deg/s (0.28) | 369 deg/s (0.55) **>0.5** | 493 deg/s (0.74) **>0.5** | 739 deg/s (1.11) **>0.5** |

**Largest mouth the STS3032 can follow at 50 % of its no-load speed** (6 V; at 4.8 V multiply by 0.90): 20.5 deg at 5.18 syl/s, 17.1 deg at 6.19 syl/s, 13.5 deg at 7.84 syl/s.

**Cross-check against measured jaw speed.** de Carvalho 2016 measured peak mandibular speeds of 128.5 (opening) and 136.6 mm/s (closing) in speech; over the same 135 mm reference lever that is 55 and 58 deg/s, the same order as the 4.6 deg column at 3-5 syl/s above (43-72 deg/s) and below the sinusoid peak at 6-8 syl/s (89-113 deg/s), which is the conservative side for sizing.

**Command rate (repo, not a datasheet value).** The ESP32-S3 loop is 100 Hz (README), so a jaw cycle at 7.84 syl/s gets 12.8 samples; the position step is 360/4096 = 0.088 deg, which is 0.053 mm of chin travel at S (ESTIMATE lever). The SBC-to-jaw latency is TBD.

**Verdict (ESTIMATE):** speed is not the limit for a speech-sized mouth (4.6-7.7 deg pp needs 113-189 deg/s at 7.84 syl/s, 17-28 % of no load). It becomes the limit only for a cartoon mouth of 20 deg or more above about 5.3 syl/s at 50 % of no load. Torque is covered below; the skin is the open item.

#### Head inputs (ESTIMATES, from the sim model)

| Size | Head mass low / mid / high (g) | Neck link (g) | Head box d x w x h (mm) | Face servos (3 x 20 g, sourced) share of mid mass |
| :--- | :--- | :--- | :--- | ---: |
| S | 139.8 / 176.9 / 214.9 | 27.7 | 49.4 x 38.6 x 56.7 | 34 % |
| HD-S | 156.8 / 193.3 / 230.6 | 27.4 | 53.1 x 41.5 x 62.9 | 31 % |
| M | 151.9 / 189.7 / 228.4 | 28.2 | 56.8 x 44.4 x 68.9 | 32 % |
| HD-M | 173.7 / 210.4 / 247.9 | 27.6 | 60.5 x 47.3 x 75.1 | 29 % |
| L | 164.7 / 202.7 / 241.6 | 28.3 | 64.2 x 50.2 x 81.3 | 30 % |
| HD | 173.7 / 219.1 / 256.4 | 27.5 | 64.2 x 50.2 x 81.3 | 27 % |

The three STS3032 face servos are 8.0 cm3 each (23.2 x 12.1 x 28.5 mm): 22 % of the S head box volume (108 cm3) before the yaw servo, the camera, the speaker share, the LED and the eye shells. The head fit is a head-CAD check.

#### Jaw load (STS3032, 6 V; ESTIMATES)

Jaw = resin plate (at S: lever 34.6 mm, width 30.9 mm, thickness 4.0 mm; thickness scales with s, x1.5 on HD) plus a skin layer of 3.0 mm (Dragon Skin 10, 1.07 g/cm3). Torque terms: gravity with the jaw horizontal; inertia at A(pp) = 7.7 deg and 7.84 syl/s; and the skin stretch if a strip the width of the jaw, 3 mm thick, is stretched by a fraction eps across the mouth (stress taken as the 100 % modulus times eps: 22 psi Dragon Skin 10, 10 psi Ecoflex 00-30; ESTIMATE of the order of magnitude, the skin pattern at the lips is not designed).

| Size | Jaw mass (g) | Lever L (mm) | Gravity (kg.cm) | Inertia at 7.84 syl/s (kg.cm) | Skin eps 0.1 / 0.3, Dragon Skin 10 (kg.cm) | Skin eps 0.3, Ecoflex 00-30 (kg.cm) | Total at eps 0.3, DS10 vs rated 1.5 kg.cm | vs stall 4.5 kg.cm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 8.6 | 34.6 | 0.0148 | 0.0056 | 0.496 / 1.487 | 0.676 | 1.51 kg.cm = 100 % | 33 % |
| HD-S | 10.3 | 37.2 | 0.0192 | 0.0079 | 0.573 / 1.718 | 0.781 | 1.74 kg.cm = 116 % | 39 % |
| M | 12.3 | 39.8 | 0.0245 | 0.0107 | 0.655 / 1.966 | 0.894 | 2.00 kg.cm = 133 % | 44 % |
| HD-M | 14.6 | 42.3 | 0.0308 | 0.0144 | 0.744 / 2.231 | 1.014 | 2.28 kg.cm = 152 % | 51 % |
| L | 17.1 | 44.9 | 0.0383 | 0.0190 | 0.837 / 2.512 | 1.142 | 2.57 kg.cm = 171 % | 57 % |
| HD | 22.7 | 44.9 | 0.0510 | 0.0252 | 0.837 / 2.512 | 1.142 | 2.59 kg.cm = 173 % | 58 % |

The jaw's own mass is negligible (about 0.025 kg.cm of gravity and 0.011 kg.cm of inertia at M). **The skin across the mouth is what loads the servo**: a 30 % stretch of a full-width Dragon Skin 10 strip is 1.97 kg.cm at M, 131 % of the 1.5 kg.cm rated torque, and an Ecoflex 00-30 lip patch roughly halves it. Craig decided on 2026-12-10 at 1:43 AM PT that the skin crosses the mouth with a softer Ecoflex 00-30 lip patch; the re-sized jaw load, with the strain tied to the jaw travel, is in the lip-patch subsection below.

#### Neck-tilt load (STS3215, 6 V; ESTIMATES)

Static torque with the head box CoM at h/2 above the tilt axis and the neck link at 12.5 mm (build_model.py placement). Rated 4.0 kg.cm, stall 16.5 kg.cm and 252 deg/s no load at 6 V (Feetech STS3215 A/1: 0.238 s per 60 deg). Nod case = my assumption (no nod spec in the repo): +/-10 deg (20 deg pp) at 2 Hz sinusoid on top of the 45 deg static hold; skin stiffness over the neck is not included (TBD).

| Size | Head + neck mass mid (g) | CoM above axis (mm) | Static, head horizontal (kg.cm) | Static at 45 deg (kg.cm) | Nod 2 Hz 20 deg pp, total (kg.cm) | Peak nod speed (deg/s) | Margin to rated (high-mass case) | Margin to stall |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 205 | 26.2 | 0.54 | 0.38 | 0.54 | 126 | 7.5x | 30.8x |
| HD-S | 221 | 29.1 | 0.64 | 0.45 | 0.64 | 126 | 6.2x | 25.8x |
| M | 218 | 31.6 | 0.69 | 0.49 | 0.70 | 126 | 5.7x | 23.5x |
| HD-M | 238 | 34.6 | 0.82 | 0.58 | 0.84 | 126 | 4.8x | 19.7x |
| L | 231 | 37.2 | 0.86 | 0.61 | 0.90 | 126 | 4.5x | 18.4x |
| HD | 247 | 37.5 | 0.93 | 0.65 | 0.95 | 126 | 4.2x | 17.4x |

(The nod column uses the high-mass case for the torque and margins.) The STS3215 holds the head with a margin of several times its rated torque at every size; the peak nod speed is a fraction of its 252 deg/s no-load speed. This is an estimate of the head's own mass only.

#### Eye loads (2 x STS3032, 6 V; ESTIMATES)

The eye diameter is TBD (SYSTEMS_SPEC section 4). Hollow resin hemisphere, 1.2 mm wall, mass doubled for lens, LED and wiring (ESTIMATE), axis through the sphere centre with a 1 mm CoM offset allowance, 40 deg pp at 3 Hz (my assumed eye motion; no eye-motion spec exists). Eyes at the S head width (38.6 mm) cannot exceed about 16 mm each.

| Eye diameter (mm) | Mass (g) | Inertia (g.mm2) | Torque (kg.cm) | Share of 1.5 kg.cm rated |
| :--- | ---: | ---: | ---: | ---: |
| 8 | 0.29 | 3.09 | 0.00003 | 0.0022 % |
| 12 | 0.65 | 15.63 | 0.00008 | 0.0057 % |
| 16 | 1.16 | 49.41 | 0.00018 | 0.0119 % |

The eye load is friction- and backlash-limited, not inertia-limited: the gravity and inertia terms are more than a thousand times below the rated torque. The real eye load (cable drag, horn and linkage friction, skin eyelid, if any) is TBD (bench).

#### Ecoflex 00-30 lip patch (Craig's decision, 2026-12-10 1:43 AM PT): extent, jaw load and speed (ESTIMATES)

Model: the patch is a band of Ecoflex 00-30 across the mouth, of width W (the jaw width, 80 % of the head width) and thickness 3 mm (the body skin, flush). Its **free span** H_p is the vertical length of patch between the two bonded edges (upper lip line to lower lip line). When the jaw opens by the travel d, the patch stretches by d, so its strain is d / H_p. H_p is set so that the strain is **20 %** at the largest normal speech gape (18 mm human, scaled by H / 1750 mm) (Jade's call; the skin fatigue life is TBD, so a low design strain is the conservative side). The bonded scarf overlaps (10 mm at the top and the bottom, Jade's call) are added to give the overall vertical extent. The jaw's own lever, mass and inertia are as in the jaw table above.

| Size | Jaw travel at 18 mm human gape (mm) | at 10.8 mm mean (mm) | Free span H_p (mm) | Overall extent with scarves (mm) | Overall / head height | Patch width W (mm) | Thickness (mm) | Strain at the mean gape |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 4.62 | 2.77 | **23.1** | 43.1 | 76 % | 30.9 | 3 | 12 % |
| HD-S | 4.97 | 2.98 | **24.8** | 44.8 | 71 % | 33.2 | 3 | 12 % |
| M | 5.31 | 3.18 | **26.5** | 46.5 | 68 % | 35.5 | 3 | 12 % |
| HD-M | 5.66 | 3.39 | **28.3** | 48.3 | 64 % | 37.8 | 3 | 12 % |
| L | 6.01 | 3.60 | **30.0** | 50.0 | 62 % | 40.2 | 3 | 12 % |
| HD | 6.01 | 3.60 | **30.0** | 50.0 | 62 % | 40.2 | 3 | 12 % |

Jaw load and speed with the patch, at the largest speech gape (7.7 deg pp) and 7.84 syl/s. **Before** = the earlier bound, a full-width Dragon Skin 10 strip at 30 % strain. The loaded speed is an ESTIMATE from a straight line between the no-load speed (667 deg/s) and stall (torque = stall torque, speed 0); no torque-speed curve is published, so the real loaded speed is TBD (bench).

| Size | Skin torque, patch (kg.cm) | Jaw total, patch (kg.cm) | vs rated 1.5 kg.cm | vs stall 4.5 kg.cm | Before: total, DS10 strip (kg.cm) | Before vs rated | Loaded speed, patch (deg/s) | Needed at 7.84 syl/s, 7.7 deg pp (deg/s) | Needed / loaded |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 0.450 | **0.471** | 31 % | 10 % | 1.507 | 100 % | 597 | 189 | 32 % |
| HD-S | 0.521 | **0.548** | 37 % | 12 % | 1.745 | 116 % | 586 | 189 | 32 % |
| M | 0.596 | **0.631** | 42 % | 14 % | 2.001 | 133 % | 573 | 189 | 33 % |
| HD-M | 0.676 | **0.721** | 48 % | 16 % | 2.276 | 152 % | 560 | 189 | 34 % |
| L | 0.761 | **0.819** | 55 % | 18 % | 2.570 | 171 % | 545 | 189 | 35 % |
| HD | 0.761 | **0.838** | 56 % | 19 % | 2.589 | 173 % | 543 | 189 | 35 % |

Bond and transition load (the force in the patch at the design strain, carried by the scarf overlaps; 180 deg peel energy release rate G = 2 F / W, an ESTIMATE of the peel demand, not a measured bond strength):

| Size | Patch stress at 20 % (MPa) | Force in the patch (N) | Scarf shear stress (MPa) | 180 deg peel demand (N/mm) |
| :--- | ---: | ---: | ---: | ---: |
| S | 0.0138 | 1.28 | 0.0041 | 0.083 |
| HD-S | 0.0138 | 1.37 | 0.0041 | 0.083 |
| M | 0.0138 | 1.47 | 0.0041 | 0.083 |
| HD-M | 0.0138 | 1.57 | 0.0041 | 0.083 |
| L | 0.0138 | 1.66 | 0.0041 | 0.083 |
| HD | 0.0138 | 1.66 | 0.0041 | 0.083 |

<!-- component_data.py END -->

## 8. Ecoflex 00-30 lip patch: Craig's decision of 2026-12-10, 1:43 AM PT

**Decision (Craig's):** the skin crosses the mouth with a softer Ecoflex 00-30 lip patch. Applied here and in `docs/overview/SYSTEMS_SPEC.md` section 13. All sizes below are **ESTIMATES** from the scaled head box and the jaw model of section 5; there is no head CAD. The generated tables are at the end of the generated block in section 5.

### 8.1 Patch extent and thickness (tied to the jaw travel)

- **Jaw travel** is the scaled human speech gape: 18 mm human at the largest normal speech opening and 10.8 mm at the mean (de Carvalho 2016, P2), scaled by H / 1,750 mm. That gives **4.62 mm (S) to 6.01 mm (L, HD)** at 18 mm, and 2.77 to 3.60 mm at the mean. The jaw angle is 7.7 deg peak-to-peak at the 18 mm gape (4.6 deg at the mean).
- **Free span H_p** (the patch length between its two bonded edges, upper lip line to lower lip line) is set so the patch strain d / H_p is **20 %** at the 18 mm gape: **H_p = 23.1 mm (S), 24.8 (HD-S), 26.5 (M), 28.3 (HD-M), 30.0 (L and HD)**. At the mean gape the strain is 12 %. 20 % is a Jade's call for Craig's review: the skin fatigue life is TBD (section 4.2), so a low design strain is the conservative side; a shorter patch raises the strain and the jaw torque in proportion (at 30 % strain the span would be two thirds as long and the torque 1.5 times as large).
- **Thickness 3 mm**, the body-skin thickness of `docs/overview/SYSTEMS_SPEC.md` section 13, so the patch is flush with the face and has no step (Jade's call for Craig's review). A 2 mm patch would cut the jaw torque by a third but leaves a 1 mm step at the seam.
- **Width** = the jaw width, 0.8 x head width: 30.9 mm (S) to 40.2 mm (L, HD). The side edges get the same scarf as the top and bottom edges.
- **Overall vertical extent** including a 10 mm scarf at the top and the bottom: **43.1 mm (S) to 50.0 mm (L, HD)**, 62-76 % of the head box height. This is a large patch on a small face and may reach the nose or the chin; the fit is a head-CAD check (TBD).

### 8.2 Bond and transition to the Dragon Skin 10 face

- **Joint:** a **scarf** (a tapered overlap) through the 3 mm thickness over 10 mm, at the top, bottom and both sides, so the interface is a long overlap loaded mostly in shear and the thin tip of the scarf is the peel start. A butt joint is not used (Jade's call for Craig's review).
- **Bond method, from Smooth-On's support article (S4):** "Fresh platinum silicone bonds to freshly cured platinum silicone if the surface is clean"; "Bonding cured silicone to silicone ... use Sil-Poxy, a silicone adhesive. Ordinary glues and epoxies will not reliably hold cured silicone." Both Ecoflex and Dragon Skin are platinum-cure silicones (S1, S2). Preferred: cast the patch against the freshly cured Dragon Skin 10 face (or cast the face against the cured patch). If both are already cured, bond with Sil-Poxy. No bond-strength number is given by Smooth-On for either route: **TBD, bench B41**.
- **Load on the bond (ESTIMATE):** at the 20 % design strain the patch stress is 0.0138 MPa and the force in the patch is **1.28 N (S) to 1.66 N (L, HD)**. Spread over a 10 mm scarf the shear stress is 0.0041 MPa (0.6 psi); the 180 deg peel demand G = 2 F / W is 0.083 N/mm. These are small next to the 34 psi (unprimed) lap shear of a different silicone on steel (P6), but that is a different joint, so it is not a bond rating.

### 8.3 Re-sized jaw load and speed with the patch

At the largest speech gape (7.7 deg pp) and 7.84 syl/s (the generated table in section 5):

| Size | Jaw total with the patch (kg.cm) | vs rated 1.5 kg.cm | Before (full-width Dragon Skin 10 strip, 30 % strain) vs rated |
| :--- | ---: | ---: | ---: |
| S | 0.471 | 31 % | 100 % |
| HD-S | 0.548 | 37 % | 116 % |
| M | 0.631 | 42 % | 133 % |
| HD-M | 0.721 | 48 % | 152 % |
| L | 0.819 | 55 % | 171 % |
| HD | 0.838 | 56 % | 173 % |

- The patch brings the jaw **under the 1.5 kg.cm rated torque at every size** (31-56 %), where the earlier Dragon Skin 10 bound was 100-173 % of rated. It is 10-19 % of the 4.5 kg.cm stall.
- **Speed:** the required peak speed is unchanged (the jaw angle and the syllable rate do not change): 189 deg/s at 7.84 syl/s and 7.7 deg pp, 113 deg/s at the mean gape. With a straight-line torque-speed ESTIMATE (no-load speed to stall) the loaded speed is **597 deg/s (S) to 543 deg/s (HD)**, so the need is 32-35 % of the loaded speed (it was 43-67 % with the Dragon Skin 10 strip). No torque-speed curve is published; the real loaded speed is TBD (bench). **Speed is not the limit.**
- The patch is softer, so the jaw's closing is helped less by any skin spring-back; the model has no skin spring-back term in either direction, so this is not counted.

### 8.4 Bench test for patch cycling and bond peel

Procedure **B41** in `docs/BENCH_PROCEDURES.md` (appended). In short: (a) cycle a cast patch coupon, and a coupon with the scarf joint, between 0 and the design strain (20 %) at 7.84 Hz for a set number of cycles, and look for cracks, whitening, softening and bond-edge lifting; (b) 180 deg peel of the scarf joint, Dragon Skin 10 to Ecoflex 00-30, for the two bond routes (fresh-on-fresh and Sil-Poxy). Pass values are proposals until a fatigue or peel figure is published.

### 8.5 For the fabricator

- Ecoflex 00-30 for the patch: about 2-4 g per robot (the patch is 3 mm thick over the extent above), inside the skin kit's waste allowance; no separate purchase is needed unless the skin kit runs short. Sil-Poxy, if the cured-to-cured route is used: TBD part quantity and price (not priced).
- Make the coupons for B41 from the same batches and cure schedule as the skin; record the bond route.

## 6. Open items that stay TBD

| Item | Why it stays TBD | Closed by |
| :--- | :--- | :--- |
| STS3032 over-heat protection threshold | the 2-page specification has no protection table | bench: read temperature and fault registers |
| Dynamixel no-load running current (XM540, XM430, MX-64) | not on the e-Manual pages opened | bench, or the ROBOTIS performance graphs |
| STS3032 speed under load | the datasheet gives a no-load speed only | bench: jaw dummy with the real skin |
| Skin fatigue life (Dragon Skin 10, Ecoflex 00-30) | no usable published number (section 4.2) | bench: cycle a 3 mm strip at the skin's real strain |
| Steel-disc pull-out in Dragon Skin 10 / Ecoflex 00-30 | no published number (section 4.3) | bench: pull test with the chosen primer |
| Dragon Skin 10 thermal conductivity | no source (section 4.4) | `docs/thermal/KNEE_THERMAL.md` K3 |
| Head mass, CoM, jaw and eye geometry | the head is not drawn | head CAD |
| Eye diameter, LED, lens | unchanged (SYSTEMS_SPEC section 4) | head CAD |
| Jaw update rate and SBC-to-jaw latency | no spec | firmware and bench |
| Mouth skin pattern | **decided by Craig, 2026-12-10 1:43 AM PT: a softer Ecoflex 00-30 lip patch** (section 5, lip-patch subsection). Patch cycle life and bond peel strength stay TBD | bench B41 |

## 7. Jade's calls for Craig's review, needs Craig, for the fabricator

**Jade's calls for Craig's review (nothing applied to an approved spec):**
1. Treat each servo's operating maximum as its continuous ceiling and the 70 C protection as the last resort (section 2).
2. Skin discs are primed, keyed and embedded, not surface-bonded (section 4.3).
3. Model the jaw load with the skin stretch included, since the skin, not the jaw's mass, loads the servo (section 5).

**Needs Craig:** nothing on the mouth skin. The choice (relief slit, softer Ecoflex 00-30 lip patch, or free span) was **decided by Craig on 2026-12-10 at 1:43 AM PT: the skin crosses the mouth with a softer Ecoflex 00-30 lip patch** (section 5, lip-patch subsection, and section 8).

**For the fabricator:** bench the STS3032 loaded speed on a jaw dummy; read the servo temperature and fault registers; run the skin cycle test and the disc pull test of section 6; ask the skin material supplier for a Dragon Skin 10 thermal conductivity if a datasheet exists (not contacted by this job).
