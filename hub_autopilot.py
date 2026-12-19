# LEGO AUTOPILOT – program pro LEGO hub (SPIKE Prime, Essential, Inventor…) s firmwarem Pybricks.
# Stránka v Bluefy ho nahraje a spustí sama. Povely chodí po Bluetooth jako řádky:
#   "forward 35", "backward 35", "left 35", "right 35", "stop 0"
try:
    from pybricks.hubs import ThisHub as HubClass
except ImportError:
    try:
        from pybricks.hubs import PrimeHub as HubClass
    except ImportError:
        from pybricks.hubs import EssentialHub as HubClass
from pybricks.pupdevices import Motor
from pybricks.parameters import Port, Direction, Color
from pybricks.tools import wait, StopWatch
from usys import stdin
from uselect import poll

# ---- NASTAVENÍ AUTA -------------------------------------------------------
LEFT_PORT = Port.A      # levý pojezdový motor
RIGHT_PORT = Port.B     # pravý pojezdový motor
LEFT_DIR = Direction.CLOCKWISE        # (prohozeno 19. 12. – jezdilo obráceně)
RIGHT_DIR = Direction.COUNTERCLOCKWISE
MAX_DEG_S = 1000       # °/s při 100 % (motor sám omezí na své maximum)
TURN_FACTOR = 0.6       # jak ostře zatáčí (0–1) při otáčení na místě
WATCHDOG_MS = 1500    # zastav, když 1,5 s nepřijde povel ani ping (ztráta spojení)
# ---------------------------------------------------------------------------

hub = HubClass()
try:
    left = Motor(LEFT_PORT, LEFT_DIR)
except OSError:
    print("CHYBA: na portu A neni motor")
    raise SystemExit
try:
    right = Motor(RIGHT_PORT, RIGHT_DIR)
except OSError:
    print("CHYBA: na portu B neni motor")
    raise SystemExit

keyboard = poll()
keyboard.register(stdin)
clock = StopWatch()

def drive(l, r):
    # rychlost v % -> °/s; run() drží otáčky i pod zátěží (dc při 35 % auto neutáhne)
    left.run(MAX_DEG_S * max(-100, min(100, l)) // 100)
    right.run(MAX_DEG_S * max(-100, min(100, r)) // 100)

def stop():
    left.stop()
    right.stop()

def handle(line):
    parts = line.split()
    if not parts:
        return
    cmd = parts[0]
    speed = int(parts[1]) if len(parts) > 1 else 35
    t = int(speed * TURN_FACTOR)
    if cmd == "forward":
        drive(speed, speed); hub.light.on(Color.GREEN)
    elif cmd == "backward":
        drive(-speed, -speed); hub.light.on(Color.ORANGE)
    elif cmd == "left":
        drive(-t, t); hub.light.on(Color.CYAN)
    elif cmd == "right":
        drive(t, -t); hub.light.on(Color.CYAN)
    elif cmd == "stop":
        stop(); hub.light.on(Color.MAGENTA)
    elif cmd == "ping":
        return
    print("ok", cmd)

hub.light.on(Color.MAGENTA)
print("ready")
buf = ""
while True:
    try:
        while keyboard.poll(0):
            c = stdin.buffer.read(1)
            if not c:
                break
            if c == b"\n":
                handle(buf.strip())
                buf = ""
                clock.reset()
            elif c != b"\r":
                buf += chr(c[0])   # Pybricks bytes nemá .decode()
        if WATCHDOG_MS and clock.time() > WATCHDOG_MS:
            stop()
            clock.reset()
    except Exception as e:
        print("CHYBA:", e)
        buf = ""
    wait(10)
