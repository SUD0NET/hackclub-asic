## How it works

A bus arbiter decides which device (client, e.g. CPU cores, DMA controllers, accelerators etc) gets access to a shared bus/resource when multiple clients request it at the same time.

This is a round-robin bus arbiter with a 4-bit request bus (through `ui_in[3:0]`) and grants on `uo_out[3:0]`. The highest priority is tracked by `ptr`, which changes to `(client just serviced + 1) mod 4` after a request is granted. For example, if `ptr = 0` and clients 0 and 2 have active requests (`ui_in[0] = 1, ui_in[2] = 1`), client 0's request will be granted (`uo_out = 8'b00000001`). Then, `ptr` updates to `0+1=1`, and the highest priority thus falls to client 1. In the next cycle, since client 1 does not have an active request, client 2's request is granted (`uo_out = 8'b00000010`), and `ptr` updates to `2+1=3`. If no client requests on a cycle, `uo_out` is `8'b00000000` and `ptr` remains unchanged.

This system offers an improvement over fixed-priority arbiters, as fixed-priority arbiters can introduce starvation (low-priority clients are never serviced). However, my current implementation assumes all clients are equal, which is not necessarily the case. Weighted round robin bus arbiters address this issue.

## How to test
Run the project's cocotb testbench in test/:
1. Hold `rst_n = 0` across a rising `clk` edge to reset `ptr` to `0` and clear `uo_out` to `8'b00000000`, then set `rst_n = 1`.
2. Drive request bits on `ui_in[3:0]` (e.g. `4'b0101` for clients 0 and 2) and advance `clk` by one cycle. Check that a maximum of one client's request is granted per cycle on `uo_out[3:0]`, and verify priority rotates as `ptr` updates to `(client + 1) mod 4`.
3. Test case of no requests (`ui_in[3:0] = 4'b0000`) and confirm `uo_out` returns to `8'b00000000`, and that `ptr` retains its current value.