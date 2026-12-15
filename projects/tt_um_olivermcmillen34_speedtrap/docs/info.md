## How it works
I built a 9-level reaction game where you try to stop a spinning digit on 7, speeding up from 4 to 24 digits a second as you win. It uses edge detection for button presses, a clock counter to handle the speedups, and a three-state machine (SPIN, PASS, FAIL) to track your level and drive the 7-segment display.

## How to test
On reset, the display starts at 0 and spins slowly at level 1. Hitting the button on 7 shows a "P," and pressing it again starts the next round faster. Hitting any other number shows an "F" and drops you back to level 1 on the next press.

## External hardware
The button connects to ui_in[0] and mapped uo_out[0] through uo_out[6] directly to segments a through g. I left uo_out[7] unused, so the decimal point stays off.
