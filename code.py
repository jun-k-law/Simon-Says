import gc
from time import sleep
import board
import digitalio
import displayio

# Import the SSD1306 driver class explicitly
from adafruit_displayio_ssd1306 import SSD1306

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

# 4. Functions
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
