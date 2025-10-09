

 module mydesign_chip
 (
   input  wire clk_i,
   input  wire rst_ni
   // input  wire ref_clk_i,
   // input  wire test_enable_i,
   // input  wire bootmode0_i,
   // input  wire bootmode1_i,
   // input  wire fetch_en_i,
 
   // input  wire jtag_tck_i,
   // input  wire jtag_trst_ni,
   // input  wire jtag_tms_i,
   // input  wire jtag_tdi_i,
   // output wire jtag_tdo_o,
 
   // input  wire irq0_i,
   // input  wire irq1_i,
   // input  wire irq2_i,
   // input  wire irq3_i,
 
   // inout wire gpio0_io,
   // inout wire gpio1_io,
   // inout wire gpio2_io,
   // inout wire gpio3_io,
   // inout wire gpio4_io,
   // inout wire gpio5_io,
   // inout wire gpio6_io,
   // inout wire gpio7_io
 );
     logic soc_clk_i;
     logic soc_rst_ni;
     // logic soc_ref_clk_i;
     // logic soc_fetch_en_i;
     // logic soc_test_enable_i;
     // logic [1:0] soc_bootmode_i;
 
     // logic soc_jtag_tck_i;
     // logic soc_jtag_trst_ni;
     // logic soc_jtag_tms_i;
     // logic soc_jtag_tdi_i;
     // logic soc_jtag_tdo_o;
 
     // logic [3:0] soc_irqs_i;
     // logic [7:0] soc_debug_req_o;
 
     ixc013_i16x pad_clk_i         (.PAD(clk_i),           .DOUT(soc_clk_i));
     ixc013_i16x pad_rst_ni        (.PAD(rst_ni),          .DOUT(soc_rst_ni));
     // ixc013_i16x pad_ref_clk_i     (.PAD(ref_clk_i),       .DOUT(soc_ref_clk_i));
     // ixc013_i16x pad_fetch_en_i    (.PAD(fetch_en_i),      .DOUT(soc_fetch_en_i));
     // ixc013_i16x pad_test_enable_i (.PAD(test_enable_i),   .DOUT(soc_test_enable_i));
     // ixc013_i16x pad_bootmode0_i   (.PAD(bootmode0_i),     .DOUT(soc_bootmode_i[0]));
     // ixc013_i16x pad_bootmode1_i   (.PAD(bootmode1_i),     .DOUT(soc_bootmode_i[1]));
 
     // ixc013_i16x pad_jtag_tck_i    (.PAD(jtag_tck_i),      .DOUT(soc_jtag_tck_i));
     // ixc013_i16x pad_jtag_trst_ni  (.PAD(jtag_trst_ni),    .DOUT(soc_jtag_trst_ni));
     // ixc013_i16x pad_jtag_tms_i    (.PAD(jtag_tms_i),      .DOUT(soc_jtag_tms_i));
     // ixc013_i16x pad_jtag_tdi_i    (.PAD(jtag_tdi_i),      .DOUT(soc_jtag_tdi_i));
     // ixc013_b16m pad_jtag_tdo_o    (.PAD(jtag_tdo_o),      .DIN(soc_jtag_tdi_i), .DOUT(), .OEN(1'b0));
 
     // ixc013_i16x pad_irq0_i        (.PAD(irq0_i),          .DOUT(soc_irqs_i[0]));
     // ixc013_i16x pad_irq1_i        (.PAD(irq1_i),          .DOUT(soc_irqs_i[1]));
     // ixc013_i16x pad_irq2_i        (.PAD(irq2_i),          .DOUT(soc_irqs_i[2]));
     // ixc013_i16x pad_irq3_i        (.PAD(irq3_i),          .DOUT(soc_irqs_i[3]));
 
     // ixc013_b16m pad_gpio0_io      (.PAD(gpio0_io),   .DOUT(soc_debug_req_o[0]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio1_io      (.PAD(gpio1_io),   .DOUT(soc_debug_req_o[1]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio2_io      (.PAD(gpio2_io),   .DOUT(soc_debug_req_o[2]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio3_io      (.PAD(gpio3_io),   .DOUT(soc_debug_req_o[3]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio4_io      (.PAD(gpio4_io),   .DOUT(soc_debug_req_o[4]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio5_io      (.PAD(gpio5_io),   .DOUT(soc_debug_req_o[5]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio6_io      (.PAD(gpio6_io),   .DOUT(soc_debug_req_o[6]), .DIN(), .OEN(1'b0));
     // ixc013_b16m pad_gpio7_io      (.PAD(gpio7_io),   .DOUT(soc_debug_req_o[7]), .DIN(), .OEN(1'b0));
 
     (* dont_touch = "true" *)vddcore pad_vdd0();
     (* dont_touch = "true" *)vddcore pad_vdd1();
     (* dont_touch = "true" *)vddcore pad_vdd2();
     (* dont_touch = "true" *)vddcore pad_vdd3();
     (* dont_touch = "true" *)gndcore pad_vss0();
     (* dont_touch = "true" *)gndcore pad_vss1();
     (* dont_touch = "true" *)gndcore pad_vss2();
     (* dont_touch = "true" *)gndcore pad_vss3();
 
     (* dont_touch = "true" *)vddpad pad_vddio0();
     (* dont_touch = "true" *)vddpad pad_vddio1();
     (* dont_touch = "true" *)vddpad pad_vddio2();
     (* dont_touch = "true" *)vddpad pad_vddio3();
     (* dont_touch = "true" *)gndpad pad_vssio0();
     (* dont_touch = "true" *)gndpad pad_vssio1();
     (* dont_touch = "true" *)gndpad pad_vssio2();
     (* dont_touch = "true" *)gndpad pad_vssio3();
 
     localparam int N_IN = 4;
     localparam int N_OUT = 8;
     logic [N_IN-1:0] operand_a;
     logic [N_IN-1:0] operand_b;
     logic [N_OUT-1:0] result;
 
     mydesign_top #(
       .N_IN(N_IN),
       .N_OUT(N_OUT)
       ) i_mydesign_top
     (
       .operand_a_i(operand_a),
       .operand_b_i(operand_b),
       .clk_ci(soc_clk_i),
       .rst_ni(soc_rst_ni),
       .result_o(result)
     );
 
 endmodule
 