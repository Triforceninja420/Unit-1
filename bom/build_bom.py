"""Unit-1 bill of materials as data.

Add rows with add(); python3 bom/build_bom.py regenerates docs/BOM.md and docs/BOM.csv (and any extra CSV paths given
on the command line). Each row has quantities for S, M, L and HD, a pack size and price (pro-rata cost is the subtotal;
whole-pack cost is the closer figure for one robot), a source link and a status: selected, stand-in, option or TBD.
The docs are generated: do not edit them by hand. test/test_bom.py checks they are current.
"""
import csv, math
D="2026-12-09"
SIZES=["S","M","L","HD"]; SC=[1.0,1.15,1.30,1.30]
CAT_ORDER=["servos","power/electrical","harness","brain/audio/sensors","thermal","skin+snaps","frame material","metal/pins/fasteners","dock"]
rows=[]
def add(cat,item,model,q,unit,pack_qty,pack_price,url,status,note="",variant="common"):
    rows.append(dict(cat=cat,item=item,model=model,q=[round(x,3) for x in q],unit=unit,pack_qty=pack_qty,pack_price=pack_price,
        unit_price=round(pack_price/pack_qty,4),url=url,status=status,note=note,variant=variant))
same=lambda n:[n]*4
sc=lambda n:[n*s for s in SC]
R_WEB="https://en.robotis.com/shop_en/item.php?it_id="
rob_note="ROBOTIS web shop page returned 503 'shop migration' (offline 2026-12-10 00:00 KST to 12-14 09:00 KST) when re-checked today; price is the 2026-12-09 snapshot already in the repo, not re-fetched."
# ---- servos
add("servos","Hip pitch/roll + shoulder pitch/roll (8)","Dynamixel MX-64AT",same(8),"ea",1,369.90,R_WEB+"902-0098-000","selected",rob_note+" Listed out of stock at web shop. ROBOTIS America (fetched today) $425.39, Sold out: https://robotis.us/products/dynamixel-mx-64at")
add("servos","Knees (2)","Dynamixel MX-64AT",same(2),"ea",1,369.90,R_WEB+"902-0098-000","selected","MX-64AT at every size: the straighter stance plus spring assist clear the one-leg stall check (SIM_RESULTS s1 and s7), so the MX-106T is not needed.")
add("servos","Knees (2) - MX-106T OPTION, not in totals (sim says not needed)","Dynamixel MX-106T",[0,2,2,2],"ea",1,589.90,R_WEB+"902-0061-000","option, not needed",rob_note+" Kept for reference only: $589.90 is the web-shop price passed from the parent. ROBOTIS America (fetched today) $678.39, Sold out: https://robotis.us/products/dynamixel-mx-106t",variant="OPT")
add("servos","Hip yaw + shoulder yaw (4)","Dynamixel XL430-W250-T",same(4),"ea",1,23.90,R_WEB+"902-0135-000","selected",rob_note+" Web shop lead time 20-40 days per repo. ROBOTIS America $27.50 Sold out: https://robotis.us/products/dynamixel-xl430-w250-t")
add("servos","Ankle pitch/roll (4)","Feetech ST-3215-C018 (12 V)",same(4),"ea",1,29.99,"https://shop.babsco.com/products/feetech-sts3215-c018-30kg-high-torque-smart-servo-12v","selected","Part selected in repo; vendor (BABSCO, in stock) is my pick. Cheaper listing: ZennixTek $25.00 https://www.zennixtek.com/products/feetech-st-3215-c018-servo-motor")
add("servos","Elbows x2 + neck tilt x1","Feetech STS3215 C001 (6-7.4 V)",same(3),"ea",1,26.99,"https://shop.babsco.com/products/feetech-sts3215-c001-19-5kg-standard-smart-servo-7-4v","selected","Repo says 'STS3215 at 6 V'; C001 is the 4-7.4 V variant. Vendor my pick, in stock.")
add("servos","Toes, fingers, thumbs, forearm/wrist, head yaw (47) + eyes x2 + jaw x1 = 50","Feetech STS3032 (ST-3032-C001)",same(50),"ea",1,36.99,"https://shop.babsco.com/products/feetech-sts3032-c001-4-5kg-single-shaft-compact-smart-servo-6v","selected","Repo count 50 matches your brief (47 frame + 3 face). Vendor my pick, in stock; other listings $39 (ZennixTek).")
# ---- power
add("power/electrical","Battery pack 4S1P 5.0 Ah LiPo","Turnigy Rapid 4S 5000mAh 100C XT90",same(1),"ea",1,36.76,"https://hobbyking.com/turnigy-rapid-5000mah-4s-14-4v-100c-lipo-battery-pack-w-xt90-connector.html","stand-in, not selected","Cells not selected in repo. Page: 490 g, 136x44x43.5 mm (repo budget 327-480 g, 206-288 cm3) - 10 g over budget high end. In stock. Price $36.76 USD from the page on 2026-12-09 (an earlier fetch returned HTTP 403 and an earlier price of $25.99 was not reproduced; see the price verification log).")
TDK="https://www.newark.com/tdk-lambda/i6a4w020a033v-001-r/dc-dc-converter-3-3v-to-40v-20a/dp/81Y1493"
TDKDS="https://product.tdk.com/system/files/dam/doc/product/power/switching-power/dc-dc-converter/specification/i6a4w_spec.pdf"
CONV="TDK-Lambda i6A4W020A033V-001-R (9-53 V in, 3.3-15 V adjustable out, 20 A, 15 g, 33 x 22.9 x 12.1 mm)"
add("power/electrical","DC-DC converters, one per branch, no paralleling: 12 V servo branches x4 (left leg, right leg, left arm, right arm; trimmed to 11.5 V), 6 V servo branches x5 (left hand pack, right hand pack, left toes+arm, right toes+arm, head and face; trimmed to 6.0 V), SBC branch x1 (trimmed to 12.0 V)",CONV,same(10),"ea",1,43.89,TDK,"stand-in, not selected","Newark price at 10+ ($43.94 at 1+); 'available to order', manufacturer lead time 22 weeks (OnlineComponents quotes 30 weeks, stock 0): LONG LEAD. Datasheet ("+TDKDS+"): output tolerance +/-4 % over all input, load and temperature to end of life; trim resistor Rup = 0.6 x 36500 / (Vo - 2.59) - 511 ohm (12 V: 1.82 kohm in the datasheet table); not internally fused, input fuse max 30 A; parallel operation not possible; Vin > Vo, operating input 10 V min. Replaces Pololu D24V150F12/F6 (fixed 12 V +/-4 % exceeds the XL430 12.0 V max; D24V150F12 minimum operating voltage 14.5 V, 15.2 V at 15 A, above the 12.5 V pack cutoff).")
add("power/electrical","Converter trim resistors Rup, 0.1 % (1.95 kohm x4 for 11.5 V, 1.82 kohm x1 for 12.0 V, 5.90 kohm x5 for 6.0 V)","(TBD - not priced)",same(0),"ea",1,0,"","unpriced","TBD - guidance: 0.1 % thin-film, <= 25 ppm/C, 0603 or axial, soldered between TRIM and Vout(-) as close to the module as possible (datasheet recommendation 1).")
add("power/electrical","Converter input/output capacitors (per datasheet typical application circuit)","(TBD - not priced)",same(0),"ea",1,0,"","unpriced","TBD - guidance: datasheet typical circuit shows Cin 22 uF and Cout 100 uF + 0.1 uF + 22 uF (low-ESR, rated >= 25 V on the input); check the PDF before ordering.")
add("power/electrical","Logic 5 V converter (battery to the ESP32-S3 DevKitC-1 5 V pin; IMU on the board's 3.3 V)","Pololu D36V28F5 (5 V, 3.2 A typ., #3782)",same(1),"ea",1,31.95,"https://www.pololu.com/product/3782","stand-in, not selected","Jade's call for Craig's review (replaces the Pololu D24V50F5 stand-in, $32.95). Requirement: 5 V +/-5 %, >= 1 A, input 12.5-16.8 V, output current limit. Pololu page (fetched 2026-12-09): $31.95, status 'Rationed (Active and Preferred)', input 5.3-50 V, 5 V with 4 % accuracy, 2.5-4 A typical continuous depending on input voltage, reverse-voltage, over-current, short-circuit and over-temperature protection, 17.8 x 20.3 x 8.8 mm. This converter is the battery-to-5 V supply for the DevKit 5 V pin; it does not sit between the 3.3 V S3 and the servo buses. The D24V50F5 page shows no stock count in its page text; a separate check on 2026-12-09 reported 162 in stock, so the earlier 'backorder' note was wrong.")
add("power/electrical","Main DC contactor >=100 A (E-stop)","Albright SW80 100/125 A SPST-NO (coil voltage selectable)",same(1),"ea",1,74.00,"https://tecknowledgey.com/product/albright-sw80/","stand-in, not selected","Contactor not selected in repo. $74.00 listed; coil voltage chosen at order. Interrupt rating TBD in repo. Another seller's SW80-832PL was Sold out.")
add("power/electrical","E-stop mushroom switch (NC, latching, in contactor coil loop)","22 mm latching E-stop 1NO+1NC",same(1),"ea",1,9.99,"https://belmontwarehouse.com/products/emergency-stop-push-button-switch-red-mushroom-cap-22mm-1no-1nc-ac-600v-10a","stand-in, not selected","Contact AC-rated 10 A; used only in the contactor coil loop.")
add("power/electrical","Overvoltage cut-off on each 12 V servo branch output (left leg, right leg, left arm, right arm), trip set to 12.0 V by bench measurement","PN Labs Protect (5-30 V OVC, 25 A)",same(4),"ea",1,24.99,"https://pnlabs.ca/shop/protect-5-30v-dc-power-protection-module","stand-in, not selected","Page: adjustable OVC 5-30 V, 25 A, accuracy 3 % or better with a high-tolerance resistor, OVC Res = (OVC - 1.95) / 2.89 kohm (12.0 V = 3.48 kohm); auto-recovers 0.5-1 V below the limit. The 3 % band overlaps the converter worst case, so set the trip by measurement (SYSTEMS_SPEC s11). USD price read from page JSON (CAD $34.99 also listed).")
add("power/electrical","Main fuse 100 A","Littelfuse MEGA 32 V 100 A (70-5101)",same(1),"ea",1,5.91,"https://www.electricalhub.com/littelfuse-mega-fuses","stand-in, not selected","In stock.")
add("power/electrical","MEGA fuse holder (main)","Littelfuse MEGA fuse holder",same(1),"ea",1,11.99,"https://www.fusetaps.com/shop/","stand-in, not selected","")
FUSE="https://www.12voltpower.com/product/littelfuse-ato-blade-fuses-32vdc/"
add("power/electrical","Blade fuse 3 A (logic converter in/out x2)","Littelfuse ATO 0287003",same(2),"ea",1,0.25,FUSE,"estimate","Listing says 'from $0.25' for 1-40 A; per-rating price not isolated.")
add("power/electrical","Blade fuse 5 A (SBC branch out, head-and-face 6 V input)","Littelfuse ATO 0287005",same(2),"ea",1,0.25,FUSE,"estimate","Listing says 'from $0.25' for 1-40 A; per-rating price not isolated.")
add("power/electrical","Blade fuse 7.5 A (SBC input, 6 V toes+arm inputs x2, 6 V sub-branches x4)","Littelfuse ATO 0287075",same(7),"ea",10,3.40,"https://www.electricalhub.com/littelfuse-ato75-ato-fast-acting-blade-fuses","stand-in, not selected","10-pack $3.40.")
add("power/electrical","Blade fuse 10 A (12 V arm in/out x4, head-and-face 6 V out)","Littelfuse ATO 0287010",same(5),"ea",1,0.25,"https://www.lvelectronics.com/details/item?itemid=LITTELFUSE+0287010.PXCN","stand-in, not selected","")
add("power/electrical","Blade fuse 15 A (6 V hand-pack inputs x2, 6 V toes+arm outputs x2)","Littelfuse ATO 0287015",same(4),"ea",1,0.25,FUSE,"estimate","Listing says 'from $0.25' for 1-40 A; per-rating price not isolated.")
add("power/electrical","Blade fuse 20 A (12 V leg in/out x4, 6 V hand-pack outputs x2)","Littelfuse ATO 0287020",same(6),"ea",10,2.05,"https://www.wirecare.com/products/lf-0287020-pxcn-littelfuse-ato-20a-32v-blade-fuse-yellow-10-piece-pack","stand-in, not selected","10-pack $2.05.")
add("power/electrical","Blade fuse blocks, 6 circuit, 30 A per circuit / 100 A per block, 32 V DC (2 input blocks, 3 output blocks)","Blue Sea 5025",same(5),"ea",1,43.69,"https://powerwerx.com/blue-sea-5025-6circuit-fuse-block","stand-in, not selected","Page: '100 Amp max per block, 30 Amp max per circuit', 32 V DC. All 26 blade fuses are <= 20 A, inside the circuit rating; per-block sums 60-83 A (SYSTEMS_SPEC s11).")
add("power/electrical","Battery distribution bus bar (feeds the 11 converter input fuses)","(TBD - not priced)",same(0),"ea",1,0,"","unpriced","TBD - guidance: >= 100 A continuous, >= 32 V DC, tin-plated copper, >= 11 outputs or two bars, insulated cover, M5 or 10-32 studs.")
# ---- harness
FT=lambda m:[m*2*s/0.3048 for s in SC]
W="Run lengths from repo commit ce91435 (SYSTEMS_SPEC s11 'assumed run lengths', one conductor); x2 for return conductor (my assumption, repo copper mass counts one conductor), x scale s. "
W="Run lengths are my estimate for the branch architecture (SYSTEMS_SPEC s11): 0.3 m per converter input run and 0.3 m per output run, one conductor, x2 for the return conductor, x scale s; they are not in the repo. "
add("harness","Main feed 2 AWG silicone (0.8 m)","Geo Eco Systems 2 AWG ultra-flex silicone",FT(0.8),"ft",1,8.25,"https://geoecosystems.com/product/2-awg-battery-cable","estimate","Run length from repo (SYSTEMS_SPEC s11 'assumed run lengths', one conductor); x2 for return conductor (my assumption, repo copper mass counts one conductor), x scale s. Sold by the foot.")
add("harness","8 AWG branch wire: 12 V leg in/out (2 x 1.2 m) + 6 V hand-pack outputs (2 x 0.6 m) = 3.6 m","Powerwerx 8 AWG silicone, 25 ft",FT(3.6/2),"ft",25,52.84,"https://powerwerx.com/silicone-wire-8-awg-25-ft-black","estimate",W+"Priced pro-rata from the 25 ft spool ($52.84).")
add("harness","10 AWG branch wire: 12 V arm in/out (2 x 1.2 m), 6 V hand-pack inputs and toes+arm outputs (4 x 0.6 m), head-and-face in/out (1.2 m) = 6.0 m","Powerwerx 10 AWG silicone, 25 ft",FT(6.0/2),"ft",25,25.37,"https://powerwerx.com/silicone-wire-10-awg-25-ft-black","estimate",W+"Pro-rata from the 25 ft spool.")
add("harness","12 AWG branch wire: toes+arm 6 V inputs (2 x 0.6 m), sub-branches, SBC in/out (1.2 m), logic in/out (1.2 m) = 3.6 m","Powerwerx 12 AWG silicone, 25 ft",FT(3.6/2),"ft",25,17.59,"https://powerwerx.com/silicone-wire-12-awg-25-ft-red","estimate",W+"Pro-rata from the 25 ft spool.")
add("harness","Joint sensor / signal wire 32 AWG PTFE, silver-plated copper, 100 ft spool","Alpha Wire 2840/7",same(0),"ft",100,99.39,"https://www.govolition.com/product/V8-AW-2840%2F7-BK005","unpriced","TBD - guidance: quantity unknown because the repo has not fixed the joint-sensor type or conductor count. Sourced reference price $99.39 per 100 ft spool (govolition.com page fetched 2026-12-09; volume tiers $91.74 and lower). Any 32 AWG, 7-strand, PTFE (or equivalent 150 C, >= 0.15 mm OD jacket-thin) insulated wire is acceptable. Excluded from totals.")
add("harness","Dynamixel MX-64AT 3-pin (Molex-style) TTL cable, 100 mm, 10-pack, x2 packs (chain jumpers between MX-64ATs and from the controller)","ROBOTIS Robot Cable-3P 100 mm (SKU 903-0075-000)",[2,2,2,2],"pack",1,16.33,"https://robotis.us/products/robot-cable-3p-100mm-10pcs","stand-in, not selected","$16.33 per 10-pack on the ROBOTIS America page (fetched 2026-12-09); the page shows SOLD OUT. Quantity 2 packs is an estimate (10 MX-64ATs, two ports each, plus spares); the daisy-chain topology is not fixed in the repo. 60 mm and 200 mm variants exist (not fetched today).")
add("harness","Feetech 3-pin TTL servo cable, 5264-style both ends, 200 mm (one per Feetech servo: 57 = 50 STS3032 + 3 STS3215 + 4 ST-3215-C018)","FEETECH DZ-XC00-0186 (200 mm)",same(57),"ea",1,2.49,"https://shop.babsco.com/products/feetech-3-pin-ttl-servo-cable-5264","stand-in, not selected","$2.49 each, in stock at BABSCO (page fetched 2026-12-09). A 400 mm variant (DZ-XC00-0672) exists for longer runs; its price was not isolated, so the 200 mm part is used for every size. Longer runs at M/L/HD may need 400 mm cables: TBD.")
add("harness","Dynamixel XL430-W250-T JST EHR-03 housings + SEH-001T-P0.6 contacts for the molex-to-JST hybrid cables (4 XL430s, 2 ports each) and any cable you crimp yourself","JST EHR-03 + SEH-001T-P0.6 (Digi-Key 455-1001-ND family)",same(0),"lot",1,0,"","unpriced","TBD - guidance: the Digi-Key page returned HTTP 403 to the fetch, so no price is quoted. XL430 uses JST EHR-03 (3-pos, 2.5 mm pitch) housings with SEH-001T-P0.6 crimp contacts; buy >= 20 housings and >= 60 contacts (spares), plus a crimp tool for SEH-001T-P0.6 (the contact's JST datasheet names the applicable tool). Alternative: the ROBOTIS Robot Cable-X3P 180 mm 10-pack ($21.85 in this BOM) already carries JST ends. Mixed MX-64 (Molex 3-pin) and XL430 (JST) chains need one hybrid cable or an in-line Molex-to-JST adapter: TBD, not a stock ROBOTIS part number verified today.")
add("harness","Ring lugs 2-12 AWG tinned copper + adhesive heat-shrink kit (battery, contactor, bus bar, main feed, branch ends)","Nilight 150-pc copper wire lugs and heat-shrink kit (2-10 AWG)",same(1),"kit",1,18.99,"https://www.nilight.com/products/nilight-150pcs-copper-wire-lugs-and-heat-shrink-tubing-2-4-6-8-10-awg-heavy-duty-battery-terminal-crimp-connectors-70-pcs-copper-lugs-80-pcs-3-1-heatshrink-tubing-assortment-kit-2-years-warranty","stand-in, not selected","$18.99 on the Nilight page (fetched 2026-12-09): the page shows SOLD OUT. Also needs a hydraulic or hammer crimp tool for 2 AWG lugs (tool excluded from the BOM). Any equivalent kit that includes 2 AWG and 8, 10 and 12 AWG lugs works.")
add("harness","Heat-shrink assortment for signal wire and servo joints (3:1 adhesive-lined preferred)","SparkFun Heat Shrink Kit",same(1),"kit",1,10.95,"https://www.sparkfun.com/heat-shrink-kit.html","stand-in, not selected","$10.95 in stock on the SparkFun page (fetched 2026-12-09). Any assortment with 1.5-12 mm sizes at 2:1 or 3:1 works.")
add("harness","Battery / contactor / bus-bar connectors: XT150 pairs (pack pigtail to contactor, contactor to bus bar, dock charge path)","AMASS XT150 male+female pair",same(3),"pair",1,2.00,"https://spintend.com/products/amass-xt150-connector-male-and-female","stand-in, not selected","$2.00 per pair, Add to Cart live on the Spintend page (fetched 2026-12-09). Count of 3 pairs is an estimate. The battery stand-in ships with XT90; replace it with an XT150 pigtail because the stall bound is 102.7 A (an XT90-class connector is not claimed in this repo to carry it).")
# ---- brain / audio / sensors
add("brain/audio/sensors","Onboard SBC (Jetson Nano class)","NVIDIA Jetson Orin Nano Super Developer Kit (8 GB)",same(1),"ea",1,399.00,"https://www.sparkfun.com/nvidia-jetson-orin-nano-developer-kit.html","stand-in, not selected","Jade's call for Craig's review: the Jetson Orin Nano Super Developer Kit 8 GB (SparkFun DEV-22098; module and carrier in one board) is the priced stand-in; power modes 7 W, 15 W, 25 W and MAXN SUPER; about 2.1 A at 25 W from 12 V. Power: DC jack 9-20 V, 4.2 A max (NVIDIA Jetson Orin Nano Developer Kit Carrier Board Specification s1.2 and Table 5-2 DCJ_IN, quoted by NVIDIA staff at https://forums.developer.nvidia.com/t/power-supply-for-jetson-orin-nano/362326); fed from its own 12.0 V converter branch, not from 5 V. In stock. OPEN: the SBC-to-S3 link would share the S3's native USB (GPIO 19 and 20) with the console because all three UARTs are on servos; the firmware decision is TBD. Micro Center $349.99 in-store only.")
add("brain/audio/sensors","Dynamixel half-duplex bus buffer (one per robot; 3.3 V S3 UART to the single-wire TTL data line)","TI SN74LVC2G241DCUR (dual buffer, 3-state, VSSOP-8)",same(1),"ea",1,0.526,"https://www.ti.com/product/SN74LVC2G241","stand-in, not selected","Jade's call for Craig's review, following the ROBOTIS TTL reference circuit (XL430-W250 e-Manual, TTL Communication). TI page (fetched 2026-12-09): ACTIVE, 1.65-5.5 V supply, inputs accept 5.5 V, VSSOP (DCU) 8 pin package listed. Price about $0.526 each at 1-99 as read from TI by a separate check; it was not on the fetched page text and stock status was conflicting, so the price is UNVERIFIED. Run at VCC 3.3 V and move the RX-side pull-up to 3.3 V. OPEN: ROBOTIS states the circuit is designed for a 5 V or 5 V-tolerant MCU and says to use a level shifter otherwise; the 3.3 V drive level on the data line needs a bench scope check (BENCH_PROCEDURES B17); if it fails, use a level shifter. Direction pin: DXL_DIR on GPIO 12.")
add("brain/audio/sensors","Camera module (CSI, to the SBC; mounted on the brow above the eyes)","Arducam IMX219 B0191 fixed focus (SparkFun SEN-28170)",same(1),"ea",1,19.95,"https://www.sparkfun.com/arducam-imx219-visible-light-fixed-focus-camera-module-for-nvidiar-jetson-agx-orin-orin-nano-orin-nx.html","stand-in, not selected","Jade's call for Craig's review. SparkFun page (fetched 2026-12-09): $19.95, in stock; Sony IMX219 8 MP, 3.04 mm lens, 62.2 degree diagonal field of view, IR-cut filter, MIPI CSI-2 on a 15-pin ribbon; page notes it is designed for NVIDIA Jetson developer kits. Mass about 5 g (separate check; not on the page; not added to the mass budget). Mount: on the brow above the eyes behind the existing eye design; the head is not drawn, so the fit is TBD. INCOMPATIBILITY: its 15-pin ribbon needs the Arducam CB014 15-to-22-pin cable for the dev kit's 22-pin CSI connector (next row). Power draw TBD (not in the SBC budget).")
add("brain/audio/sensors","Camera cable, 15-pin to 22-pin CSI adapter (one)","(TBD - not priced) Arducam CB014",same(0),"ea",1,0,"","unpriced","TBD - guidance: Arducam CB014 15-to-22-pin CSI cable (named by a separate check; price not fetched), length to reach from the brow to the SBC in the torso (about 150-250 mm, an estimate), 0.5 mm FFC; confirm the pitch against the dev kit CSI connector before ordering.")
add("brain/audio/sensors","Motion controller","Espressif ESP32-S3-DevKitC-1-N8R8",same(1),"ea",1,14.25,"https://www.viridisflame.com/productdetail/esp32-s3-devkitc-1-n8r8","stand-in, not selected","Repo locks the S3 DevKitC-1 family; DigiKey N8 listing is obsolete, Adafruit 'no longer stocked'. This vendor ships from $40 (not included).")
add("brain/audio/sensors","IMU (MPU-6050-class, I2C 0x68)","Adafruit MPU-6050 6-DoF STEMMA QT (3886)",same(1),"ea",1,12.95,"https://www.adafruit.com/product/3886","stand-in, not selected","$12.95 on the Adafruit page (fetched 2026-12-09); the page shows Out of stock (it also links to DigiKey). The part is chosen because firmware/src/balance_controller.cpp writes the MPU-6050 registers 0x6B, 0x1B and 0x1C at address 0x68; the BNO055 used in an earlier draft of this BOM has a different register map and address (0x28) and would fail the firmware's IMU init.")
add("brain/audio/sensors","Chest speaker drivers (>=2)","Adafruit 40 mm 4 ohm 5 W speaker (3968)",same(2),"ea",1,4.95,"https://www.adafruit.com/product/3968","stand-in, not selected","In stock. Driver count 2 = repo minimum.")
add("brain/audio/sensors","Speaker amplifier (one per driver)","Adafruit MAX98357A I2S 3 W amp (3006)",same(2),"ea",1,5.95,"https://www.adafruit.com/product/3006","stand-in, not selected","Amplifier TBD in repo.")
add("brain/audio/sensors","IR receiver on robot (x2)","Adafruit TSOP38238 (157)",same(2),"ea",1,1.95,"https://www.adafruit.com/product/157","stand-in, not selected","Receiver count TBD in repo; 2 assumed.")
add("brain/audio/sensors","Eye pupil LEDs (2 eyes; 5-pack)","Adafruit NeoPixel Diffused 5 mm (1938)",same(1),"pack",1,4.95,"https://www.adafruit.com/product/1938","stand-in, not selected","Adafruit page shows Out of stock today. LED part TBD in repo.")
add("brain/audio/sensors","Eye clear lenses (2) over LED","clear cast-acrylic half-sphere cabochon",same(0),"ea",1,0,"https://plasticsco.co.uk/products/cast-acrylic-clear-8mm-to-38mm-dia-for-decorative-items-craft-projects","unpriced","TBD - guidance: eye aperture diameter is not fixed in the repo. Buy 2 plus 2 spares, optically clear cast acrylic (PMMA) half-sphere, diameter = the eye socket opening in the head cad (measure the printed head); available in 8-38 mm in multi-packs. The only sourced listing found (plasticsco.co.uk) is priced in GBP, so no USD price is claimed.")
add("brain/audio/sensors","Dynamixel TTL cables (chain of 14; 2 x 10-pack)","ROBOTIS Robot Cable-X3P 180 mm (10 pcs)",same(2),"pack",1,21.85,"https://robotis.us/products/robot-cable-x3p-180mm-10pcs","stand-in, not selected","Adapter cables TBD in repo; X3P fits XL430 (JST); MX-64 3-pin Molex cables not priced. Sold out at ROBOTIS America today; web shop 903-0249-000 not re-fetched.")
# ---- thermal
add("thermal","PCM brick, 429 g","PureTemp 37X (repo says PureTemp 37)",same(0.429),"kg",3.175,189.00,"https://puretemp.octochemstore.com/shop/puretemp-37x","stand-in, not selected","Octochem sells 37X at $189 per 1 gal / 7 lb; equivalence of '37X' to the repo's 'PureTemp 37' is unverified. Brick enclosure is UNPRICED (not designed). Pro-rata on 7 lb pack.")
add("thermal","Heat spreaders 1.5 mm Al (148 g at 2.70 g/cm3 -> 365 cm2, +30% cut waste)","RMP 6061-T6 sheet 12x12x0.063 in",same(365.2*1.3),"cm2",929.03,10.25,"https://www.rmpstore.com/RMP-6061-T6-Aluminum-Sheet-12-Inch-x-12-Inch-x-0063-Inch-Thick--NO-PVC_p_4508.html","estimate","Spreader plate sizes fixed by servo footprint, same for all sizes. Page: $10.25 sale (reg $16.95), In Stock. Pro-rata on a 12x12 in sheet.")
add("thermal","Thermal paste (servo case to mount; ~1 tube per build)","ARCTIC MX-4 4 g",same(1),"tube",1,7.49,"https://www.newegg.com/arctic-cooling-ac-mx4/p/2MB-000S-00016","estimate","Quantity estimated (20 spreaders x ~0.2 g).")
add("thermal","Torso fan 40x40x10 5 V","Noctua NF-A4x10 5V",same(1),"ea",1,15.95,"https://www.quietpcusa.com/Noctua-NF-A4x10-5V-Quiet-Cooling-Fan-40mm","stand-in, not selected","Page shows 'Out of stock' today. Fan TBD in repo.")
# ---- skin
SK=[442,583,747,1099]
add("skin+snaps","Dragon Skin 10 skin, paired class (+20% waste est.)","Smooth-On Dragon Skin 10 Medium, trial kit 0.91 kg",[g*1.2/1000 for g in SK],"kg",0.91,37.50,"https://www.reynoldsam.com/dragon-skin-10-medium","selected","Masses from repo (Standard 442/583/747 g S/M/L; Heavy 1,099 g HD) +20% waste (my assumption). Reynolds Advanced Materials, trial size $37.50 (also 1 gal 7.26 kg $233.28). Pro-rata; mold/pigment/release not priced.")
add("skin+snaps","Frame snap magnets, 40 points","K&J Magnetics D42-N52",same(40),"ea",1,0.52,"https://www.kjmagnetics.com/d42-n52-neodymium-disc-magnet","selected","In stock. D42 N42 version $0.41.")
add("skin+snaps","Skin embedded steel discs 10x1 mm","Magnet Baron metal discs 10x1 mm, 50 pcs",same(40),"ea",50,16.99,"https://themagnetbaron.com/products/metal-discs-50pcs-10mm-x-1mm-approximately-3-8-x-1-32","stand-in, not selected","40 points per repo. Page shows both 'in stock' and a 'Sold out' variant label.")
# ---- frame
FR=[1131,1493,1928,2472]
add("frame material","SLA resin for printed frame (+25% supports/failed prints est.)","Formlabs Tough 2000 Resin V2, 1 L",[g/1.2*1.25/1000 for g in FR],"L",1,149.00,"https://store.goengineer.com/products/formlabs-tough-2000-resin-v2","selected","Printed-frame masses from repo (SCALE s Size variants), /1.20 g/cm3 to volume; +25% allowance is my assumption. Formlabs' own store needs login; reseller price $149/L (in stock per search). Printer not priced.")
add("frame material","HD carbon-fiber spar inserts (OPTION, not in totals)","Pultruded CF flat bar 10x1x1000 mm",[0,0,0,16*0.143],"m",1,8.99,"https://carbonkevlarsupply.com/products/1-1mm-x-10mm-1000mm-pultruded-flat-carbon-fiber-bar-100-pultruded-high-strength-carbon-fiber-used-for-drones-radio-controlled-vehicles-projects-requiring-high-strength-components","estimate","OPTION ONLY. Repo has no CF quantity or drawing; estimate = 2 strips x 8 long bars x 143 mm. Excluded from every total below.",variant="CF")
# ---- metal/pins/fasteners
cw=[31.00,35.65,40.30,None]
add("metal/pins/fasteners","Knee pin 5/16 x 0.065 in 304 tube (2 pins/robot + 1/8 in cut allowance)","Speedy Metals 4464",[ (2*cw[0]/25.4+0.25),(2*cw[1]/25.4+0.25),(2*cw[2]/25.4+0.25),0],"in",1,0.83,"https://speedymetals.com/p-4464-516-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx","selected","By-the-inch base price; shipping / minimum order not included.")
add("metal/pins/fasteners","Knee pin 3/8 x 0.065 in 304 tube (HD; 2 x 45.5 mm + allowance)","Speedy Metals 4468",[0,0,0,2*45.5/25.4+0.25],"in",1,0.73,"https://www.speedymetals.com/p-4468-38-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx","selected","By-the-inch base price.")
add("metal/pins/fasteners","Toe/finger/thumb pins 13 RW hypodermic (40 joints x ~12 mm)","Component Supply HTX-13R-30, 30 in",same(1),"tube",1,12.00,"https://www.componentsupplycompany.com/product/hypodermic-tubing/304ss-regular-wall/htx-13r-30/","estimate","Repo cites the 13 RW size (OD 2.41 / ID 1.80 mm) but no supplier. 40 joints x ~12 mm ~ 21 in incl. cuts -> one 30 in tube.")
add("metal/pins/fasteners","Pivot bearings for MX-64 radial-load relief (10 pivots, flanged 6x10x3)","MF106ZZ 10-pack (FastEddy)",same(10),"ea",10,12.99,"https://www.fasteddybearings.com/products/6x10x3-flanged-metal-shielded-bearing-mf106-zz-10-units","estimate","Pivot design is a Phase-4 item in repo (SYSTEMS_SPEC s10); 1 bearing/MX-64 is my estimate. Page shows 'Sold out' on a variant.")
add("metal/pins/fasteners","Tendon take-up springs (30 finger/thumb loops + 10 toe loops)","Harfington 20-pc extension spring kit 0.5x5x50 mm",same(40),"ea",20,8.39,"https://www.harfington.com/products/p-2034905","estimate","Repo proposes one spring per loop; 40 loops derived from 15 joints/hand x 2 + 10 toes. Spring sizing not specified.")
add("metal/pins/fasteners","Bowden sheaths PTFE 1x2 mm (60 x 0.33 m x s)","Harfington PTFE tube 1 mm ID/2 mm OD, 5 m",[60*0.33*s for s in SC],"m",5,11.20,"https://www.harfington.com/products/p-1093749","estimate","Length from repo mass line (60 sheaths x 0.33 m), scaled by s. In stock.")
add("metal/pins/fasteners","Tendon line (60 x 0.33 m x 1.25 + 5 m toe lines, x s)","Nylon-coated 1x7 stainless wire, 0.80 mm (Leadertec PRO RIGGER 110 lb), 100 m",[(60*0.33*1.25+5)*s for s in SC],"m",100,23.99,"https://leadertec.com/product/pro-rigger-nylon-coated-leader-wire-cable/","stand-in, not selected","Changed from a 0.5 mm line to a 0.80 mm line so that it matches the firmware constant SHEATH_GAP_MM = 0.2 (0.8 mm line in a 1.0 mm sheath bore; POLISH_NOTES item 20, DECISIONS.md). Lengths estimated (+25% over sheath, +5 m toes). UNVERIFIED PRICE: the $23.99 per 100 m is carried over from the earlier 0.5 mm stand-in. Leadertec lists the 0.80 mm size (110 lb) at GBP 12.95 per 25 m coil incl. UK VAT (read 2026-12-09), which is GBP 0.52 per m against $0.24 per m carried here; no USD price for a 0.80 mm coated 1x7 line was found, so the true cost may be about twice this row.")
add("metal/pins/fasteners","Fasteners (M3 socket-head kit, 1 per build)","Harfington M3 300-pc kit",same(1),"kit",1,11.14,"https://www.harfington.com/products/p-1753374","estimate","MX-64 hole pattern unverified in repo, screw sizes TBD. M2/M2.5 screws, heat-set inserts, horn screws NOT priced.")
add("metal/pins/fasteners","M2 / M2.5 / M3 socket-head screw kit, 480 pc (servo-horn, cover and cable-guide screws)","Harfington M2/M2.5/M3 480-pc socket-head kit",same(1),"kit",1,14.77,"https://www.harfington.com/products/p-1697245","stand-in, not selected","$14.77 for the 480-piece M2/M2.5/M3 variant on the Harfington page (fetched 2026-12-09). Exact screw lengths per joint are not listed in the repo; the kit spans typical servo-horn lengths. Any M2/M2.5 stainless socket-head assortment with lengths 4-16 mm works.")
add("metal/pins/fasteners","M2 brass heat-set inserts, 100 pc (short)","Prusa/CNC Kitchen M2 short heat-set inserts, 100 pc",same(1),"pack",1,11.99,"https://www.prusa3d.com/product/heat-set-inserts-m2-short-100-pcs/","stand-in, not selected","$11.99, in stock on the Prusa page (fetched 2026-12-09). Count of 100 is an estimate: the repo does not list insert positions.")
add("metal/pins/fasteners","M2.5 brass heat-set inserts (>= 50 pc)","M2.5 knurled brass heat-set inserts",same(0),"pack",1,0,"https://www.amazon.com/Kadrick-Threaded-Insert-Kit/dp/B0D44VCBDL","unpriced","TBD - guidance: M2.5 x 0.45 mm thread, 3.5 mm OD, 3-4 mm long, knurled brass; buy >= 50. A 300-pc M2/M2.5 kit (Kadrick, M2 3-5 mm and M2.5 3-4 mm) was found in search results but not fetched, so no price is quoted.")
# ---- dock
DV=[702.38,772.91,844.18,844.18]
add("dock","Printable dock, PETG (solid volume x 1.27 g/cm3, 100% fill = upper bound)","Prusament PETG 1 kg",[v*1.27/1000 for v in DV],"kg",1,25.49,"https://www.prusa3d.com/en/product/prusament-petg-prusa-orange-1kg/","estimate","Solid volumes from FAB_GUIDE s7; 1.27 g/cm3 PETG density is my assumption; real infill 20-30% uses less. In stock.")
add("dock","Dock alignment magnets (2, alternating polarity)","K&J D42-N52",same(2),"ea",1,0.52,"https://www.kjmagnetics.com/d42-n52-neodymium-disc-magnet","selected","")
add("dock","Dock column dowels 6x20 mm (2 per column joint: S 1 joint, M/L/HD 2)","Harfington 30-pc 304 dowel pins 6x20 mm",[2,4,4,4],"ea",30,8.89,"https://www.harfington.com/products/p-2084086","stand-in, not selected","Repo: '6 mm steel or printed'.")
add("dock","Robot-side spine pogo contacts (3+3 power + 2 sense; 3 x 3-pos strips)","Mill-Max 811-22-003-30-050101",same(3),"strip",1,3.43,"https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/811-22-003-30-050101/21298909","stand-in, not selected","Repo cites Mill-Max 811/813 family, 2 A/contact; this is a 3-pos SMD strip, 336 in stock, 4-week lead.")
add("dock","Dock IR beacon LEDs (x2) + driver","Adafruit 940 nm IR LED (387)",same(2),"ea",1,0.75,"https://www.adafruit.com/product/387","stand-in, not selected","Beacon/driver TBD in repo; LED only (driver parts not priced).")
add("dock","4S LiPo charger for the dock","SkyRC B6 Neo 200 W 10 A",same(1),"ea",1,47.99,"https://www.racedayquads.com/products/skyrc-b6-neo-200w-10a-1-6s-dc-smart-charger-xt60","stand-in, not selected","Charger/current limit TBD in repo. Needs a 10-28 V DC supply (not priced). In stock.")
add("dock","Dock contact target pads (4 x 8x8x0.6 mm), mating the robot-side 2 A spring contacts","(pad part TBD in repo)",same(0),"ea",1,0,"","unpriced","TBD - guidance: 8 x 8 mm x 0.6 mm pads, hard gold or ENIG-plated copper (a 0.6 mm or 1.6 mm FR-4 board with four ENIG pads from any PCB fab is the simplest source), flat to 0.1 mm, each pad rated >= 2 A with the pogo contact in the repo. Order 8 (4 + spares). No sourced price.")
add("power/electrical","Battery BMS / balance board, 4S, mounted with the pack","DALY BMS 120 A 4S-8S (Y series, Bluetooth)",same(1),"ea",1,72.00,"https://www.amazon.com/DALY-4S-8S-12V-24V-Built-Bikes/dp/B0FT12BL74","stand-in, not selected","Spec change for the stand-in only (POLISH_NOTES item 21, DECISIONS.md): the earlier stand-in (LiTech HS-028, 100 A) sat below the 102.7 A battery-side bound, so the stand-in requirement is now >= 120 A. UNVERIFIED PRICE: $72 USD is the price shown in a search result for this listing on 2026-12-09; the page itself (fetched the same day) showed no featured offer and 'cannot be shipped to your selected delivery location'. Listing: 120 A, 4S-8S, Li-ion / LiFePO4 / LTO, 5.12 x 2.58 x 0.56 in (130 x 65.5 x 14.2 mm, about 121 cm3), built-in Bluetooth. The listing does not say whether 120 A is continuous or peak, so the continuous rating must be confirmed from the DALY datasheet before purchase. The earlier stand-in was $99.00 and 360 cm3.")
add("thermal","PCM enclosure (seals the 429 g PureTemp brick, 466 cm3, against the heat spreaders)","(not specified in repo)",same(0),"ea",1,0,"","unpriced","TBD - guidance: sealed aluminum (1.5 mm, as the heat spreaders) or printed-resin box, internal volume >= 466 cm3 + 5 % expansion allowance, leak-tight to the PCM at 38.5 C, one face thermally bonded to the spreader. Fabricate from the BOM sheet and resin; no purchased part is specified.")
add("dock","Dock DC supply for the 4S charger (24 V, >= 6.5 A, 156 W)","Mean Well LRS-150-24",same(1),"ea",1,18.80,"https://www.bravoelectro.com/lrs-150-24.html","stand-in, not selected","$18.80 each, Add to Cart live on the Bravo Electro page (fetched 2026-12-09); 156 W, 24 V, 6.5 A. The SkyRC B6 Neo DC input is 10.0-28.0 V, 12 A, 200 W max (SkyRC manual V1.1).")


# ---------------------------------------------------------------- requirement specs
# Every row whose status is "STAND-IN, not selected" carries the specification a substitute must meet.
REQ=[
(r"Turnigy Rapid 4S","4S1P Li-ion/LiPo pack, 4 cells in series; capacity >= 5.0 Ah; continuous discharge rating (C x Ah) >= 102.7 A (the stall bound, SYSTEMS_SPEC 11); pack voltage 12.5-16.8 V in use (12.5 V cutoff); cell mass 327-480 g (the repo's cell-mass range, SYSTEMS_SPEC 3; fit in the torso cavity is not verified for a substitute); balance lead; connector rated >= 100 A (see XT150 row: the stand-in's XT90 is replaced). Cell datasheet must be attached."),
(r"TDK-Lambda i6A4W","One converter per branch, never paralleled. 12 V servo branches (4): trimmable to 11.5 V nominal, worst-case output <= 12.0 V over all conditions to end of life, output current >= 19.1 A (legs) or 9.6 A (arms); 6 V servo branches (5): 6.0 V nominal, worst case <= 7.4 V (servo maximum, 4-7.4 V parts), >= 18.0 A (hand packs), 12.1 A (toes+arm), 7.3 A (head and face); SBC branch: output within the SBC's input window (see Jetson row), >= 4.2 A. Input window must cover 12.5-16.8 V with full output at 12.5 V (the datasheet's 'Vin > Vo' with no numeric dropout is not enough: verify on a bench at 12.5 V in). The stand-in is 15 g each; a heavier substitute must be re-checked against the mass budget. Full proof: SYSTEMS_SPEC 11."),
(r"Pololu D36V28F5","5 V +/- 5 % logic regulator, >= 1 A (budget is ESP32-S3 + IMU; the 5 A rating is far above need), input range covers 12.5-16.8 V pack-voltage swing with margin, short-circuit and thermal protection."),
(r"Albright SW80","Normally-open DC contactor, >= 100 A continuous, DC-rated for >= 32 V and interrupting >= 102.7 A; coil operates over 12.5-16.8 V (or a coil voltage derived from the pack by a component, not firmware), coil drawn only through the E-stop switch loop."),
(r"22 mm latching E-stop","Red 22 mm mushroom, latching twist-release, normally-closed contact rated for the contactor coil current at >= 16.8 V DC; it must break the coil loop with no firmware in the path."),
(r"PN Labs Protect","Overvoltage cut-off on each 12 V servo branch output: >= 20 A continuous (branch bound 19.1 A), trip threshold adjustable and set by measurement to 11.9-12.0 V (not 11.7 V, below the 11.956 V worst-case output), disconnects the load, fast-acting (microseconds-class), >= 32 V survivable input. XL430 limit is 12.0 V maximum."),
(r"Littelfuse MEGA 32 V 100 A","Standard 100 A fuse (MEGA/AMG class), >= 32 V DC, interrupt rating >= the pack's prospective short-circuit current, protects the 2 AWG main feed."),
(r"MEGA fuse holder","Holder for the 100 A MEGA fuse, >= 100 A continuous, >= 32 V DC, accepts 2 AWG lugs."),
(r"Littelfuse ATO 0287","Standard ATO/ATC blade fuse of the rating printed in the row (3, 5, 7.5, 10, 15 or 20 A), >= 32 V DC; ratings above 20 A are not used (no 36 A); each fuse must be >= the branch stall/peak draw and protect its wire (SYSTEMS_SPEC 11 fuse rule)."),
(r"Blue Sea 5025","Blade fuse block, >= 6 circuits, >= 30 A per circuit, >= 100 A per block (or >= the sum of the fuses installed), >= 32 V DC, accepts 8-12 AWG ring lugs on the output side."),
(r"Geo Eco Systems 2 AWG","2 AWG fine-strand copper, silicone or equivalent insulation rated >= 105 C, 0.8 m for the main feed; ampacity >= the 100 A main fuse."),
(r"Powerwerx 8 AWG","8 AWG fine-strand copper, silicone or equivalent insulation rated >= 105 C; used on the 19.1 A and 18.0 A branches; the 20 A fuse must protect it."),
(r"Powerwerx 10 AWG","10 AWG fine-strand copper, silicone or equivalent insulation rated >= 105 C; used on the 9.6 A branches and hand-pack inputs."),
(r"Powerwerx 12 AWG","12 AWG fine-strand copper, silicone or equivalent insulation rated >= 105 C; used on the 12.1 A, 7.3 A and SBC sub-branches."),
(r"Robot Cable-3P","3-pin TTL cable with the 3-pin Molex-style connector used by MX-64AT; length per hop (100 mm is the stand-in); >= 20 pieces."),
(r"FEETECH DZ-XC00","3-pin TTL cable with 5264-style connectors both ends (Feetech STS/ST servo bus), black-red-white, 200 mm (longer where the joints are further apart); one per Feetech servo plus spares."),
(r"Nilight 150-pc","Tinned copper ring lugs for 2, 8, 10 and 12 AWG (stud size matching the contactor, bus bar and fuse-block posts) with adhesive-lined heat-shrink; hydraulic or hammer crimp tool needed for 2 AWG (tool not in BOM)."),
(r"SparkFun Heat Shrink","Heat-shrink assortment covering 1.5-12 mm, 2:1 or 3:1 shrink ratio, rated >= 105 C."),
(r"AMASS XT150","Connector pair rated >= 100 A continuous (XT150 is rated 150 A by the manufacturer), >= 32 V DC; fits 2 AWG or 8 AWG pigtail; non-reversible shell."),
(r"Jetson Orin Nano","Single-board computer, Jetson Orin Nano class (8 GB, GPU inference) with an input range that includes the SBC branch output (11.52-12.46 V) and >= 4.2 A. Developer-kit DC jack: 9-20 V, 4.2 A max (NVIDIA Carrier Board Specification 1.2 and Table 5-2); a bare module takes 5-20 V. Mass fits the SBC budget in SYSTEMS_SPEC 3 and fits the torso keep-out."),
(r"SN74LVC2G241","Dual non-inverting 3-state buffer or line driver, 1.65-5.5 V supply, inputs tolerant to 5.5 V, >= 24 mA drive at 3.3 V, one enable per channel (the ROBOTIS TTL reference circuit uses two channels: one drives the data line, one receives); small package (VSSOP-8 or smaller)."),
(r"Arducam IMX219","MIPI CSI-2 camera module accepted by the SBC (Orin Nano dev kit: two 22-pin 0.5 mm CSI connectors), >= 8 MP or >= 1080p30, fixed focus, visible-light (IR-cut), mass <= 10 g, board small enough to sit behind the brow above the eyes."),
(r"ESP32-S3-DevKitC","ESP32-S3 DevKitC-1-compatible module (the stand-in is the N8R8: 8 MB flash, 8 MB PSRAM); I2C on GPIO 8/9 as in firmware/include/config.h, 5 V input; the pin map in config.h must be re-checked for any other board."),
(r"MPU-6050","I2C 6-axis accelerometer + gyro that is register-compatible with the MPU-6050 at address 0x68 (the firmware writes registers 0x6B power management, 0x1B gyro config, 0x1C accel config in firmware/src/balance_controller.cpp), 3.3 V logic, I2C on the ESP32-S3 pins in config.h (SDA 8, SCL 9). A different IMU needs a firmware change first."),
(r"3968","Two (minimum, Craig-approved) full-range drivers: 4-8 ohm, >= 3 W, <= 40 mm diameter, to fit the torso baffle."),
(r"MAX98357A","I2S class-D amplifier, >= 3 W into 4 ohm, one per driver, 3.3 V logic."),
(r"TSOP38238","38 kHz demodulating IR receiver, 3.3 V, for the 38 kHz dock beacon; two on the robot."),
(r"NeoPixel Diffused","Addressable diffused 5 mm RGB LED, 5 V, data line matches the controller; two eye pupils, behind the clear lenses."),
(r"Robot Cable-X3P","3-pin TTL cable with JST EHR-03 ends both sides (XL430 style), 180 mm; >= 14 cables."),
(r"PureTemp 37","Organic phase-change material, melt window 34.5-38.5 C (PureTemp 37-class), 429 g needed for the 466 cm3 brick (0.92 g/cm3); confirm product name (repo says '37', stand-in is '37X') and latent heat before purchase."),
(r"RMP 6061","6061-T6 (or 1100) aluminum sheet, 1.5 mm thick, >= 365 cm2 plus 30 % cut waste, flat."),
(r"ARCTIC MX-4","Non-conductive thermal paste, >= 3 W/mK, >= 4 g per build."),
(r"Noctua NF-A4x10","40 x 40 x 10 mm, 5 V DC fan, <= 0.1 A, quiet (<= 20 dBA), PWM optional; torso airflow."),
(r"Magnet Baron","Steel (ferromagnetic) discs 10 x 1 mm, cast into the skin opposite the D42 snap magnets; >= 40 discs."),
(r"HTX-13R","304 stainless hypodermic tube, 13 RW (OD about 2.4 mm), 30 in, for toe/finger/thumb pins (40 joints x ~12 mm)."),
(r"MF106ZZ","Flanged 6 x 10 x 3 mm shielded ball bearings, radial-load relief on the MX-64 pivots (10 pivots)."),
(r"Harfington 20-pc extension spring","Extension spring for the take-up housing (cad/tendon_takeup.scad): about 0.10 N/mm, 2 N preload, >= 16 mm stroke, outer diameter that fits the housing bore. The stand-in's rate, preload and OD are not verified against these values (flagged)."),
(r"Harfington PTFE tube","PTFE tube 1 mm ID / 2 mm OD, flexible, for Bowden sheaths (19.8 ft total)."),
(r"Nylon-coated 1x7 stainless wire, 0.80","Nylon-coated stainless tendon line, 0.80 mm overall diameter as listed (measure the coil), 1x7 or 7x7 construction, breaking strength >= 100 lb (about 445 N; the largest tendon tension estimated in `docs/SCALE.md` is about 3 kgf = 29 N). It must slide in the 1.0 mm bore PTFE sheath with the 0.2 mm gap the firmware constant SHEATH_GAP_MM = 0.2 assumes. A thinner line needs SHEATH_GAP_MM re-derived (gap = 1.0 mm minus line diameter) before use."),
(r"Harfington M3 300-pc","M3 socket-head screw assortment, stainless, lengths 6-25 mm, >= 300 pc."),
(r"Harfington M2/M2.5/M3 480","M2/M2.5/M3 socket-head screws, stainless, 4-16 mm lengths, >= 480 pc."),
(r"Prusa/CNC Kitchen M2","M2 x 0.4 brass knurled heat-set inserts, 3-4 mm long, >= 100 pc."),
(r"Prusament PETG","1.75 mm PETG filament, 1 kg, for the dock (any brand, any print-ready PETG)."),
(r"Harfington 30-pc 304 dowel","6 x 20 mm stainless dowel pins, >= 8 pc (2 per column joint)."),
(r"Mill-Max 811","Spring-loaded contacts, >= 2 A continuous and 3 A peak per contact (the Mill-Max 811/813 figures used in SYSTEMS_SPEC 2), 3 + 3 power and 2 sense positions, height/travel to match the dock pad gap (cad/dock*)."),
(r"940 nm IR LED","940 nm IR LED, >= 100 mA pulsed at 38 kHz, two for the dock beacon plus a MOSFET driver; matches the TSOP38238 receivers."),
(r"SkyRC B6 Neo","4S LiPo/Li-ion balance charger, >= 5 A charge current, input window includes the dock supply (B6 Neo: 10.0-28.0 V DC, 12 A max, 200 W)."),
(r"DALY BMS 120 A","4S BMS, >= 120 A continuous discharge and charge (at least 1.17 x the 102.7 A battery-side bound, and above the 100 A main fuse so the fuse opens first), balancing, over-discharge cutoff no lower than 2.8 V per cell and compatible with the converters' 12.5 V pack cutoff (the BMS is the last-resort protection, not the working cutoff); mounted with the pack; volume of the stand-in is about 121 cm3 and is not yet carried in the pack and pelvis volume budgets (flagged)."),
(r"Mean Well LRS-150-24","DC supply whose output lies inside the charger's DC input window (SkyRC B6 Neo: 10-28 V, 12 A max) and gives >= 100 W (4S 5 A charge = 84 W at 16.8 V); 24 V 6.5 A (156 W) is the stand-in."),
(r"Pultruded CF","OPTION: pultruded carbon-fiber flat bar 10 x 1 mm for HD spar inserts only; not in totals."),
]
import re
def req_for(r):
    key=r["model"]+" | "+r["item"]
    for pat,txt in REQ:
        if re.search(pat,key): return txt
    return ""
STATUS_MAP={"selected":"selected","stand-in, not selected":"STAND-IN, not selected","estimate":"STAND-IN, not selected","unpriced":"TBD","option, not needed":"OPTION (not in totals)"}
for r in rows:
    old=r["status"]; r["status"]=STATUS_MAP[old]
    if r["variant"]=="CF": r["status"]="OPTION (not in totals)"
    r["req"]=req_for(r) if r["status"].startswith("STAND-IN") or r["status"].startswith("OPTION") else ""
    if r["status"]=="TBD":
        r["req"]=r["note"] if r["note"].startswith("TBD") else "TBD - guidance: "+r["note"]
    if r["status"]=="STAND-IN, not selected" and not r["req"]:
        raise SystemExit("missing requirement spec: "+r["item"])
rows.sort(key=lambda r:CAT_ORDER.index(r["cat"]))
def dash(t): return t.replace("TBD - guidance:","TBD \u2014 guidance:")

# ---------------------------------------------------------------- compute
def line_cost(r,i): return r["q"][i]*r["unit_price"]
def counted(r): return r["status"] not in ("TBD","OPTION (not in totals)")
def totals():
    out={s:{c:0.0 for c in CAT_ORDER} for s in SIZES}
    for r in rows:
        if not counted(r): continue
        for i,s in enumerate(SIZES): out[s][r["cat"]]+=line_cost(r,i)
    return out
def whole_pack(i):
    tot=0.0
    for r in rows:
        if not counted(r): continue
        q=r["q"][i]
        tot+= (math.ceil(q/r["pack_qty"]-1e-9)*r["pack_price"]) if r["pack_qty"]>1 else q*r["unit_price"]
    return tot
T=totals()
sub=lambda s:sum(T[s].values())
def rowtotals(r): return [("" if not counted(r) else round(line_cost(r,i),2)) for i in range(4)]
def packbasis(r): return "" if r["pack_qty"]==1 else "pro-rata of %g %s pack at $%.2f"%(r["pack_qty"],r["unit"],r["pack_price"])
def fnum(x): return ("%g"%x)

# ---------------------------------------------------------------- outputs
import os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH=os.path.join(ROOT,"docs","BOM.csv"); MD_PATH=os.path.join(ROOT,"docs","BOM.md")
HDR=["category","item","part/model","qty_S","qty_M","qty_L","qty_HD","unit","unit_price_usd","pack_basis","source_url","date_checked","status","knee_variant","line_total_S","line_total_M","line_total_L","line_total_HD","requirement_or_guidance","notes"]
def csv_rows():
    for r in rows:
        yield [r["cat"],r["item"],r["model"]]+(["TBD"]*4 if r["status"]=="TBD" else [fnum(x) for x in r["q"]])+[r["unit"],("" if r["status"]=="TBD" else r["unit_price"]),packbasis(r),r["url"],D,r["status"],r["variant"]]+rowtotals(r)+[dash(r["req"]),dash(r["note"])]
def write_csv(path):
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(HDR)
        for x in csv_rows(): w.writerow(x)
def esc(t): return str(t).replace("|","/").replace("\n"," ")
# Price verification log: append one row per attempt (oldest first). Entries are written by hand
# after a person or agent reads the page; nothing in this repo fetches prices.
PRICE_LOG=[
("2026-12-09","https://hobbyking.com/turnigy-rapid-5000mah-4s-14-4v-100c-lipo-battery-pack-w-xt90-connector.html","First fetch: HTTP 403. Retried later the same day: HTTP 200, page data price 36.76 USD, in stock, 490 g, 136 x 44 x 43.5 mm","$36.76 (verified); earlier $25.99 not reproduced"),
("2026-12-09","https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf","First fetch: HTTP 404. Retried later the same day: HTTP 200, application/pdf, 408,783 bytes, 52 pages, Rev. 4 (16 April 2015); same file at https://nxp.com/docs/en/data-sheet/PCA9685.pdf","n/a (datasheet link, verified)"),
("2026-12-09","https://leadertec.com/product/pro-rigger-nylon-coated-leader-wire-cable/","HTTP 200; 0.80 mm / 110 lb size listed at GBP 12.95 per 25 m coil incl. UK VAT","GBP 12.95 per 25 m (not converted; BOM row price is a carried-over, unverified USD figure)"),
("2026-12-09","https://www.amazon.com/DALY-4S-8S-12V-24V-Built-Bikes/dp/B0FT12BL74","Page fetched: no featured offer, 'cannot be shipped to your selected delivery location'; $72 USD shown in a search result only","$72 UNVERIFIED (no offer on the page)"),
("2026-12-09","https://www.pololu.com/product/2851","HTTP 200; D24V50F5 status 'Rationed (Active)'; the page text fetched for this log shows no stock count and no 'backorder' status; a separate check on 2026-12-09 reported 162 in stock, so the earlier backorder note was wrong","$32.95 (listed; replaced in the BOM by the D36V28F5)"),
("2026-12-09","https://www.pololu.com/product/3782","HTTP 200; D36V28F5 status 'Rationed (Active and Preferred)', price break 1 = $31.95, input 5.3-50 V, 5 V with 4 % accuracy, 2.5-4 A typical","$31.95 (verified, listed)"),
("2026-12-09","https://www.ti.com/product/SN74LVC2G241","HTTP 200; ACTIVE, VSSOP (DCU) 8 listed, 1.65-5.5 V, inputs accept 5.5 V; no price or stock in the fetched page text","$0.526 each at 1-99 from a separate read of TI; UNVERIFIED as of 2026-12-09, reason: not on the fetched page; stock status conflicting"),
("2026-12-09","https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/","HTTP 200; TTL Communication section: recommended half-duplex circuit 'designed for 5V or 5V tolerant MCU. Otherwise, use a Level Shifter'","n/a (design note; see the OPEN item on the buffer row)"),
("2026-12-09","https://www.sparkfun.com/arducam-imx219-visible-light-fixed-focus-camera-module-for-nvidiar-jetson-agx-orin-orin-nano-orin-nx.html","HTTP 200; in stock; 15-pin ribbon; page does not state mass or cable","$19.95 (verified, listed)"),
("2026-12-09","https://www.pololu.com/product/2858","HTTP 200; D24V22F5 (5 V, 2.5 A) status 'Rationed (Active and Preferred)', 'backorders allowed'; not used in the BOM","$26.95 (listed; not in totals)"),
("2026-12-09","https://en.robotis.com/shop_en/item.php?it_id=902-0098-000","HTTP 503 (ROBOTIS shop migration); the MX-64AT, XL430-W250-T and MX-106T prices stay the repo snapshot","$369.90 snapshot, UNVERIFIED as of 2026-12-09, reason: HTTP 503"),
("2026-12-09","http://en.robotis.com/service/download.php?no=139","HTTP 500 (MX-64AT drawing PDF linked from docs.robotis.com); the MX-64 hole pattern could not be read","n/a (drawing), UNVERIFIED, reason: HTTP 500"),
("2026-12-09","https://brhfishing.com/?s=0.5mm+stainless+steel+nylon+coated+wire","Product page HTTP 404 (earlier); replaced by the Leadertec 0.80 mm row","n/a (row replaced)"),
]

def md():
    o=[]
    o.append("# BOM.md — Unit-1 bill of materials\n")
    o.append("> **Floor estimate as of 2026-12-09.** Excludes shipping, tax, tools, molds and printers. The ROBOTIS prices are a snapshot taken while the ROBOTIS shop was in migration (web shop returned HTTP 503 on 2026-12-09; the earlier 2026-12-09 snapshot prices were kept and could not be re-fetched). Pack-sold consumables are priced pro-rata in the subtotal (a lower bound for a single robot); the whole-pack row rounds up every pack-sold item to whole packs and is the closer figure for building one robot. Wire is priced per length, and rows marked TBD are in neither figure.\n")
    o.append("Generated by `bom/build_bom.py`; machine-readable copy: `docs/BOM.csv`. Regenerate with `python3 bom/build_bom.py` (it overwrites both files). Do not edit this file by hand. Columns S, M, L and HD are the four size variants (HD = Heavy-Duty; `docs/FAB_GUIDE.md` section 1).\n")
    o.append("## Status vocabulary\n")
    o.append("- **selected**: the repo names this exact part.\n- **STAND-IN, not selected**: a representative part priced for the estimate; the repo does not select it. Any substitute must meet the requirement spec in the table in section 3.\n- **TBD**: not priced; the row carries `TBD \u2014 guidance:` with the spec needed to buy it. Not in totals.\n- **OPTION (not in totals)**: a variant not needed by the current design.\n")
    o.append("## 1. Totals per size (USD, floor estimate)\n")
    o.append("| Category | S | M | L | HD |\n|---|---:|---:|---:|---:|")
    for c in CAT_ORDER: o.append("| %s | %s |"%(c," | ".join("%.2f"%T[s][c] for s in SIZES)))
    o.append("| **Subtotal, pro-rata** | %s |"%(" | ".join("**%.2f**"%sub(s) for s in SIZES)))
    o.append("| **One robot, whole packs** | %s |"%(" | ".join("**%.2f**"%whole_pack(i) for i,s in enumerate(SIZES))))
    o.append("")
    o.append("MX-64AT knees at every size; the MX-106T is an option not in totals (SIM_RESULTS s1/s7). TBD rows are not in the totals; their number is stated in section 4.\n")
    o.append("## 2. Bill of materials by category\n")
    for c in CAT_ORDER:
        o.append("### %s\n"%c)
        o.append("| Item | Part | Qty S/M/L/HD | Unit $ | Status | Source |\n|---|---|---|---:|---|---|")
        for r in rows:
            if r["cat"]!=c: continue
            q="TBD" if r["status"]=="TBD" else ("/".join(fnum(x) for x in r["q"]) if len(set(r["q"]))>1 else fnum(r["q"][0]))
            up="" if r["status"]=="TBD" else "%.4g"%r["unit_price"]
            src=("[link](%s)"%r["url"]) if r["url"] else ""
            o.append("| %s | %s | %s %s | %s | %s | %s |"%(esc(r["item"]),esc(r["model"]),q,r["unit"],up,r["status"],src))
        o.append("")
    o.append("## 3. Requirement specs for every STAND-IN\n")
    o.append("A substitute part is acceptable when it meets the requirement in the second column.\n")
    o.append("| Stand-in | Requirement a substitute must meet |\n|---|---|")
    for r in rows:
        if r["status"].startswith("STAND-IN") or r["status"].startswith("OPTION"):
            o.append("| %s: %s | %s |"%(esc(r["model"]),esc(r["item"][:90]),esc(r["req"])))
    o.append("")
    tbd=[r for r in rows if r["status"]=="TBD"]
    o.append("## 4. Unpriced items (TBD) and how to buy them\n")
    o.append("%d rows are not priced and are excluded from the totals above.\n"%len(tbd))
    o.append("| Item | Guidance |\n|---|---|")
    for r in tbd: o.append("| %s | %s |"%(esc(r["item"]),esc(dash(r["req"]))))
    o.append("")
    o.append("## 5. ROBOTIS status\n")
    o.append("- The ROBOTIS web shop (`en.robotis.com`) returned HTTP 503 (shop migration, offline 2026-12-10 00:00 KST to 2026-12-14 09:00 KST) when re-checked on 2026-12-09, so MX-64AT $369.90, XL430-W250-T $23.90 and MX-106T $589.90 are the repo snapshot prices, not re-fetched.\n- ROBOTIS America (`robotis.us`, fetched 2026-12-09): MX-64AT $425.39 and XL430-W250-T $27.50, both listed Sold out; Robot Cable-3P 100 mm 10 pcs $16.33, Sold out.\n- Lead time and stock risk are tracked in `docs/BUILDERS_GUIDE.md`, \"Open decisions\".\n")
    o.append("## 6. Source dates\n")
    o.append("All prices were read from the linked vendor pages on 2026-12-09 unless a row says otherwise; prices change and stock was not reserved.\n")
    o.append("## 7. Price verification log\n")
    o.append("Append a row for every price or link check, with the date, URL, outcome and price. A price marked UNVERIFIED is a stand-in figure that no page confirmed on that date. This table is maintained by hand in `bom/build_bom.py` (`PRICE_LOG`); no script in this repo fetches prices.\n")
    o.append("| Date | URL | Outcome | Price |\n|---|---|---|---|")
    for d,u,oc,pr in PRICE_LOG: o.append("| %s | %s | %s | %s |"%(d,esc(u),esc(oc),esc(pr)))
    o.append("")
    return "\n".join(o)

if __name__=="__main__":
    args=sys.argv[1:]
    write_csv(CSV_PATH); open(MD_PATH,"w",encoding="utf-8",newline="\n").write(md())
    for a in args: write_csv(a)
    print("rows",len(rows),"TBD",sum(r["status"]=="TBD" for r in rows))
    for i,s in enumerate(SIZES): print(s,"pro-rata %.2f whole-pack %.2f"%(sub(s),whole_pack(i)))
