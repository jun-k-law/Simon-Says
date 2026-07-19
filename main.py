import board
import digitalio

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

led_1 = digitalio.DigitalInOut(board.D2)
led_1.direction = digitalio.Direction.OUTPUT

led_2 = digitalio.DigitalInOut(board.D3)
led_2.direction = digitalio.Direction.OUTPUT

led_temp = digitalio.DigitalInOut(board.D4)
led_temp.direction = digitalio.Direction.OUTPUT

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
