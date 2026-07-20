import gc
import board
import digitalio
import random
#import keypad
from time import sleep

# ___<LED Setup>___

# button_pins = (board.D7, board.D6, board.D5, board.D4, board.D4, board.D2)
# led_pins  =   (board.D13, board.D12, board.D11, board.D10, board.D9, board.D8, board.A1, board.A2)
# text = (None, None, None, None, None, None,"YELLOW", "BLUE" , "GREEN", "RED )

correct_led = digitalio.DigitalInOut(board.A1)
correct_led.direction = digitalio.Direction.OUTPUT

incorrect_led = digitalio.DigitalInOut(board.A2)
incorrect_led.direction = digitalio.Direction.OUTPUT

# ____Information_and_Codes_____
# <<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>

class Action:
    POS_1 = 1
    POS_2 = 2
    POS_3 = 3
    POS_4 = 4
    YELLOW = 7
    BLUE = 8

#    ACTION CODE  |  INPUT   |  OUTPUT  | TEXT      
CONFIG = [
    (Action.POS_1 , board.D7 , board.D13 , None    ),
    (Action.POS_2 , board.D6 , board.D12 , None    ),
    (Action.POS_3 , board.D5 , board.D11 , None    ),
    (Action.POS_4 , board.D4 , board.D10 , None    ),
    (Action.YELLOW , board.D3 , board.D9 , "YELLOW"),
    (Action.BLUE , board.D2 , board.D8 , "BLUE"    )
]

# button_pins = tuple(item[1] for item in CONFIG)
# button_pad = keypad.Keys(button_pins, value_when_pressed=False, pull=True)

button_pins = tuple(item[1] for item in CONFIG)
buttons = []
for pin in button_pins:
    btn = digitalio.DigitalInOut(pin)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    buttons.append(btn)

led_pins = tuple(item[2] for item in CONFIG)

LEDs = []

for pin in led_pins:
    led = digitalio.DigitalInOut(pin)
    led.direction = digitalio.Direction.OUTPUT
    LEDs.append(led)

actions = {
    CONFIG[i][0]: {"led": LEDs[i], "text": CONFIG[i][3]}
    for i in range(len(CONFIG))
}


# ____Functions_____
# <<<<<<<<<>>>>>>>>>>

# ___<Hardware Functions>___
def all_leds_off():
    for led in LEDs:
        led.value = False

def led_sweep(speed=0.08):
    for led in LEDs:
        led.value = True
        sleep(speed)
        led.value = False

def blink_all(times=3, speed=0.15):
    for _ in range(times):
        for led in LEDs:
            led.value = True
        sleep(speed)
        all_leds_off()
        sleep(speed)

#TODO: add function to turn on LED for a limited time


# ___<Game Functions>___

# Recieves an action code and runs its corresponding action
def run_instruction(action_code):
    action = actions.get(action_code)

    if action:
        if action["text"]:
            print(action["text"])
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

# def await_input():
#     # Clear old presses
#     button_pad.events.clear()
    
#     while True:
#         # Check for an event
#         event = button_pad.events.get()
        
#         if event and event.pressed:
#             # event.key_number gives the index (0 through 9) corresponding to the CONFIG table
#             button_index = event.key_number
            
#             # Use that index to look up the Action Code from the CONFIG table
#             # CONFIG[button_index][0] is the Action code in that row
#             action_code = CONFIG[button_index][0]
            
#             return action_code
        
def await_input():
    while True:
        for i, btn in enumerate(buttons):
            # If button is pressed (logic low because of pull-up)
            if not btn.value:
                # Simple "debounce": wait for button release
                while not btn.value:
                    pass
                
                # Return the action code for this button index
                return CONFIG[i][0]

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
    correct_led.value = True
    run_feedback(action_code)
    correct_led.value = False
    #add sound if needed

#TODO: does whatever we want to signal a correct full sequence
def show_correct_sequence():
    all_leds_on()
    #change if needed

#TODO: does whatever we want to signal an incorrect input (when this happens, the user starts over)
def show_incorrect_sequence(action_code):
    incorrect_led.value = True
    run_feedback(action_code)
    incorrect_led.value = False
    #add sound if needed

#TODO: game over
def game_over():
    # turn red light on for 1 second
    led_on(incorrect_led)
    # display game over message
    #update_display("Game Over")
    # turn all leds off
    all_leds_off()
    # restart
    #update_display("Restarting game...")

    
def display_action_sequence(action_sequence):
    for action_code in action_sequence:
        run_instruction(action_code)
        sleep(0.5)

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
    
# # Turn on all LEDS for one second then turn off
# def all_leds_on(LED_list): # pass in list of leds
#     for led in LED_list:
#         led.value = True
#     sleep(1)
#     for led in LED_list:
#         led.value = False

def all_leds_on():
    for led in LEDs:
        led.value = True
    sleep(1)
    for led in LEDs:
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
#all_leds_off()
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
        #show_incorrect_sequence() #TODO
        game_over() #TODO
        break

    