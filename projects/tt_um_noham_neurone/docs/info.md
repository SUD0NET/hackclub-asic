## How it works

When a signal arrives, the potential goes up by the weight.
At each clock tick, the potential loses one sixteenth of its value: it leaks.
When it reaches 100, spike goes to 1 and the potential goes back to 0.
At the next tick, spike goes back to 0 and it starts again.

Each neuron has a brake. When its value is 1, the potential drops to 0 and the neuron doesn't fire.

The spike of each neuron is connected to the brake of the other one. The strongest reaches 100 first and fires. The brake of the other one activates and the other one drops to 0. The weakest never fires. The strongest wins.

The counter counts until a limit. When it reaches it, it resets to 0 and the buzzer flips: 0 to 1 and 1 to 0. If the left one wins, it's a low sound. If it's the right one, it's a high sound.

## How to test

Turn on switch 0 for the left light and switch 1 for the right light.
Set the strength of the left side with switches 2 to 4, and the right side with switches 5 to 7.
Output 1 goes to 1 for one tick each time the left neuron fires, output 2 for the right neuron.
Output 3 shows the winner: 0 for left, 1 for right.
Output 0 is the buzzer.

## External hardware

A piezo buzzer on output 0.
