<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Countless reads handwritten numbers, input as a black-and-white 8x8 image,
incredibly fast, using a custom model. Since the chip is way too small for real
multiplicative weights, the model only uses adders.

### The model

The weights come from Python, trained on scikit-learn's handwritten digits
dataset. Every image is first converted to black and white (a pixel above 6 is
treated as filled), then scikit-learn's LogisticRegression is trained on them,
and its weights are turned into a positive (+1), negative (-1) or zero weight
for each pixel position of each digit (weights under 20% of the biggest become 0). Another Python script outputs these as a
Verilog module (`weights.v`) that the main `project.v` uses.

To score a digit, each pixel is compared to that digit's weights. If the weight
is +1 and the pixel is filled in, the score goes up. Similarly, if the weight is
-1 and the pixel is empty, the score goes up. If they're not the same, the score
goes down. In Verilog this is just a mask, `(img & pos) | (~img & neg)`, and a
little `count()` helper. Since giving +1 for similarities and -1 for differences
works out to `2 * similarities - (positive weights + negative weights)`, and the
second half is a constant, this halves the amount of adders needed. 64 is added
to every score, so they're never negative and no extra sign bits are needed.

The highest score is the digit, and the second highest is kept too. Confidence
is highest score - second highest score, capped at 15 so it fits in 4 bits
(realistically there's no scenario where the difference is over 15). On
scikit-learn's dataset, the model gets about 88% accuracy.

### Input

The chip keeps a 64-bit image, and every clock, 8 new bits (pixels) of the image
load in from `ui_in`, top row first, using all 8 inputs for maximum speed.
`ui_in[7]` is the leftmost pixel of the row and `ui_in[0]` the rightmost, and a
1 is a filled (black) pixel.

Since rows are always shifting in, there's only one "frame" per 8 that has a
full 8x8 digit loaded, and so has valid scoring. Holding START (`uio_in[7]`)
high tells the chip to treat that row as the first one, and after the 8th row
the result is latched and VALID (`uio_out[4]`) goes high for one clock. The
result stays on the outputs until the next digit is done.

![RTL simulation: each image starts with START on `uio_in`, and VALID pulses once the 8th row is in](wave-input.png)

### Output

Two inputs pick the mode: seg mode is `uio_in[5]` and debug mode is `uio_in[6]`.

| Mode | `uo_out[3:0]` | `uo_out[7:4]` | `uio_out[3:0]` |
|------|---------------|---------------|----------------|
| Normal | best digit | second best digit | confidence (0-15) |
| 7-seg | segments a-d | segments e-g, dot = low confidence | confidence (0-15) |
| Debug | score of digit `ui_in[3:0]`, bits 3:0 | score bits 7:4 | last confidence |

In 7-seg mode the best digit is drawn straight onto the Tiny Tapeout demo
board's 7-segment display, and the dot lights up when confidence is under 3.
Seg mode is latched with each result, so it takes effect from the next digit.

![7-seg mode on a Tiny Tapeout demo board (FPGA emulation), one result per digit. The dot is low confidence](7seg.jpg)

Debug mode lets you check the score of each digit for the last image: put a
digit 0-9 on `ui_in[3:0]` and its score (+64) is on `uo_out`. Image loading is
paused while debug is high, and digits above 9 read as 0.

![RTL simulation: debug mode steps `ui_in` through 0-9 to read every score, then seg mode puts the 7-segment pattern on `uo_out`](wave-modes.png)

## How to test

1. Reset the chip, with `uio_in` all low.
2. Put the top row of the image on `ui_in` (`ui_in[7]` = leftmost pixel), hold
   START (`uio_in[7]`) high, and clock once.
3. Release START and clock in the other 7 rows, top down, one per clock.
4. Wait for VALID (`uio_out[4]`) to go high, one clock after the last row.
   Read the best digit from `uo_out[3:0]`, the second best from `uo_out[7:4]`,
   and confidence from `uio_out[3:0]`.
5. Start the next digit right away by holding START with its first row.

For a demo on the Tiny Tapeout demo board, set `uio_in[5]` high and the guessed
digit shows on the 7-segment display. To check the scores, set `uio_in[6]` high
and step `ui_in[3:0]` through 0-9.

Using scikit-learn's handwritten digits dataset (images thresholded at 6) that
the model was trained on, you will get about 88% accuracy. The cocotb tests in
`test/` feed the dataset through the chip and check every result against the
Python model. On an FPGA (Icey), all 1797 images in the dataset matched the
Python model bit for bit, and 88.43% were guessed right.

![The design running on Icey: every result, 7-seg pattern and debug score matches the Python model](icey-run.jpg)

## External hardware

None needed. The 7-seg mode uses the 7-segment display on the Tiny Tapeout demo
board, and the inputs can be driven from the demo board's RP2040 or any
microcontroller.
