# Mini Lab Console

A desktop electronics learning console with 13 plug-in topic cards, plus 11 smaller cards built from book circuits. Cards cover 555 timers, op amps, filters, audio, transistors, logic, counters, light and infrared, sensors, solar and motors, AM radio, Arduino, and a blank card for your own circuits.

![Console with a card plugged in](images/console-printed.png)

> **Untested first version, revision C.** The boards pass KiCad's checks for connections and spacing, but none has been built or powered, and the code has not run on real hardware. Have someone who knows electronics check the design before you switch it on. Order the console and card 01 first, and prove those before you order more.

## What it has

- Test points on every card, plus eight signal lights and sockets on the console
- A 2.42 inch screen and an HDMI output, both meant to show live signals
- USB-C for power and data
- Two BNC scope outputs and a probe header for USB oscilloscopes
- Headphone jack, speaker, and a header for a Bluetooth audio receiver
- +5 V, +9 V and -9 V supplies. Low voltage only

It runs on a Raspberry Pi Pico 2 W.

## What is in each folder

| Folder | Contents |
| --- | --- |
| `docs` | Build guide (start here) and cost sheet |
| `gerbers` | One zip per board, ready to upload to a board maker |
| `kicad` | Editable board files (KiCad 7) |
| `parts-lists` | One list per board, plus a list for everything |
| `firmware` | CircuitPython code for the screens |
| `case-3d/stl` | Printable case parts, in millimeters |
| `case-3d/source` | Editable 3D source text |
| `project-cards` | Book project cards: gerbers, KiCad files, parts lists and guide |
| `aluminum-parts` | Optional metal case and card top, as STEP files |
| `images` | Pictures of the boards and case |

## Printed parts

| File | Print |
| --- | --- |
| `case-cover.stl`, `case-tray.stl`, `card-guide.stl` | 1 each |
| `knob.stl`, `button.stl` | 4 each |
| `card-grip.stl` | 1 for each card |

The two case halves need a bed of about 230 x 160 mm. Test one knob and one button first, because the press fits are untested.

## Safety

- Power it from USB only. Never connect wall power to any part of it.
- Card 10: relay contacts 12 V DC or less, NiMH cells only, never lithium.
- Never plug in the USB-C socket and the Pico's own micro-USB socket at the same time.

## Cards

![Card fronts](images/card-fronts.png)

![Card backs](images/card-backs.png)

## Version with a Linux computer inside

`linux-computer` holds a deeper case bottom, a scope program and a guide for putting an Olimex A64-OLinuXino inside the console. The console board does not change. Untested.

![Console with Linux](images/console-linux.png)

## More in this repository

| Folder | What it holds |
|---|---|
| `project-cards` | 24 small cards with breakout ports: order files, parts and wiring lists, guide |
| `linux-computer` | The version with a Linux computer inside |
| `docs` | Build guide, overview and costs |
| `media` | Commercial and theme music |
| `tools` | The scripts that draw the boards, run the simulations and make the guides. They need KiCad 7, freerouting and ngspice, and some paths point to the computer they were written on |

## Book project cards

`project-cards` holds 24 smaller cards. Cards 101 to 1101 are circuits adapted from Forrest M. Mims III's notebooks, credited by book and page on the card. Cards 01 to 12 are the topic cards made smaller. Card 14 is a plain breakout card. Every one has a 2x24 breakout port for wiring it to a breadboard. These are untested too. See the guide in that folder.

![Project cards](images/project-cards.png)

## License

No license has been chosen yet, so all rights are reserved.
