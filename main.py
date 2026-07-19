import board
import digitalio
import random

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

#change leds to correct board pins
led_1 = digitalio.DigitalInOut(board.D2)
led_1.direction = digitalio.Direction.OUTPUT

led_2 = digitalio.DigitalInOut(board.D3)
led_2.direction = digitalio.Direction.OUTPUT

led_temp = digitalio.DigitalInOut(board.D4)
led_temp.direction = digitalio.Direction.OUTPUT

#add the rest of the leds later (replace led_temps)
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

# Recieves an action code and runs its corresponding action
def run_action(action_code):
    action = actions.get(action_code)

    if action:
        type = action["type"]
        if type == "LED":
            pin = action["pin"]
            pin.value = True
        elif type == "screen":
            print("temp-- show message on screen: " + action["text"])
            #update_display(action["text"])
        else:
            print("Error: action code does not exist")


# Returns an action code selected at random
def select_random_action():
    available_actions = list(actions.keys())
    return random.choice(available_actions)





actions = {
    Action.POS_1: {"pin": led_temp},
    Action.POS_2: {"pin": led_temp},
    Action.POS_3: {"pin": led_temp},
    Action.POS_4: {"pin": led_temp},
    Action.POS_5: {"pin": led_temp},
    Action.POS_6: {"pin": led_temp},
    Action.RED: {"pin": led_temp, "text": "RED"},
    Action.GREEN: {"pin": led_temp, "text": "GREEN"},
    Action.YELLOW: {"pin": led_temp, "text": "YELLOW"},
    Action.BLUE: {"pin": led_temp, "text": "BLUE"},
}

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


action_to_position = {
    Action.POS_1: 0,
    Action.POS_2: 1,
    Action.POS_3: 2,
    Action.POS_4: 3,
    Action.POS_5: 4,
    Action.POS_6: 5,
    Action.RED: 6,
    Action.GREEN: 7,
    Action.YELLOW: 8,
    Action.BLUE: 9
}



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