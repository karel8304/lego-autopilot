# LEGO AUTOPILOT – program pro LEGO hub (SPIKE Prime, Essential, Inventor…) s firmwarem Pybricks.
# Stránka v Bluefy ho nahraje a spustí sama. Povely chodí po Bluetooth jako řádky:
#   "forward 35", "backward 35", "left 35", "right 35", "stop 0",
#   trasa: "go <mm> <rychlost>", "turn <stupně> <rychlost>" -> hub odpoví "done"
try:
    from pybricks.hubs import ThisHub as HubClass
except ImportError:
    try:
        from pybricks.hubs import PrimeHub as HubClass
    except ImportError:
        from pybricks.hubs import EssentialHub as HubClass
from pybricks.pupdevices import Motor
from pybricks.parameters import Port, Direction, Color, Stop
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
# Rozměry posílá stránka povelem "cfg <kolo mm> <rozchod mm> <prohodit L/P 0/1> <prohodit vpřed/vzad 0/1>".
WHEEL_MM = 56
AXLE_MM = 100
# ---------------------------------------------------------------------------

hub = HubClass()
try:
    mot_a = Motor(LEFT_PORT, LEFT_DIR)
except OSError:
    print("CHYBA: na portu A neni motor")
    raise SystemExit
try:
    mot_b = Motor(RIGHT_PORT, RIGHT_DIR)
except OSError:
    print("CHYBA: na portu B neni motor")
    raise SystemExit
left, right = mot_a, mot_b

keyboard = poll()
keyboard.register(stdin)
clock = StopWatch()
moving = False          # právě probíhá krok trasy (go/turn)
flip = 1                # -1 = prohodit vpřed a vzad (posílá stránka v cfg)

def drive(l, r):
    # rychlost v % -> °/s; run() drží otáčky i pod zátěží
    left.run(flip * MAX_DEG_S * max(-100, min(100, l)) // 100)
    right.run(flip * MAX_DEG_S * max(-100, min(100, r)) // 100)

def stop():
    global moving
    moving = False
    left.stop()
    right.stop()

def move(deg_l, deg_r, speed):
    # krok trasy: obě kola o přesný úhel, neblokuje (hotovo hlásí smyčka)
    global moving
    v = max(100, MAX_DEG_S * speed // 100)
    left.run_angle(v, flip * deg_l, Stop.BRAKE, False)
    right.run_angle(v, flip * deg_r, Stop.BRAKE, False)
    moving = True

def handle(line):
    global left, right, WHEEL_MM, AXLE_MM, flip
    parts = line.split()
    if not parts:
        return
    cmd = parts[0]
    if cmd == "ping":
        return
    if cmd == "cfg":
        WHEEL_MM = float(parts[1])
        AXLE_MM = float(parts[2])
        if parts[3] == "1":
            left, right = mot_b, mot_a
        else:
            left, right = mot_a, mot_b
        flip = -1 if len(parts) > 4 and parts[4] == "1" else 1
        print("ok cfg")
        return
    speed = int(parts[-1]) if len(parts) > 1 else 35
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
    elif cmd == "go":           # go <mm> <rychlost %>
        d = float(parts[1]) * 360 / (3.14159 * WHEEL_MM)
        move(d, d, speed); hub.light.on(Color.GREEN)
    elif cmd == "turn":         # turn <° doprava (+) / doleva (-)> <rychlost %>
        d = float(parts[1]) * AXLE_MM / WHEEL_MM
        move(d, -d, max(20, speed // 2)); hub.light.on(Color.CYAN)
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
        if moving and left.done() and right.done():
            moving = False
            hub.light.on(Color.MAGENTA)
            print("done")
        if WATCHDOG_MS and clock.time() > WATCHDOG_MS:
            stop()
            clock.reset()
    except Exception as e:
        print("CHYBA:", e)
        buf = ""
    wait(10)
