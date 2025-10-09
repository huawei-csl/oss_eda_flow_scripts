

module mydesign_comb #(
    parameter int N_IN = 3, parameter int N_OUT = 6
  ) (
    input logic signed [N_IN-1:0] operand_a_i,
    input logic signed [N_IN-1:0] operand_b_i,
    output logic signed [N_OUT-1:0] result_o
  );

  assign result_o = operand_a_i * operand_b_i;

endmodule

// Input Value Encoding
// -4 -> 100
// -3 -> 101
// -2 -> 110
// -1 -> 111
// 0 -> 000
// 1 -> 001
// 2 -> 010
// 3 -> 011

// Output Value Encoding
// -12 -> 110100
// -9 -> 110111
// -8 -> 111000
// -6 -> 111010
// -4 -> 111100
// -3 -> 111101
// -2 -> 111110
// -1 -> 111111
// 0 -> 000000
// 1 -> 000001
// 2 -> 000010
// 3 -> 000011
// 4 -> 000100
// 6 -> 000110
// 8 -> 001000
// 9 -> 001001
// 12 -> 001100
// 16 -> 010000
