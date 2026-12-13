# NAFSAN MARS R1 – 3D-printed 6-wheel rocker-bogie Mars rover

![NAFSAN MARS R1](Images/rover_iso.png)

A small Mars rover in the style of NASA's Curiosity and Perseverance. It has **6 driven wheels**, a real
**rocker-bogie suspension with a differential bar**, **4 steering corners** (curves and turning on the
spot) and a **camera mast** that turns and tilts the HC-SR04 "eyes". It runs on a plain **Arduino Uno**
with an **L298N motor driver**, 6 cheap **TT gear motors** and 6 small servos, and you drive it from an
**Android phone over Bluetooth**. In auto mode it explores on its own: it scans with the mast, stops for
rocks and walls, looks left and right and picks the clearer way.

![The rover crossing rocks (from the animation)](Images/mars_rover_animation_preview.gif)

**▶ Watch the 3D animation:** [Images/mars_rover_animation.mp4](Images/mars_rover_animation.mp4) (43 s). It shows the steering, driving over rocks with the suspension at work, a curve, a spin on the spot, a camera panorama and auto-explore stopping in front of a boulder. The motion comes from the same suspension solver as `check_fit.py` and copies the Arduino sketch, so the real rover moves the same way.

| Folder | What's inside |
|---|---|
| `STL/` | **The print files: 6 beds for a 200 × 200 mm printer**, already laid out in print orientation, plus previews. `STL/single_parts/` has each part alone, for reprints. |
| `CAD/` | Parametric source (Python). `rover_generator.py` = the parts, `check_fit.py` = fit, motion and collision tests, `bed_layouts.py` = print beds. `check_fit_report.txt` = the latest test result. |
| `Arduino/NafsanMarsR1/` | Arduino Uno sketch. It compiles cleanly: 11.5 KB flash, 411 B RAM. |
| `PhoneApp/NafsanMars_Controller.aia` | Android controller app (MIT App Inventor project). `build_aia.py` regenerates it. |
| `Images/` | Rendered views, bed previews, the 2D design sheet (`mars_2D_design_sheet.png` / `.svg`), the wiring diagram (`mars_wiring_diagram.png` / `.svg`), the step-by-step assembly pictures (`guide/`) and the 3D animation (`mars_rover_animation.mp4`). |
| `NAFSAN MARS R1 - Build Guide.pdf` | **This guide as a printable PDF**, with all the pictures. `CAD/build_guide_pdf.py` rebuilds it after you edit this README. |

---

## 1. How it works

**Rocker-bogie.** Each side has a long **rocker** (pivoting on the body) carrying the front wheel and a
shorter **bogie** (pivoting on the rocker) carrying the middle and rear wheels. There are no springs:
when one wheel climbs a rock the rocker and bogie tilt, and the other wheels stay on the ground.

**Differential bar.** The two rockers are joined through the bar on the deck. When the left rocker
tilts up, the bar makes the right one tilt down by the same angle, and the body stays at the average,
so it tilts only half as much as the wheels move.

**Driving.** All 6 wheels are driven: the 3 motors on each side are wired in parallel to one channel of
the L298N. The 4 corner wheels steer with servos so that all wheels roll around the same centre
(Ackermann geometry, as on the real rover). For a **spin on the spot** the corners turn to 43.5° and the
two sides run in opposite directions.

**Camera mast.** One servo turns the mast (pan), one tilts the head. The HC-SR04 is in the head, so the
rover measures distance wherever it looks.

| Turning on the spot | Climbing a 30 mm rock |
|---|---|
| ![spin steering](Images/rover_spin_steering.png) | ![on a rock](Images/rover_on_rock.png) |

| Side | Inside (deck removed) |
|---|---|
| ![side](Images/rover_side.png) | ![inside](Images/rover_inside.png) |

Main sizes: 262 × 230 mm, 273 mm tall to the top of the mast head. Wheels Ø72 × 30 mm, track 200 mm,
wheelbase 190 mm. The body is **88 mm above the ground**. The suspension is tested for rocker ±12° and
bogie ±18°, which covers **rocks 30 mm high** under any wheel with all 6 wheels touching.

### Studs that fit LEGO® bricks: 2 × 4 on top, 2 × 4 underneath

- **On top: 8 studs** (2 × 4), standard 4.8 mm studs on the standard 8 mm brick grid, on the deck, between the high-gain antenna and the differential bar. Click on a 2 × 4 LEGO® brick or plate, or any bigger plate, and build on it.
- **Underneath: 8 sockets** (2 × 4), under the middle of the body floor. They take the studs of a 2 × 4 brick or plate from below. (Studs pointing down can't print, because the floor lies on the print bed.)
- Eight points hold far better than two, so the mount carries bigger builds: a rider, a sensor holder, a flag, a cargo box, a trailer hitch or your own add-on.
- Too tight or too loose with your bricks? Change `STUD_D` (studs) or `SOCKET_D` (sockets) in `CAD/lego.py` and re-run the generator; the notes at the top of that file say which way to go. `check_fit.py` checks that both spots are flat and solid and that a 2 × 4 brick on them stays clear of everything that moves.

### 2D design sheet

All views to scale with the main dimensions, and every part numbered (`Images/mars_2D_design_sheet.png`, or the `.svg` to zoom or print sharp):

![2D design sheet](Images/mars_2D_design_sheet.png)

## 2. Parts list

**Electronics**

| Qty | Part | Notes |
|---|---|---|
| 1 | Arduino Uno R3 (ATmega328P) | Clone is fine |
| 1 | L298N dual motor driver module (red board, 43 × 43 mm) | With its 5V-EN jumper |
| 6 | TT gear motor, 1:48, **double shaft** (yellow, 3–6 V) | The common "smart car" motor. Single-shaft works too. |
| 4 | MG90S micro servo (metal gears), with the double-arm horn and screws | Steering. SG90 works, but MG90S hold the wheels straighter. |
| 2 | SG90 micro servo, with the single-arm horn and screws | Mast pan + tilt |
| 1 | HC-SR04 ultrasonic sensor | The eyes, in the mast head |
| 1 | Bluetooth module: **HC-05 / HC-06** (Android only) **or HM-10** (iPhone and Android) | |
| 1 | 2 × 18650 battery holder + 2 × **protected** 18650 cells | 7.4 V. The rover does not measure the battery: use cells with a protection circuit. |
| 1 | 5 V buck converter, **3 A or more** (MP1584EN 3 A, a 5 V 3 A UBEC, or an XL4015) | Powers the 6 servos, the HC-05 and the headlights |
| 1 | Small perfboard (about 50 × 30 mm) + 6 × 3-pin and 6 × 1-pin male headers | The servo power board (see the wiring diagram) |
| 1 | KCD1 mini rocker switch (cut-out 19 × 13 mm) | In the deck |
| 1 | 470–1000 µF / 10 V capacitor | Across the servo 5 V rail, stops resets |
| 1 + 1 | 1 kΩ + 2 kΩ resistor | HC-05 RX divider (**needed**) |
| 2 + 1 | White 5 mm LEDs + 220 Ω resistor | Optional: headlights |
| 1 | Passive buzzer | Optional: beeps and horn |
| — | Dupont jumper wires (M-F, F-F), thin hook-up wire, heat-shrink, foam tape, velcro | |

**Screws and nuts** (all M3 bolts with nyloc or plain nuts as listed)

| Qty | Size | Where |
|---|---|---|
| 12 + 12 | M3 × 30 + nut | 2 per TT motor, through the wheel leg |
| 8 + 8 | M3 × 25 + nut | Steering brackets to the rocker / bogie feet |
| 4 | M3 × 12 | Middle wheel legs to the bogies (self-tapping into the bogie pads) |
| 2 + 2 | M3 × 20 + nut | Rocker pivots on the body (bolt from inside, nut in the hex trap of the rocker) |
| 2 + 2 | M3 × 25 pan or button head + nyloc nut | Bogie pivots: the head goes on the body side (only 4 mm room there), nyloc outside |
| 1 + 1 | M3 × 25 + nyloc nut | Differential bar pivot on the deck |
| 4 + 4 | M3 × 20 + nyloc nut | Differential links, both ends |
| 4 | M3 × 10 | Deck into the body corner posts (self-tapping into the printed posts) |
| 8 | M3 × 6 | Arduino Uno + L298N on the body stand-offs |
| 2 | M3 × 10 | Robot arm to the front wall |
| 6 | M2 × 8 (or the motor kit's long screw) | Wheel onto the motor shaft end |
| — | Servo screws | Included with the servos: flange screws (M2 self-tapping) and horn screws |

Snug every **pivot** nut only until the part still swings freely: the suspension must move by its own weight.

## 3. Printing

Six jobs. All files are in `STL/`, laid out for a **200 × 200 mm bed** (each layout fits inside 190 × 190 mm), every part in its print orientation:

| File | On the bed | Layout | Supports |
|---|---|---|---|
| `NAFSAN_MARS_BED_1_body.stl` | Body (open top up) | 150 × 113 × 60 mm | none |
| `NAFSAN_MARS_BED_2_deck_2rockers.stl` | Deck + 2 rockers | 166 × 179 × 22 mm | none |
| `NAFSAN_MARS_BED_3_4wheels.stl` | 4 wheels | 151 × 151 × 30 mm | none |
| `NAFSAN_MARS_BED_4_6legs_4brackets.stl` | 6 wheel legs + 4 steering brackets | 186 × 172 × 55 mm | none |
| `NAFSAN_MARS_BED_5_2wheels_bogies_bar_links.stl` | 2 wheels, 2 bogies, differential bar, 2 links | 151 × 188 × 30 mm | none |
| `NAFSAN_MARS_BED_6_mast_head_rtg_antenna_arm.stl` | Mast, head, RTG, antenna, robot arm | 152 × 98 × 73 mm | none |

| Bed 1 | Bed 2 | Bed 3 |
|---|---|---|
| ![bed 1](Images/bed_1_layout.png) | ![bed 2](Images/bed_2_layout.png) | ![bed 3](Images/bed_3_layout.png) |

| Bed 4 | Bed 5 | Bed 6 |
|---|---|---|
| ![bed 4](Images/bed_4_layout.png) | ![bed 5](Images/bed_5_layout.png) | ![bed 6](Images/bed_6_layout.png) |

**Settings:** PLA or PETG, 0.2 mm layers, 3 walls, 20 % infill (use 40 % for the rockers, bogies and
wheel legs if your slicer allows per-object settings). No supports, no brim needed.

**Colours like the real rover:** body, deck and mast in white or light grey, rockers and bogies in
silver, legs and brackets in dark grey, wheels in silver or grey, the antenna in gold, the RTG in
black or dark grey.

- The wheels print inner face down; their grousers (the chevron treads) need no support.
- The motor and pivot holes are sized for 0.2 mm clearance. Turn on elephant-foot compensation so the
  first-layer holes keep their size.

## 4. Measure first (2 minutes with calipers)

TT motors and servos differ slightly between makers. The defaults are typical. If yours differ, change
the number at the top of `CAD/rover_generator.py`, then run the scripts again (section 10).

| Parameter | Default | What it is |
|---|---|---|
| `MOTOR_THICK`, `MOTOR_W` | 18.8, 22.5 | TT motor gearbox thickness (along the shaft) and width |
| `MOTOR_HOLE_D`, `MOTOR_HOLE_DX` | 20.0, 8.75 | Shaft to the 2 long mounting holes, and their half-spacing across (17.5 mm apart) |
| `SHAFT_OUT` | 9.0 | How far the shaft sticks out of the gearbox face |
| `FL_HOLE` | 27.8 | Servo: distance between the 2 flange screw holes |
| `HORN_TOP` | 32.4 | Servo: case bottom to the outer face of the fitted horn |
| `HORN_HOLE` | 11.5 | Horn hub to the horn hole used for the fixing screws |

Quick test: print one wheel leg and one wheel first. Bolt a motor into the leg and push the wheel on.
If both fit, print everything.

## 5. Wiring

![Wiring diagram](Images/mars_wiring_diagram.png)

For a sharp version you can zoom or print, open `Images/mars_wiring_diagram.svg` (regenerated by
`CAD/rover_wiring.py`). Every part is drawn from above with its pins in their real places, and the pins
are chosen so the jumper wires do not cross (except one).

**Power**

```
 BATTERY + ──► deck SWITCH ──┬──► L298N "12V" terminal (7.4 V)
                             ├──► Arduino Uno VIN
                             └──► BUCK IN+      BUCK OUT+ (5.0–5.2 V) ──► servo board V rail (+ capacitor)
 BATTERY – ──────────────────┴──► L298N GND, Uno GND, BUCK IN–;  BUCK OUT– ──► servo board G rail
```

- **Set the buck to 5.0–5.2 V with a multimeter BEFORE you connect the servos.**
- On the L298N pull off the **ENA and ENB jumpers** (the Uno sets the speed) and **leave 5V-EN on**.
  Its 5 V terminal then powers the HC-SR04.
- All grounds are joined: battery –, L298N GND, Uno GND, buck OUT– and the servo board.

**Signals (Arduino Uno pins)**

| Pin | To | Note |
|---|---|---|
| D0 (RX) | HC-05 **TXD** | Unplug this wire while uploading |
| D1 (TX) | HC-05 **RXD through a divider** | D1 → 1 kΩ → RXD, and RXD → 2 kΩ → GND (5 V → 3.3 V) |
| D2 | free | |
| D3 | Buzzer + (– to GND) | Optional |
| D4 | Headlights: 220 Ω → both LED anodes, cathodes to GND | Optional |
| D5 | L298N **ENB** | PWM speed, right side |
| D6 | L298N **ENA** | PWM speed, left side |
| D7 / D8 | L298N **IN4 / IN3** | Right side direction |
| D9 / D10 | L298N **IN2 / IN1** | Left side direction |
| D11 / D12 | HC-SR04 **TRIG / ECHO** | VCC from the L298N 5 V terminal, GND to the Uno |
| D13 | on-board LED | Blinks when idle, on while driving |
| A0 / A1 / A2 / A3 | Steering servos **FL / FR / RL / RR** | Through the servo board (S pins) |
| A4 / A5 | Mast **pan / tilt** servo | Through the servo board |
| OUT1 / OUT2 | The 3 **left** motors in parallel | All red wires in OUT1, all black in OUT2 |
| OUT3 / OUT4 | The 3 **right** motors in parallel | All red wires in OUT3, all black in OUT4 |

**HM-10 instead of the HC-05 (for iPhones):** connect it exactly the same way: the same four wires on the same pins, with the same divider on RXD, at the same 9600 baud. The Arduino code doesn't change. Choose an HM-10 (or a BT05 / JDY-08 clone) on a breakout board marked VCC 3.6–6 V, so it can run from 5 V.


Why these pins: the Servo library takes over the timer of D9/D10 and the buzzer (`tone()`) the timer of
D3/D11, so D5 and D6 are the only PWM pins left for the motors.

The **servo board** is a small perfboard with three rails (S per servo, a shared V and G). The 6 servos
plug into its 3-pin headers, the buck's 5 V feeds V and G, and one jumper per servo goes from its S pin
to A0–A5. The HC-05 also takes its 5 V and GND from this board.

Label each cable (FL, FR, RL, RR, PAN, TILT, L-motors, R-motors) before you close the body. It saves a lot of guessing.

## 6. Assembly

**Tools:** small Phillips screwdriver, 2.5 mm Allen key, 5.5 mm spanner or pliers for the M3 nuts,
soldering iron, side cutters, multimeter.

### Which part goes where

| Part | Where it goes | Fixed with |
|---|---|---|
| Body (printed) | The centre box. Electronics inside, rockers on its sides. | — |
| Deck (printed) | The lid. Carries the switch, mast, differential bar and decorations. | 4 × M3 × 10 into the corner posts |
| 6 wheel legs (printed) | One per wheel. The TT motor bolts inside, the wheel goes on its shaft. | 2 × M3 × 30 + nuts per motor |
| 6 wheels (printed) | On the motor D-shafts | Press fit + M2 × 8 into the shaft end |
| 4 steering brackets (printed) | Under the ends of the rockers and bogies. The steering servo hangs in them, shaft down. | 2 × M3 × 25 + nuts to the beam, servo flange screws |
| 2 rockers (printed) | Long beams, pivot on the body sides. Front steering corner at the front end. | M3 × 20 + nut in the hex trap |
| 2 bogies (printed) | Pivot under the rear of the rockers. Middle wheel + rear steering corner. | M3 × 25 + nyloc |
| Differential bar + 2 links (printed) | On top of the deck, links down to the front of each rocker | M3 × 25 pivot, 4 × M3 × 20, all with nyloc |
| Mast + head (printed) | Mast on the pan servo, head on the tilt servo, HC-SR04 in the head | Servo horn screws |
| RTG, antenna, robot arm (printed) | Decorations at the rear, on the deck and on the front wall | Pegs / 2 × M3 × 10 |

### Step 1: Print the parts

![Step 1: printed parts](Images/guide/guide_01_printed_parts.png)

Print the 6 beds (section 3). Clean the holes with a 3 mm drill by hand if a bolt is tight, especially
the pivot holes: they must turn freely.

### Step 2: Wheel modules (make 6)

![Step 2: wheel module](Images/guide/guide_02_wheel_module.png)

Put a TT motor inside each wheel leg with its wires pointing up and the shaft through the big hole.
Fix it with 2 × M3 × 30 and nuts through the long motor holes. Push a wheel onto the D-shaft and fix it
with an M2 × 8 screw into the shaft end. Solder 2 wires (about 30 cm) to each motor and mark the red
(+) one.

### Step 3: Steering corners (make 4)

![Step 3: steering corner](Images/guide/guide_03_steering_corner.png)

Hang an MG90S in each steering bracket, **shaft down**, and fix it with its 2 flange screws. Screw the
double-arm horn onto the top plate of a wheel leg (front and rear legs only). Do **not** push the horn
onto the servo yet: that happens in step 10 in calibrate pose.

### Step 4: Rocker-bogie sides (make a left and a right)

![Step 4: rocker-bogie side](Images/guide/guide_04_rocker_bogie.png)

Bolt a steering bracket under the front end of each rocker and under the rear end of each bogie
(2 × M3 × 25 + nuts each). Screw the middle wheel leg straight under the bogie with 2 × M3 × 12 (no
steering). Join the bogie to the rocker with an M3 × 25 bolt, **head on the rocker's inner (body)
side** and the nyloc nut outside on the bogie: tighten only until the bogie still swings freely. The
two sides are mirror images.

### Step 5: Electronics into the body

![Step 5: electronics](Images/guide/guide_05_electronics.png)

Screw the Uno (USB to the rear wall) and the L298N onto the stand-offs with M3 × 6. Stick the battery
holder, the buck converter (set it to 5.0 V first!) and the HC-05 with foam tape or velcro. Build the
small servo board and wire everything as in section 5, but leave the motor and servo plugs free for now.

### Step 6: Mount both sides on the body

![Step 6: sides on the body](Images/guide/guide_06_sides_on_body.png)

Push an M3 × 20 bolt from inside the body through the pivot hole, put the rocker on it and screw an
M3 nut into the hex trap on the outer face of the rocker. Snug, not tight: the rocker must swing. Lead the motor and
servo cables through the body slots and connect them (left motors to OUT1/OUT2, right motors to
OUT3/OUT4, steering servos to A0–A3 on the servo board).

### Step 7: Deck and differential bar

![Step 7: deck and differential](Images/guide/guide_07_deck_differential.png)

Snap the rocker switch into the deck and wire it. Bolt the differential bar to the deck with the
M3 × 25 pivot bolt and a nyloc nut. Connect each end of the bar to the front of its rocker with a link
(M3 × 20 + nyloc at both ends). Put the deck on and fix it with 4 × M3 × 10. Now push one side of the
rover down: the other side must rise. If it binds, loosen the pivot nuts a little.

### Step 8: Camera mast

![Step 8: camera mast](Images/guide/guide_08_mast.png)

Fix the pan SG90 under the deck (shaft up through the deck), the tilt SG90 in the top of the mast, and
clip the HC-SR04 into the front of the head. Run the 4 sensor wires and the tilt servo cable down
through the mast. Leave the mast and head off their horns until step 10.

### Step 9: Mars look: RTG, antenna and robot arm

![Step 9: decorations](Images/guide/guide_09_decorations.png)

Push the RTG into the cradle at the rear, the high-gain antenna into its deck hole, and screw the
robot arm onto the front wall with 2 × M3 × 10.

### Step 10: Upload, calibrate and fit the horns

![Step 10: finished](Images/guide/guide_10_finished.png)

1. **Upload the sketch** (section 7) and switch on. It plays 3 rising beeps.
2. Send `C` (or tap **CALIBRATE** in the app). Every servo goes to its centre.
3. Now push on the horns: each corner wheel **pointing straight ahead**, the mast with the **head
   facing forward**, the head **level**. Turn a horn one spline tooth at a time until it is as close as
   possible, then fix it with the horn screw.
4. **Trim** the last few degrees (section 8), pair the phone (section 9) and drive.

## 7. Arduino code

1. Open `Arduino/NafsanMarsR1/NafsanMarsR1.ino` in the Arduino IDE (the `Servo` library is built in).
2. Board: **Arduino Uno**.
3. **Unplug the HC-05 / HM-10 (or its TXD wire) while uploading.** It shares D0/D1 with USB. Plug it back in after.
4. Upload. You can test without the phone: open the Serial Monitor at 9600 baud and type `C`, `F`, `S`.

**Behaviour**

- **Manual:** hold a direction in the app. The rover drives while you hold and stops when you let go.
  The wheels steer first and the motors start only once the wheels point the right way.
- **Soft start:** the motor speed ramps up and down, which is easier on the gearboxes and the L298N.
- **Wall stop:** in manual mode it refuses to drive forward into something closer than 15 cm in front of the eyes.
- **Auto explore:** it drives forward while the mast looks around. If something is closer than 30 cm it
  stops, looks left, looks right, and turns towards the clearer side (or backs off if both are blocked).
- **Panorama:** the mast makes a slow look around and comes back to the front.
- **Failsafe:** the app repeats the held button every 200 ms. If the phone disconnects, the rover stops within 0.7 s.
- **Telemetry:** the app shows the distance the eyes see.
- **Ranges:** steering ±45°, pan ±80°, tilt –30° … +35°. `check_fit.py` tests all of them for collisions.

**Commands** (single characters, 9600 baud). Generic "Bluetooth RC car" apps work for F/B/L/R/S and the curves.

| Key | Action | Key | Action |
|---|---|---|---|
| F B S | forward, back, stop | G I H J | curves: fwd-left, fwd-right, back-left, back-right |
| L R | turn left / right on the spot | 0–9, q | speed slow … fast, q = maximum |
| P O | mast: look left / right | U u | mast: look up / down |
| N | mast: look straight ahead | K | panorama (look around) |
| W w | headlights on / off | V v | horn on / off |
| A M | auto explore / manual | C | calibrate: every servo to its centre |
| D | stop everything | # | app hello: turns on the failsafe and the telemetry |

## 8. Calibration (after assembly)

Send `C` (or tap **CALIBRATE**). Every servo goes to its centre. Look at the rover:

- All 4 corner wheels should point straight ahead.
- The head should face forward and be level.

A spline tooth is about 17°, so some will be a few degrees off. Correct them at the top of the
sketch: `STEER_TRIM[4]` (degrees, order FL, FR, RL, RR), `PAN_TRIM` and `TILT_TRIM`. Upload again.

**Directions.** Send `G` (forward + curve left): the **front** wheels must point **left** and the rear
wheels right. If a wheel turns the wrong way, flip its value in `STEER_DIR` from `-1` to `1`. The same
for the mast: `P` must turn the head left (`PAN_DIR`), `U` must look up (`TILT_DIR`).

**Motors.** Send `F`. If one side drives backwards, swap its two motor wires at the L298N, or set
`INVERT_LEFT` / `INVERT_RIGHT` to `true`. If one single wheel turns the wrong way, swap that motor's
wires: in a parallel group all 3 must turn the same way.

## 9. Phone app (Android, or iPhone with an HM-10)

| | |
|---|---|
| ![phone app](Images/phone_app.png) | 1. Go to **https://ai2.appinventor.mit.edu** (free, sign in with a Google account). <br><br> 2. **Projects → Import project (.aia) from my computer** → `PhoneApp/NafsanMars_Controller.aia`. <br><br> 3. **Build → Android App (.apk)**, scan the QR code with your phone and install it. (Or install **MIT AI2 Companion** to try it live without building.) <br><br> 4. Pair the HC-05 in the phone's **Settings → Bluetooth** (PIN **1234** or 0000). <br><br> 5. Open **NAFSAN MARS**, tap **CONNECT** and pick the HC-05. On Android 12+, allow "Nearby devices". |

The screen has:

- **D-pad:** forward, back, spin left/right and 4 curves. Hold to drive, let go to stop. ■ stops.
- **Speed slider** (1–10) and **MAX**.
- **Mast camera head:** look left / right / up / down, CENTRE, and PANORAMA.
- **LIGHTS** (toggle), **HORN** (hold), **ALL STOP** (stops everything, lights off).
- **Mode buttons:** MANUAL, AUTO EXPLORE, CALIBRATE.
- **Live readout:** the sonar distance in cm.

To change the app, edit `PhoneApp/build_aia.py` and run it; `PhoneApp/app_preview.py` redraws the
picture above.

### iPhone, or Android with an HM-10: the NAFSAN Robots app

iPhones can't talk to an HC-05 / HC-06; Apple only lets apps use Bluetooth LE. Fit an **HM-10** module instead
(see Wiring) and use the free **NAFSAN Robots** app (coming to the App Store and Google Play). It also works on
Android.

1. Switch the robot on. **Don't** pair the HM-10 in the phone's Bluetooth settings, because the app connects to
   it directly.
2. Open **NAFSAN Robots**. Pick **MARS Rover** as the robot and **Arduino** as the brain, then pick
   **HM-10** as the Bluetooth module.
3. Tap **CONNECT**, wait a few seconds and tap **HMSoft** (or **BT05**) in the list. The status turns green,
   and the HM-10's LED stops blinking.

The robot's controls are the same as in the Android app above.

## 10. Changing the design

```
cd CAD
pip install manifold3d numpy pillow
python rover_generator.py      # parts + pictures (CAD/build, Images)
python check_fit.py            # must end with "ALL CHECKS PASSED"
python bed_layouts.py          # print beds -> STL/
python design_sheet.py         # 2D design sheet -> Images/
python rover_wiring.py         # wiring diagram -> Images/
python assembly_guide.py       # step-by-step pictures -> Images/guide/
python animate.py              # 3D animation -> Images/mars_rover_animation.mp4 (about 45 minutes, needs ffmpeg)
python build_guide_pdf.py      # this README -> "NAFSAN MARS R1 - Build Guide.pdf" (needs Chrome or Edge)
```

**What `check_fit.py` tests (46 checks, all passing, see `CAD/check_fit_report.txt`):**

- **Parts:** every printed part is one solid piece.
- **Assembly:** the 58 parts of the assembled rover (printed parts, motors, servos, electronics, nuts) do not overlap.
- **Steering:** each corner turns −45° … +45° without hitting anything, also in the curve and spin poses.
- **Suspension:** every combination of rocker ±12° and bogies ±18°, with the wheels turning, is collision-free.
- **Camera mast:** pan −80° … +80° and tilt −30° … +35° are free.
- **Ground:** all 6 wheels touch flat ground, the body is 88 mm up, and with a 30 mm rock under any wheel all 6 still touch and the suspension stays in its tested range.
- **Differential bar:** it clears the deck over the whole rocker range.

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| Upload fails | Unplug the HC-05 TXD wire from D0. |
| Uno resets when the servos move, servos twitch | The servos need the buck's 5 V (3 A+) and the capacitor. Check that all grounds are joined. Charge the cells. |
| No response from the app | HC-05 TXD → D0, RXD → D1 through the divider. Baud 9600. Its LED blinks slowly once connected. |
| Motors hum but the rover does not move | Speed too low for the load: use speed 6–9. Check that the ENA/ENB jumpers are off and D5/D6 go to ENB/ENA. |
| Drives in a curve when it should go straight | Check the steering trims (section 8). One motor of a side may be wired backwards. |
| The rover stops by itself when driving forward | The wall stop: something is closer than 15 cm in front of the eyes (or the mast is looking at the deck: centre it with `N`). |
| The body leans or the suspension is stiff | The pivot nuts are too tight. Loosen them until the rockers and bogies swing by their own weight. |
| Slows down after a while | The cells are getting empty. The rover does not measure the battery: recharge when it gets slow. |
| The app can't find the HM-10 | Turn Bluetooth on, and on Android also allow "Nearby devices" (on older phones, Location). The module shows as **HMSoft**, **BT05** or **JDY-08**; don't pair it in Settings. Its LED blinks while waiting and stays on once connected. |

## Licence

© 2026 NAFSAN ROBOTICS. Everything here (3D designs, pictures, video, this guide and all the code) is
licensed **CC BY-NC-SA 4.0: non-commercial use only**. You may build, change and share it for personal,
school and club use if you credit NAFSAN ROBOTICS and share your changes the same way. Selling parts, kits,
robots or files, or using the code or designs commercially, needs written permission. See [LICENSE](LICENSE).

"NASA", "Curiosity" and "Perseverance" are named only to describe the style of the design. This is an
independent hobby project and is not affiliated with or endorsed by NASA.

Arduino is a trademark of Arduino SA. NAFSAN ROBOTICS is not connected with or endorsed by Arduino. LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this project.
