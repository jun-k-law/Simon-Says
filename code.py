import gc
from time import sleep
import board
import digitalio
import displayio
import random
import keypad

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

# button_pins = (board.D0, board.D1, board.A0, board.A1, board.A2, board.A3, board.A4, board.A5, board.D12, board.D13)
# led_pins  =   (board.D2, board.D3, board.D4, board.D5, board.D6, board.D7, board.D8, board.D9, board.D10, board.D11)
# text = (None, None, None, None, None, None, "RED", "GREEN", "YELLOW", "BLUE")

# board pins TBH, change later
correct_led = digitalio.DigitalInOut(board.D9)
correct_led.direction = digitalio.Direction.OUTPUT

incorrect_led = digitalio.DigitalInOut(board.D8)
incorrect_led.direction = digitalio.Direction.OUTPUT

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

#    ACTION CODE  |  INPUT   |  OUTPUT  | TEXT      
CONFIG = [
    (Action.POS_1 , board.D0 , board.D2 , None    ),
    (Action.POS_2 , board.D1 , board.D3 , None    ),
    (Action.POS_3 , board.A0 , board.D4 , None    ),
    (Action.POS_4 , board.A1 , board.D5 , None    ),
    (Action.POS_5 , board.A2 , board.D6 , None    ),
    (Action.POS_6 , board.A3 , board.D7 , None    ),
    (Action.RED   , board.A4 , board.D8 , "RED"   ),
    (Action.GREEN , board.A5 , board.D9 , "GREEN" ),
    (Action.YELLOW, board.D12, board.D10, "YELLOW"),
    (Action.BLUE  , board.D13, board.D11, "BLUE"  )
]

button_pins = tuple(item[1] for item in CONFIG)
button_pad = keypad.Keys(button_pins, value_when_pressed=False, pull=True)

led_pins = tuple(item[2] for item in CONFIG)

LEDs = []

for pin in led_pins:
    led = digitalio.DigitalInOut(pin)
    led.direction = digitalio.Direction.OUTPUT
    LEDs.append(led)

# actions = {
#     code: {"led": led, "text": text}
#     for code, btn_pin, led_pin, text in CONFIG
#     for led in LEDs if led.pin == led_pin
# }

actions = {
    CONFIG[i][0]: {"led": LEDs[i], "text": CONFIG[i][3]}
    for i in range(len(CONFIG))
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

#TODO: turns all the leds on for one second
def all_leds_on():
    pass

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
def run_instruction(action_code):
    action = actions.get(action_code)

    if action:
        if action["text"]:
            #print("temp-- show message on screen: " + action["text"])
            update_display(action["text"])
        else:
            # turn on action["led"] for 1 second
            led_on(action["led"])
    else:
        print("Error: action code does not exist")

# Turn on LED as user clicks corresponding button to see input
def run_feedback(action_code):
    action = actions.get(action_code)
    if action:
        # turn on action["led"] for 1 second
        led_on(action["led"])
    else:
        print("Error: action code does not exist")

def await_input():
    # Clear old presses
    button_pad.events.clear()
    
    while True:
        # Check for an event
        event = button_pad.events.get()
        
        if event and event.pressed:
            # event.key_number gives the index (0 through 9) corresponding to the CONFIG table
            button_index = event.key_number
            
            # Use that index to look up the Action Code from the CONFIG table
            # CONFIG[button_index][0] is the Action code in that row
            action_code = CONFIG[button_index][0]
            
            return action_code
        

def record_and_compare_input(action_sequence):
    i = 0
    while i < len(action_sequence):
        action_code = await_input()
        if action_code == action_sequence[i]:
            show_correct_input(action_code) #TODO
        else:
            show_incorrect_sequence(action_code) #TODO
            return False
        
        i = i+1
    
    return True


#TODO: does whatever we want to signal a correct press
def show_correct_input(action_code):
    #turn correct light on
    run_feedback(action_code)
    #turn correct light off
    #add sound if needed

#TODO: does whatever we want to signal a correct full sequence
def show_correct_sequence():
    pass

#TODO: does whatever we want to signal an incorrect input (when this happens, the user starts over)
def show_incorrect_sequence(action_code):
    #turn incorrect light on
    run_feedback(action_code)
    #turn incorrect light off
    #add sound if needed

#TODO: game over
def game_over():
    # turn red light on for 1 second
    led_on(incorrect_led)
    # display game over message
    update_display("Game Over")
    # turn all leds off
    all_leds_off()
    # restart
    update_display("Restarting game...")

    
def display_action_sequence(action_sequence):
    for action_code in action_sequence:
        run_instruction(action_code)


# Returns an action code selected at random
def select_random_action():
    available_actions = list(actions.keys())
    return random.choice(available_actions)

# Turn on corresponding LED for one second then turn off
def led_on(led): # pass in led object
    # grab led it corresponds to
    led.value = True
    sleep(1)
    led.value = False
    
# Turn on all LEDS for one second then turn off
def all_leds_on(LED_list): # pass in list of leds
    for led in LED_list:
        led.value = True
    sleep(1)
    for led in LED_list:
        led.value = False

'''
# Turn on red LED indicator for a mistake
def mistake_feedback():
    red_led = actions[Action.RED]["led"]
    red_led.value = True
    sleep(1)
    red_led.value = False
'''
    
# ____Main_Code_____
# <<<<<<<<<>>>>>>>>>>

# 5. Main Loop
# Clear the screen once before starting
print("\x1b[2J\x1b[H", end="")
print("=== Phase 1 Hardware Diagnostic Running ===")
all_leds_off()
sleep(0.5)

action_sequence = []
while True:
    #list
    #randomize move --> select_random_action, #add to list
    action_sequence.append(select_random_action())
    #display action sequence
    display_action_sequence(action_sequence)
    #turn all of the lights on to indicate the sequence is complete
    all_leds_on() #TODO
    #wait for input
    correct = record_and_compare_input(action_sequence)
    if correct:
        show_correct_sequence() #TODO
        continue
    else:
        show_incorrect_sequence() #TODO
        game_over() #TODO
        break

    
