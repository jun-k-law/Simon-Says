import gc

# 1. Force RAM cleanup right at boot
gc.collect()

import board
import digitalio
import random
from time import sleep

# ___<LED Setup>___

correct_led = digitalio.DigitalInOut(board.A1)
correct_led.direction = digitalio.Direction.OUTPUT

incorrect_led = digitalio.DigitalInOut(board.A2)
incorrect_led.direction = digitalio.Direction.OUTPUT

# ___<Tilt Sensor Setup>___
tilt_sensor = digitalio.DigitalInOut(board.A0)
tilt_sensor.direction = digitalio.Direction.INPUT
tilt_sensor.pull = digitalio.Pull.UP

# ____Information_and_Codes_____

class Action:
    POS_1 = 1
    POS_2 = 2
    POS_3 = 3
    POS_4 = 4
    YELLOW = 7
    BLUE = 8
    TILT = 9

#    ACTION CODE  |  INPUT   |  OUTPUT  | TEXT      
CONFIG = (
    (Action.POS_1 , board.D7 , board.D13 , None    ),
    (Action.POS_2 , board.D6 , board.D12 , None    ),
    (Action.POS_3 , board.D5 , board.D11 , None    ),
    (Action.POS_4 , board.D4 , board.D10 , None    ),
    (Action.YELLOW , board.D3 , board.D9 , "YELLOW"),
    (Action.BLUE , board.D2 , board.D8 , "BLUE"    ),
    (Action.TILT , board.A0 , None     , "TILT!"   )
)

# Initialize Push Buttons
button_pins = tuple(item[1] for item in CONFIG if item[0] != Action.TILT)
buttons = []
for pin in button_pins:
    btn = digitalio.DigitalInOut(pin)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    buttons.append(btn)

# Initialize LEDs
led_pins = tuple(item[2] for item in CONFIG if item[2] is not None)
LEDs = []
for pin in led_pins:
    led = digitalio.DigitalInOut(pin)
    led.direction = digitalio.Direction.OUTPUT
    LEDs.append(led)

# Pre-created tuple of action codes (Prevents heap allocation in loops)
AVAILABLE_ACTIONS = tuple(item[0] for item in CONFIG)

gc.collect()

# ____Functions_____

def get_config(action_code):
    """Helper function replacing the actions dictionary to save RAM."""
    for item in CONFIG:
        if item[0] == action_code:
            return item
    return None

def all_leds_off():
    for led in LEDs:
        led.value = False
    correct_led.value = False
    incorrect_led.value = False

def run_instruction(action_code):
    cfg = get_config(action_code)
    if cfg:
        text = cfg[3]
        pin = cfg[2]
        
        # 1. Print action text if it exists (YELLOW, BLUE, TILT!)
        if text:
            print(text)
            
        # 2. Skip lighting up physical LEDs if action is Yellow or Blue
        if action_code in (Action.YELLOW, Action.BLUE):
            sleep(0.8)  # Pause timing without lighting the LED
        elif action_code == Action.TILT:
            sleep(0.8)
        elif pin is not None:
            # Standard position LEDs light up normally
            idx = led_pins.index(pin)
            led_on(LEDs[idx])

def run_feedback(action_code):
    cfg = get_config(action_code)
    if cfg:
        if action_code == Action.TILT:
            correct_led.value = True
            sleep(0.4)
            correct_led.value = False
        elif cfg[2] is not None:
            # During user input feedback, show the physical LED for all buttons
            idx = led_pins.index(cfg[2])
            led_on(LEDs[idx])

def await_input():
    initial_tilt = tilt_sensor.value

    while True:
        # Check Buttons
        for i, btn in enumerate(buttons):
            if not btn.value:
                while not btn.value:
                    sleep(0.01)
                return CONFIG[i][0]

        # Check Tilt Sensor
        current_tilt = tilt_sensor.value
        if current_tilt != initial_tilt:
            sleep(0.04)
            if tilt_sensor.value != initial_tilt:
                while tilt_sensor.value != initial_tilt:
                    sleep(0.01)
                return Action.TILT

        sleep(0.01)

def record_and_compare_input(action_sequence):
    for target in action_sequence:
        user_input = await_input()
        if user_input == target:
            show_correct_input(user_input)
        else:
            show_incorrect_sequence(user_input)
            return False
    return True

def show_correct_input(action_code):
    correct_led.value = True
    run_feedback(action_code)
    correct_led.value = False

def show_correct_sequence():
    all_leds_on()

def show_incorrect_sequence(action_code):
    incorrect_led.value = True
    run_feedback(action_code)
    incorrect_led.value = False

def game_over():
    incorrect_led.value = True
    sleep(1.0)
    incorrect_led.value = False
    all_leds_off()

def display_action_sequence(action_sequence):
    for action_code in action_sequence:
        run_instruction(action_code)
        sleep(0.3)

def select_random_action():
    return random.choice(AVAILABLE_ACTIONS)

def led_on(led):
    led.value = True
    sleep(0.8)
    led.value = False

def all_leds_on():
    for led in LEDs:
        led.value = True
    sleep(0.8)
    for led in LEDs:
        led.value = False

# ____Main Code_____

print("\x1b[2J\x1b[H", end="")
print("=== Game Started ===")
sleep(0.5)

action_sequence = []

while True:
    gc.collect()  # Collect RAM before every round
    
    action_sequence.append(select_random_action())
    
    display_action_sequence(action_sequence)
    all_leds_on()
    
    correct = record_and_compare_input(action_sequence)
    if correct:
        show_correct_sequence()
        sleep(0.4)
    else:
        game_over()
        action_sequence.clear()
        gc.collect()
        sleep(1.0)