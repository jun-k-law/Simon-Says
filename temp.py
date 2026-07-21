import gc

gc.collect()

import board, digitalio, random
from time import sleep


# Helper to instantly create hardware pins without storing intermediate lists
def make_pin(pin, is_output=True):
    if not pin: return None
    io = digitalio.DigitalInOut(pin)
    if is_output:
        io.direction = digitalio.Direction.OUTPUT
    else:
        io.direction = digitalio.Direction.INPUT
        io.pull = digitalio.Pull.UP
    return io

# ACTS stores: (Input Pin, Output Pin, Text)
# Index 0-3: Position 1-4 | Index 4: Yellow | Index 5: Blue | Index 6: Tilt
ACTS = (
    (make_pin(board.D7, False), make_pin(board.D13), None),
    (make_pin(board.D6, False), make_pin(board.D12), None),
    (make_pin(board.D5, False), make_pin(board.D11), None),
    (make_pin(board.D4, False), make_pin(board.D10), None),
    (make_pin(board.D3, False), make_pin(board.D9), "YELLOW"),
    (make_pin(board.D2, False), make_pin(board.D8), "BLUE"),
    (make_pin(board.A0, False), None, "TILT!") 
)

LED_C = make_pin(board.A1) # Correct LED
LED_I = make_pin(board.A2) # Incorrect LED
BUZZ  = make_pin(board.A3) # Active Buzzer on Pin A3

gc.collect()

def beep(duration=0.08, count=1):
    """Flashes active buzzer HIGH/LOW for simple zero-RAM sound effects."""
    for _ in range(count):
        BUZZ.value = True
        sleep(duration)
        BUZZ.value = False
        sleep(0.04)

def led_state(state):
    """Turns all position/color LEDs on (1) or off (0)."""
    for a in ACTS:
        if a[1]: a[1].value = state
    if not state:
        LED_C.value = LED_I.value = False

def play_action(idx, is_fb=False):
    """Handles both game instructions and user feedback"""
    a = ACTS[idx]
    
    # 1. Print text if it exists (and it's not just button feedback)
    if a[2] and not is_fb: 
        print(a[2])
        
    # 2. Handle delays, buzzer sounds, and physical LEDs
    if idx >= 4 and not is_fb: 
        # Double beep cue for Tilt instruction
        if idx == 6:
            beep(0.05, 2)
        sleep(0.8)
    else:
        # Tilt feedback uses the Correct LED, others use their specific LED
        target_led = LED_C if idx == 6 else a[1]
        if target_led:
            target_led.value = True
            sleep(0.3 if (idx == 6 and is_fb) else 0.7)
            target_led.value = False

def get_input():
    tilt = ACTS[6][0]
    t_start = tilt.value
    
    while True:
        # Check standard buttons (Indices 0 to 5)
        for i in range(6):
            if not ACTS[i][0].value:
                while not ACTS[i][0].value: sleep(0.01)
                return i
                
        # Check Tilt Sensor
        if tilt.value != t_start:
            sleep(0.04) # Debounce
            if tilt.value != t_start:
                while tilt.value != t_start: sleep(0.01)
                return 6
        sleep(0.01)

# ==== Main Loop ====
print("=== Game Started ===")
sleep(0.5)

seq = []

while True:
    gc.collect()
    
    # 1. Add new random action (0 to 6)
    seq.append(random.randint(0, 6))
    
    # 2. Display sequence
    for x in seq:
        play_action(x)
        sleep(0.3)
        
    # 3. All LEDs on to indicate turn
    led_state(True)
    sleep(0.8)
    led_state(False)
    
    # 4. Await and compare user input
    success = True
    for target in seq:
        user_input = get_input()
        
        if user_input == target:
            LED_C.value = True
            play_action(user_input, is_fb=True)
            LED_C.value = False
        else:
            LED_I.value = True
            beep(0.2, 3) # Game Over: 3 longer alarm beeps
            play_action(user_input, is_fb=True)
            LED_I.value = False
            success = False
            break
            
    # 5. Round Resolution
    if success:
        led_state(True)
        sleep(0.4)
        led_state(False)
    else:
        LED_I.value = True
        sleep(1.0)
        led_state(False)
        seq.clear() # Empty list in-place to save memory
        gc.collect()
        sleep(1.0)