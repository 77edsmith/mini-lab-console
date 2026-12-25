# Mini Lab Console, board revision C - starter code for Raspberry Pi Pico 2 W
# CircuitPython 9.2 or newer. NOT YET RUN ON REAL HARDWARE.
# Copy to the CIRCUITPY drive: this file, plus these from the Adafruit library bundle, in /lib:
#   adafruit_ssd1306, adafruit_framebuf, adafruit_bus_device, adafruit_display_text
# and font5x8.bin (from the adafruit_framebuf examples) next to this file.
#
# The HDMI monitor and the small screen both show signals A and B.
# Hold button 4 for 1 second: next signal on A.  Hold button 3: next signal on B.
# Over USB serial: a1..a8, b1..b8, r<samples per second>, d (print samples as CSV)
#   x (send both signals to the Linux scope program in one go)
import sys, time, array, binascii
import board, busio, digitalio, analogio, analogbufio, supervisor
import displayio, picodvi, framebufferio, bitmaptools, terminalio
from adafruit_display_text import label
import adafruit_ssd1306

# ---- HDMI monitor: 320 x 240 picture, sent as 640 x 480
W, H = 320, 240
displayio.release_displays()
hdmi = None
try:
    fb = picodvi.Framebuffer(W, H, clk_dp=board.GP14, clk_dn=board.GP15,
                             red_dp=board.GP12, red_dn=board.GP13,
                             green_dp=board.GP18, green_dn=board.GP19,
                             blue_dp=board.GP16, blue_dn=board.GP17, color_depth=8)
    hdmi = framebufferio.FramebufferDisplay(fb, auto_refresh=False)
except (ValueError, MemoryError, RuntimeError) as e:
    print('No HDMI picture:', e)
pal = displayio.Palette(4)
pal[0], pal[1], pal[2], pal[3] = 0x000000, 0x404040, 0xFFFF00, 0x00FFFF
plot = displayio.Bitmap(W, H, 4)
root = displayio.Group()
root.append(displayio.TileGrid(plot, pixel_shader=pal))
name = [label.Label(terminalio.FONT, text=' ' * 40, color=c, x=4, y=y)
        for c, y in ((0xFFFF00, 8), (0x00FFFF, 128))]
amps = label.Label(terminalio.FONT, text=' ' * 16, color=0xFFFFFF, x=236, y=8)
for t in name + [amps]:
    root.append(t)
if hdmi:
    hdmi.root_group = root

# ---- small screen. Its CS pin is wired to ground, so the driver gets a stand-in
class NoPin:
    value = False
    def switch_to_output(self, value=False, **kw):
        self.value = value
spi = busio.SPI(board.GP2, MOSI=board.GP3)
try:
    oled = adafruit_ssd1306.SSD1306_SPI(128, 64, spi, digitalio.DigitalInOut(board.GP0),
                                        digitalio.DigitalInOut(board.GP1), NoPin())
except Exception as e:
    oled = None
    print('No small screen:', e)
try:
    i2c = busio.I2C(board.GP5, board.GP4, frequency=400_000)
except RuntimeError:
    i2c = None                 # current sensor module not fitted

def out(p):
    d = digitalio.DigitalInOut(p)
    d.switch_to_output(False)
    return d
def button(p):
    d = digitalio.DigitalInOut(p)
    d.switch_to_input()
    return d
MUX = [[out(p) for p in (board.GP6, board.GP7, board.GP8)],
       [out(p) for p in (board.GP9, board.GP10, board.GP11)]]
BTN = [button(p) for p in (board.GP20, board.GP21, board.GP22, board.GP28)]  # False = pressed
ADC = (board.GP26, board.GP27)

# Input divider: 220k from the signal, 68k to 3.3 V, 68k to ground.
# Check these against a meter, then adjust ZERO and SCALE for your board.
SCALE = (220 + 34) / 34
ZERO = 1.65 * 220 / 254

N = 640
buf = array.array('H', [0] * N)
rate = 20000                   # samples per second, 1000 to 400000

def capture(ch):
    a = analogbufio.BufferedIn(ADC[ch], sample_rate=rate)
    a.readinto(buf)
    a.deinit()

# Find out whether fast samples are 12-bit or 16-bit, by comparing with a normal reading
_a = analogio.AnalogIn(ADC[0]); _slow = _a.value; _a.deinit()
capture(0)
FULL = 4095 if _slow > 6 * (sum(buf) / N + 1) else 65535

def volts(raw):
    return (raw * 3.3 / FULL - ZERO) * SCALE

def pick(ch, n):
    for i, p in enumerate(MUX[ch]):
        p.value = bool((n >> i) & 1)

def milliamps():
    # INA219 module, 0.1 ohm shunt: 0.1 mA per bit
    if i2c is None or not i2c.try_lock():
        return None
    d = bytearray(2)
    try:
        i2c.writeto_then_readfrom(0x40, b'\x01', d)
    except OSError:
        return None
    finally:
        i2c.unlock()
    v = (d[0] << 8) | d[1]
    return (v - 65536 if v > 32767 else v) * 0.1

def trigger(mid):
    for i in range(1, N - W):
        if buf[i - 1] < mid <= buf[i]:
            return i
    return 0

def draw(ch):
    capture(ch)
    lo, hi = min(buf), max(buf)
    span = max(hi - lo, FULL // 160)
    s = trigger((lo + hi) // 2)
    top = 18 + 120 * ch
    bitmaptools.fill_region(plot, 0, top, W, top + 98, 0)
    for k in range(5):
        bitmaptools.draw_line(plot, 0, top + 24 * k, W - 1, top + 24 * k, 1)
    for k in range(0, W, 32):
        bitmaptools.draw_line(plot, k, top, k, top + 96, 1)
    last = None
    for x in range(W):
        y = top + 96 - (buf[s + x] - lo) * 96 // span
        if last is not None:
            bitmaptools.draw_line(plot, x - 1, last, x, y, 2 + ch)
        last = y
    a, b = volts(lo), volts(hi)
    name[ch].text = '%s: S%d  %.2f to %.2f V' % ('AB'[ch], sel[ch] + 1, a, b)
    if oled:
        base, last = 9 + 32 * ch, None
        for x in range(128):
            y = base + 21 - (buf[s + x] - lo) * 21 // span
            if last is not None:
                oled.line(x - 1, last, x, y, 1)
            last = y
        oled.text('%s%d %.1f/%.1fV' % ('AB'[ch], sel[ch] + 1, a, b), 0, 32 * ch, 1)

sel = [0, 1]
pick(0, 0); pick(1, 1)
held = [None] * 4
line = ''
while True:
    if oled:
        oled.fill(0)
    draw(0)
    draw(1)
    ma = milliamps()
    if ma is not None:
        amps.text = '%.1f mA' % ma
        if oled:
            oled.text('%dmA' % ma, 96, 0, 1)
    if hdmi:
        hdmi.refresh()
    if oled:
        oled.show()
    now = time.monotonic()
    for i, ch in ((3, 0), (2, 1)):
        if BTN[i].value:
            held[i] = None
        elif held[i] is None:
            held[i] = now
        elif now - held[i] > 1:
            sel[ch] = (sel[ch] + 1) % 8
            pick(ch, sel[ch])
            held[i] = now
    while supervisor.runtime.serial_bytes_available:
        c = sys.stdin.read(1)
        if c not in '\r\n':
            line += c
            continue
        try:
            if line[:1] in ('a', 'b') and 1 <= int(line[1:]) <= 8:
                ch = 'ab'.index(line[0])
                sel[ch] = int(line[1:]) - 1
                pick(ch, sel[ch])
            elif line[:1] == 'r':
                rate = min(400000, max(1000, int(line[1:])))
            elif line[:1] == 'x':
                ma = milliamps()
                for ch in (0, 1):
                    capture(ch)
                    print('#%s %d %d %d %.5f %.5f %s %s' % (
                        'AB'[ch], sel[ch] + 1, rate, FULL, ZERO, SCALE,
                        '-' if ma is None else '%.1f' % ma,
                        binascii.hexlify(buf).decode()))
            elif line[:1] == 'd':
                capture(0)
                print('us,volts')
                for i in range(N):
                    print('%d,%.3f' % (i * 1000000 // rate, volts(buf[i])))
        except ValueError:
            print('commands: a1-a8 b1-b8 r20000 d x')
        line = ''
