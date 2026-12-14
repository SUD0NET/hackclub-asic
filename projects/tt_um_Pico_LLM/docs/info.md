<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

this is just a tiny language model which works as a markov chain to guess the next word along with a linear feedback shift register to generate random bits

## How to test

ui[0] - input - step: a rising edge advances one word
uo[7:0] - output - ascii code of the first letter of the current words
uio[2:0] - output - word number 0 to 7

1. hold rst_n low for a few clocks, then release it , uo[7:0] then shows 0x54 'T' for the word THE
2. raise ui[0], keep it high for 3 clock cycles then lower it 
3. read the word on uo[7:0]

Letter codes on `uo[7:0]`: T = 0x54, C = 0x43, D = 0x44, S = 0x53, R = 0x52, O = 0x4F, M = 0x4D, . = 0x2E.


## External hardware

A step source for ui[0] : a microcontroller pin
a logic analyzer on uo[7:0] and uio[2:0] to see the output
