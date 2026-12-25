#!/usr/bin/env python3
"""Mini Lab Scope: shows the console's signals on the Linux desktop.
Needs only Python 3 with tkinter (sudo apt install python3-tk). Not yet run with a real console.
Usage: python3 mini_lab_scope.py [serial port]     No port: it looks for the console itself."""
import csv, glob, os, queue, sys, termios, threading, time, tkinter as tk
from tkinter import filedialog, ttk

BG, GRID, COL = '#17121f', '#3a3050', ('#ffd84d', '#4de1ff')
NAMES = ['S%d' % i for i in range(1, 9)]
RATES = ['1000', '5000', '20000', '50000', '100000', '200000', '400000']

class Link(threading.Thread):
    """Talks to the console over USB and hands finished captures to the window."""
    def __init__(self, port, out):
        super().__init__(daemon=True)
        self.port, self.out, self.cmds, self.run_it = port, out, queue.Queue(), True
    def find(self):
        if self.port:
            return self.port
        p = sorted(glob.glob('/dev/serial/by-id/*Pico*')) + sorted(glob.glob('/dev/ttyACM*'))
        return p[0] if p else None
    def run(self):
        while True:
            p = self.find()
            if not p:
                self.out.put(('state', 'No console found. Switch it on and check the link cable.'))
                time.sleep(1); continue
            try:
                fd = os.open(p, os.O_RDWR | os.O_NOCTTY)
                a = termios.tcgetattr(fd)
                a[0] = a[1] = a[3] = 0                              # raw bytes, no echo
                a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
                a[4] = a[5] = termios.B115200
                a[6][termios.VMIN], a[6][termios.VTIME] = 0, 10     # wait up to 1 s
                termios.tcsetattr(fd, termios.TCSANOW, a)
                termios.tcflush(fd, termios.TCIOFLUSH)
                self.out.put(('state', 'Connected on ' + p))
                self.talk(fd)
            except PermissionError:
                self.out.put(('state', 'No permission for %s. Run: sudo usermod -aG dialout $USER, then log in again.' % p))
            except OSError:
                self.out.put(('state', 'Connection lost. Trying again.'))
            try: os.close(fd)
            except Exception: pass
            time.sleep(1)
    def talk(self, fd):
        rest = b''
        while True:
            while not self.cmds.empty():
                os.write(fd, (self.cmds.get() + '\r').encode())
            if not self.run_it:
                time.sleep(.05); continue
            os.write(fd, b'x\r')
            got, t0 = 0, time.monotonic()
            while got < 2 and time.monotonic() - t0 < 4:
                d = os.read(fd, 65536)
                if not d:
                    if not os.path.exists(self.find() or ''): raise OSError
                    continue
                rest += d
                *lines, rest = rest.split(b'\n')
                for l in lines:
                    c = parse(l.decode('ascii', 'replace').strip())
                    if c:
                        self.out.put(('data', c)); got += 1

def parse(l):
    """One line from the console -> dict, or None if it is something else or damaged."""
    i = l.find('#')
    f = l[i:].split() if i >= 0 else []
    if len(f) != 8 or f[0] not in ('#A', '#B'):
        return None
    try:
        raw = bytes.fromhex(f[7]); n = len(raw) // 2
        full, zero, scale = int(f[3]), float(f[4]), float(f[5])
        v = [((raw[2*k] | raw[2*k+1] << 8) * 3.3 / full - zero) * scale for k in range(n)]
        return {'ch': 'AB'.index(f[0][1]), 'sig': int(f[1]), 'rate': int(f[2]), 'v': v,
                'ma': None if f[6] == '-' else float(f[6])} if n > 10 else None
    except (ValueError, ZeroDivisionError):
        return None

def rising(v):
    """Rising crossings of the middle level, with some hysteresis against noise."""
    lo, hi = min(v), max(v)
    if hi - lo < .15: return []
    mid, h, low, out = (lo + hi) / 2, (hi - lo) * .1, False, []
    for i in range(1, len(v)):
        if v[i] < mid - h: low = True
        elif low and v[i] >= mid: out.append(i); low = False
    return out

def freq(c):
    r = rising(c['v'])
    return (len(r) - 1) * c['rate'] / (r[-1] - r[0]) if len(r) > 1 else None

class App:
    def __init__(self, root, port):
        self.q, self.data = queue.Queue(), [None, None]
        self.link = Link(port, self.q)
        root.title('Mini Lab Scope'); root.configure(bg=BG); root.geometry('1000x640'); root.minsize(760, 460)
        st = ttk.Style(root); st.theme_use('clam'); st.configure('.', background=BG, foreground='#f3eefc', font=('DejaVu Sans', 11))
        st.configure('TButton', background='#5b2a91'); st.map('TButton', background=[('active', '#7440b0')])
        st.configure('TCombobox', fieldbackground='#ffffff', foreground='#17121f', arrowsize=16)
        bar = ttk.Frame(root, padding=8); bar.pack(fill='x')
        self.box = []
        for ch in (0, 1):
            tk.Label(bar, text='Signal ' + 'AB'[ch], bg=BG, fg=COL[ch], font=('DejaVu Sans', 11, 'bold')).pack(side='left', padx=(0, 4))
            b = ttk.Combobox(bar, values=NAMES, width=4, state='readonly'); b.set(NAMES[ch]); b.pack(side='left', padx=(0, 14))
            b.bind('<<ComboboxSelected>>', lambda e, ch=ch: self.link.cmds.put('ab'[ch] + self.box[ch].get()[1:])); self.box.append(b)
        ttk.Label(bar, text='Samples a second').pack(side='left', padx=(0, 4))
        self.rate = ttk.Combobox(bar, values=RATES, width=8, state='readonly'); self.rate.set('20000'); self.rate.pack(side='left', padx=(0, 14))
        self.rate.bind('<<ComboboxSelected>>', lambda e: self.link.cmds.put('r' + self.rate.get()))
        self.hold = ttk.Button(bar, text='Freeze', command=self.freeze); self.hold.pack(side='left', padx=3)
        ttk.Button(bar, text='Save CSV', command=self.save).pack(side='left', padx=3)
        self.c = tk.Canvas(root, bg=BG, highlightthickness=0); self.c.pack(fill='both', expand=True, padx=8)
        self.c.bind('<Configure>', lambda e: self.draw())
        self.state = tk.StringVar(value='Starting'); ttk.Label(root, textvariable=self.state, padding=8).pack(fill='x')
        self.root = root; self.link.start(); self.poll()
    def freeze(self):
        self.link.run_it = not self.link.run_it
        self.hold.config(text='Freeze' if self.link.run_it else 'Run')
    def poll(self):
        new = False
        while not self.q.empty():
            k, v = self.q.get()
            if k == 'state': self.state.set(v)
            elif self.link.run_it: self.data[v['ch']] = v; self.box[v['ch']].set(NAMES[v['sig'] - 1]); new = True
        if new: self.draw()
        self.root.after(40, self.poll)
    def draw(self):
        c, W, H = self.c, self.c.winfo_width(), self.c.winfo_height(); c.delete('all')
        if W < 50: return
        L, h = 62, (H - 20) // 2
        for ch in (0, 1):
            top, d = 26 + ch * h, self.data[ch]; hh = h - 40
            for k in range(5): y = top + hh * k / 4; c.create_line(L, y, W, y, fill=GRID)
            for k in range(11): x = L + (W - L) * k / 10; c.create_line(x, top, x, top + hh, fill=GRID)
            if not d:
                c.create_text(L + 10, top + 14, anchor='w', fill='#b8adcf', text='Waiting for signal ' + 'AB'[ch]); continue
            v = d['v']; lo, hi = round(min(v), 3) + 0.0, round(max(v), 3) + 0.0; mid, span = (lo + hi) / 2, max(hi - lo, .5) * 1.15
            show = len(v) // 2; r = [i for i in rising(v) if i <= len(v) - show]; s = r[0] if r else 0
            pts = []
            for i in range(show):
                pts += [L + (W - L) * i / (show - 1), top + hh / 2 - (v[s + i] - mid) / span * hh]
            c.create_line(*pts, fill=COL[ch], width=2)
            for k in range(5): c.create_text(L - 6, top + hh * k / 4, anchor='e', fill='#b8adcf', text='%.1f V' % (mid + span * (.5 - k / 4)))
            f = freq(d); t = show / d['rate'] / 10
            c.create_text(L, top - 13, anchor='w', fill=COL[ch], font=('DejaVu Sans', 11, 'bold'),
                text='%s: S%d    low %.2f V    high %.2f V    average %.2f V    %s' % ('AB'[ch], d['sig'], lo, hi, sum(v) / len(v) + 0.0,
                '' if f is None else ('%.2f kHz' % (f / 1000) if f >= 1000 else '%.1f Hz' % f)))
            c.create_text(W - 4, top - 13, anchor='e', fill='#b8adcf', text='%.3g ms a square' % (t * 1000) + ('' if d['ma'] is None or ch else '    card current %.1f mA' % d['ma']))
    def save(self):
        if not any(self.data): return
        n = filedialog.asksaveasfilename(defaultextension='.csv', initialfile=time.strftime('mini-lab-%Y%m%d-%H%M%S.csv'))
        if n: write_csv(n, self.data)

def write_csv(n, data):
    with open(n, 'w', newline='') as f:
        w = csv.writer(f); w.writerow([x for d in data if d for x in ('time_ms_S%d' % d['sig'], 'volts_S%d' % d['sig'])])
        ds = [d for d in data if d]
        for i in range(min(len(d['v']) for d in ds)):
            w.writerow([x for d in ds for x in ('%.4f' % (i * 1000 / d['rate']), '%.4f' % d['v'][i])])

if __name__ == '__main__':
    root = tk.Tk(); App(root, sys.argv[1] if len(sys.argv) > 1 else None); root.mainloop()
