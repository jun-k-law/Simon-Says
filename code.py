import gc
from time import sleep
import board
import digitalio
import displayio
import random

# Import the SSD1306 driver class explicitly
from adafruit_displayio_ssd1306 import SSD1306

# ____Setup_____
# <<<<<<<>>>>>>>

# 1. Force immediate cleanup 
gc.collect()

# 2. Dynamic Bus Import

I2CDisplayBus = None

if I2CDisplayBus is None:
    try:
        from i2cdisplaybus import I2CDisplayBus
    except ImportError:
        pass

if I2CDisplayBus is None:
    try:
        from displayio import I2CDisplayBus
    except ImportError:
        pass

if I2CDisplayBus is None:
    try:
        from busdisplay import I2CDisplayBus
    except ImportError:
        pass

if I2CDisplayBus is None:
    raise RuntimeError("Could not find I2CDisplayBus in this CircuitPython version!")


# 3. Hardware config and startup
# --- displayio OLED Setup ---
displayio.release_displays()

i2c = board.I2C()
display_bus = I2CDisplayBus(i2c, device_address=0x3C)

#CircuitPython automatically routes print() output to it
display = SSD1306(display_bus, width=128, height=64)

#74HC595 Shift Register Setup
data_pin = digitalio.DigitalInOut(board.D2)
clock_pin = digitalio.DigitalInOut(board.D3)
latch_pin = digitalio.DigitalInOut(board.D4)

data_pin.direction = digitalio.Direction.OUTPUT
clock_pin.direction = digitalio.Direction.OUTPUT
latch_pin.direction = digitalio.Direction.OUTPUT

# ___<LED Setup>___

#TODO: change leds to correct board pins
led_1 = digitalio.DigitalInOut(board.D2)
led_1.direction = digitalio.Direction.OUTPUT

led_2 = digitalio.DigitalInOut(board.D3)
led_2.direction = digitalio.Direction.OUTPUT

led_3 = digitalio.DigitalInOut(board.D4)
led_3.direction = digitalio.Direction.OUTPUT

led_4 = digitalio.DigitalInOut(board.D5)
led_4.direction = digitalio.Direction.OUTPUT

led_5 = digitalio.DigitalInOut(board.D6)
led_5.direction = digitalio.Direction.OUTPUT

led_6 = digitalio.DigitalInOut(board.D7)
led_6.direction = digitalio.Direction.OUTPUT

led_red = digitalio.DigitalInOut(board.D8)
led_red.direction = digitalio.Direction.OUTPUT

led_green = digitalio.DigitalInOut(board.D9)
led_red.direction = digitalio.Direction.OUTPUT

led_yellow = digitalio.DigitalInOut(board.D10)
led_red.direction = digitalio.Direction.OUTPUT

led_blue = digitalio.DigitalInOut(board.D11)
led_red.direction = digitalio.Direction.OUTPUT


buttons = (board.D0, board.D1, board.A0, board.A1, board.A2, board.A3, board.A4, board.A5, board.D12, board.D13)

# ____Information_and_Codes_____
# <<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>

class Action:
    POS_1 = 1
    POS_2 = 2
    POS_3 = 3
    POS_4 = 4
    POS_5 = 5
    POS_6 = 6
    RED = 7
    GREEN = 8
    YELLOW = 9
    BLUE = 10

#TODO: add the rest of the leds later (replace led_temps)
actions = {
    Action.POS_1: {"type": "LED", "pin": led_1},
    Action.POS_2: {"type": "LED", "pin": led_2},
    Action.POS_3: {"type": "LED", "pin": led_temp},
    Action.POS_4: {"type": "LED", "pin": led_temp},
    Action.POS_5: {"type": "LED", "pin": led_temp},
    Action.POS_6: {"type": "LED", "pin": led_temp},
    Action.RED: {"type": "screen", "text": "RED"},
    Action.GREEN: {"type": "screen", "text": "GREEN"},
    Action.YELLOW: {"type": "screen", "text": "YELLOW"},
    Action.BLUE: {"type": "screen", "text": "BLUE"},
}


# ____Functions_____
# <<<<<<<<<>>>>>>>>>>

# ___<Hardware Functions>___
def write_leds(pattern): #Pushes an 8-bit pattern out to the 74HC595 shift register MSB first.
    latch_pin.value = False
    for i in range(7, -1, -1):
        clock_pin.value = False
        data_pin.value = bool((pattern >> i) & 0x01)
        clock_pin.value = True
    latch_pin.value = True

def set_single_led(index): #Turns on exactly one LED (0-7), all others off.
    write_leds(1 << index)

def all_leds_off(): #Turns all LEDs off.
    write_leds(0x00)

def update_display(status_text): #Clears the OS terminal and redraws the UI using ANSI escape codes.
    print("\x1b[2J\x1b[H", end="") # Clears screen and homes cursor
    print("Simon Says: SIPP 2026")
    print("Phase 1: HW Test")
    print("OLED & Reg: OK")
    print("-" * 20)
    print(status_text)
    gc.collect()


#TODO: add function to turn on LED for a limited time


# ___<Game Functions>___

# Recieves an action code and runs its corresponding action
def run_action(action_code):
    action = actions.get(action_code)

    if action:
        type = action["type"]
        if type == "LED":
            pin = action["pin"]
            pin.value = True
        elif type == "screen":
            #print("temp-- show message on screen: " + action["text"])
            update_display(action["text"])
        else:
            print("Error: action code does not exist")


# Returns an action code selected at random
def select_random_action():
    available_actions = list(actions.keys())
    return random.choice(available_actions)


# ____Main_Code_____
# <<<<<<<<<>>>>>>>>>>

# 5. Main Loop
# Clear the screen once before starting
print("\x1b[2J\x1b[H", end="")
print("=== Phase 1 Hardware Diagnostic Running ===")
all_leds_off()
sleep(0.5)

while True:
    # Step 1: Forward Chasing Sequence
    update_display("Test: LED Chase >>")
    for i in range(8):
        set_single_led(i)
        sleep(0.2)
    all_leds_off()
    sleep(0.3)

    # Step 2: Reverse Chasing Sequence
    update_display("Test: LED Chase <<")
    for i in range(7, -1, -1):
        set_single_led(i)
        sleep(0.2)
    all_leds_off()
    sleep(0.3)

# Step 3: Checking
    update_display("Test: Flash ALL ON")
    write_leds(0xFF)
    sleep(0.4)
    
    update_display("Test: Flash ALL OFF")
    write_leds(0x00)
    sleep(0.4)


#test