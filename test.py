# Clear screen
print("\x1b[2J\x1b[H", end="") 

# Add a bunch of blank lines to push it to the middle
print("\n" * 5) 

# Draw a big border
print("=" * 40)

# Center the text with spaces and make it uppercase
print("          >>> " + "text" + " <<<")

print("=" * 40)
print("\n" * 5)