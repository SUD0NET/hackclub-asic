/*
 * Copyright (c) 2024 Your Name
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_Pico_LLM (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire step;
  wire [7:0] lfsr_state;
  wire coin;
  wire [2:0] token,next;
  wire [7:0] ascii;

  //dot is the port name inside trans table, and the parentheses hold the testbench signal
  step_edge        u_step    (.clk(clk), .rst_n(rst_n), .step_in(ui_in[0]), .step_pulse(step));  //connect step_edge to step (step goes into token register input)
  lfsr             u_lfsr    (.clk(clk), .rst_n(rst_n), .step(step), .state(lfsr_state), .coin(coin));
  transition_table u_table   (.token(token), .coin(coin), .next(next));
  token_register   u_token   (.clk(clk), .rst_n(rst_n), .step(step), .next(next), .token(token));
  ascii_decoder    u_decoder (.token(token), .ascii(ascii));

  assign uo_out = ascii;
  assign uio_out = {5'b00000, token};  //lowest 3 bits carry the token 5 bits 0 + 3 bits token
  assign uio_oe = 8'b0000_0111;      // output enable pins uio[0] uio[1] uio[2]

  //unused wires 
  wire _unused = &{ena, uio_in, ui_in[7:1], lfsr_state, 1'b0};

endmodule

