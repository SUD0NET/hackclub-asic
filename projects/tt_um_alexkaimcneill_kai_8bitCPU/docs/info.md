<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

# How it works

Kai 8-bit CPU is an 8-bit accumulator CPU. The first 3 bits of each 1-byte instruction is opcode and the last 5 bits specify a memory address (one of 32 8-bit registers). During runtime, the values in each register are executed each clock cycle, from 00000 to 11111 (in binary). In order from 000 to 111 (in binary), the opcodes are ADD, MULT, NOR, STORE, LOADM, LOADI, JUMP and BEQ. These opcodes are defined as follows:

## ADD (000)
Adds the value in the accumulator to the value at the specified memory address. The result is stored in the accumulator.

## MULT (001)
Multiplies the value in the accumulator and the value at the specified memory address. The result is stored in the accumulator.

## NOR (010)
Performs bitwise NOR logic on the value in the accumulator and the value at the specified memory address. The result is stored in the accumulator.

## STORE (011)
Stores the value in the accumulator at the specified memory address.

## LOADM (100)
Replaces the value in the accumulator with the value at the specified memory address.

## LOADI (101)
Replaces the value in the accumulator with the value of the last 5 bits of the instruction. The first 3 bits of the 8-bit value will always be 000.

## JUMP (110)
Execute instructions starting from the specified memory address.

## BEQ (111)
If the value in the accumulator is 0, execute instructions starting from the specified memory address.

## How To Use
To load data, set the first bit of ui_in to 1 and the last 5 bits of ui_in to an address in the register, then input the 8-bit number the following clock cycle, storing the 8-bit number in the adress specified the previous clock cycle. When data is no longer being loaded, the clock runs and values in the register are executed, starting from 00000. The value in the accumulator is output each clock cycle through uo_out.

## Test Program
The following code (in test.py) uses the function load_memory(dut, data) to load the CPU's registers 00000-01001 with (in hexadecimal) A6, 08, 29, C3, 00, 00, 00, 00, 07, 03, then checks for output values (in decimal) 6, 13, 39.

![alt text](image-1.png)
![alt text](image-2.png)

# Chip Layout
The chip is a uses a 1x2 tile space (roughy 329 µm × 325 µm) in the GF180MCU process.
![alt text](image.png)
[3D Layout View](https://gds-viewer.tinytapeout.com/?pdk=gf180mcuD&model=https%3A%2F%2Falexkaimcneill.github.io%2FKai-8-bit-CPU%2Ftinytapeout.oas)

# FPGA Testing
I tested my ASIC using FPGAs Online (https://fpgas.online), and fortunately it passed on the first test, though setup took a while. Below is a screenshot of my test results.
<img width="1917" height="968" alt="image" src="https://github.com/user-attachments/assets/eec77052-76be-40b5-9d55-4163447e6144" />
