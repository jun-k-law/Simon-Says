import gc
gc.collect()

import board, digitalio, random
from time import sleep
from micropython import const

# const() saves memory by not creating a variable in RAM
T_WIDTH = const(20)
T_ROW = const(4) # Hardcoded to the middle row (8 / 2)

# Combined to save variables
CLR = "\033[2J\033[?25l"
RES = "\033[0m"

def print_c(text, color=RES):
    """Memory-efficient print using sep='' instead of f-strings."""
    if not text: return
    col = max(1, (T_WIDTH - len(text)) // 2)
    # This streams to the terminal sequentially, preventing MemoryErrors
    print(CLR, "\033[", T_ROW, ";", col, "H", color, text, RES, sep="", end="")

def clr_t():
    print(CLR, end="")

def m_pin(pin, is_out=True):
    if not pin: return None
    io = digitalio.DigitalInOut(pin)
    if is_out:
        io.direction = digitalio.Direction.OUTPUT
    else:
        io.direction = digitalio.Direction.INPUT
        io.pull = digitalio.Pull.UP
    return io

# ACTS stores: (Input Pin, Output Pin, Text, Color Code)
ACTS = (
    (m_pin(board.D7, False), m_pin(board.D13), None, None),
    (m_pin(board.D6, False), m_pin(board.D12), None, None),
    (m_pin(board.D5, False), m_pin(board.D11), None, None),
    (m_pin(board.D4, False), m_pin(board.D10), None, None),
    (m_pin(board.D3, False), m_pin(board.D9), "YELLOW", "\033[93m"),
    (m_pin(board.D2, False), m_pin(board.D8), "BLUE", "\033[94m"),
    (m_pin(board.A0, False), None, "TILT!", RES) 
)

LED_C = m_pin(board.A1)
LED_I = m_pin(board.A2)
BUZZ  = m_pin(board.A3)

gc.collect()

def beep(duration=0.08, count=1):
    for _ in range(count):
        BUZZ.value = True
        sleep(duration)
        BUZZ.value = False
        sleep(0.04)

def led_state(state):
    for a in ACTS:
        if a[1]: a[1].value = state
    if not state:
        LED_C.value = LED_I.value = False

def play_action(idx, is_fb=False):
    a = ACTS[idx]
    
    # a[2] is the text, a[3] is the color code
    if a[2] and not is_fb: 
        print_c(a[2], a[3])
        
    if idx >= 4 and not is_fb: 
        if idx == 6:
            beep(0.05, 2)
        else:
            beep(0.08, 1)
        sleep(0.8)
    else:
        t_led = LED_C if idx == 6 else a[1]
        if t_led:
            t_led.value = True
            sleep(0.3 if (idx == 6 and is_fb) else 0.7)
            t_led.value = False

def get_input():
    tilt = ACTS[6][0]
    t_start = tilt.value
    
    while True:
        for i in range(6):
            if not ACTS[i][0].value:
                while not ACTS[i][0].value: sleep(0.01)
                return i
                
        if tilt.value != t_start:
            sleep(0.04)
            if tilt.value != t_start:
                while tilt.value != t_start: sleep(0.01)
                return 6
        sleep(0.01)

# ==== Main Loop ====
sleep(1.0)
print_c("GET READY!")
sleep(2.0)
clr_t()
sleep(0.5)

seq = []

while True:
    gc.collect() # Crucial memory cleanup before each round starts
    
    seq.append(random.randint(0, 6))
    
    for x in seq:
        play_action(x)
        clr_t()
        sleep(0.6)
        
    led_state(True)
    sleep(0.8)
    led_state(False)
    
    success = True
    for target in seq:
        user_input = get_input()
        
        if user_input == target:
            LED_C.value = True
            play_action(user_input, is_fb=True)
            LED_C.value = False
        else:
            LED_I.value = True
            beep(0.2, 3) 
            play_action(user_input, is_fb=True)
            LED_I.value = False
            success = False
            break
            
    if success:
        led_state(True)
        sleep(0.4)
        led_state(False)
        
        print_c("ROUND " + str(len(seq) + 1))
        sleep(1.5) 
        clr_t()
        sleep(0.5)
        
    else:
        LED_I.value = True
        
        print_c("GAME OVER", "\033[91m") # Red text
        sleep(2.0)
        
        print_c("SCORE: " + str(len(seq) - 1))
        sleep(3.0)
        
        led_state(False)
        seq.clear() 
        gc.collect()
        
        print_c("GET READY!")
        sleep(2.0)
        clr_t()
        sleep(0.5)