<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Countless takes 8 pixels at a time, for 8 clocks, until it has a 8x8 image of a
handwritten digit. It then uses an adder simplistic pre-trained model to
determine what digit it most likely is, getting scores of each digit. It then
compares each score, and outputs 4 bits for the most likely digit, 4 bits for
the second most likely digit, and the confidence it has that the digit is what
it output.

## How to test

Input a row of 8 bits, for 8 cycles. The output will be a digit it guesses.
Using the sklearn-dataset that the model was trained on, you will achieve an
accuracy of ~80%.

## External hardware

N/A
