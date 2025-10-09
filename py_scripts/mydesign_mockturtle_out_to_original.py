from pathlib import Path

def remove_port_name_suffix(port_name:str) -> str:
    """ Get only the port_name, without the pin number """
    return "_".join(port_name.split("_")[:-2])

# Open mockturtle file
mockturtle_filepath = Path("synth/out/mydesign_mockturtle.v")
mockturtle_design_txt = mockturtle_filepath.read_text()

# Open yosys mapping
yosys_port_map_filepath = Path("synth/out/aiger_map.aig")
yosys_port_map_txt = yosys_port_map_filepath.read_text().splitlines()

# Open original top combinational design
original_comb_filepath = Path("hw/mydesign/hdl/mydesign_comb.v")
original_comb_txt = original_comb_filepath.read_text().splitlines()

# Extract original top definition
final_module_description = []
started = False
for original_line in original_comb_txt:
    if started:
        final_module_description.append(original_line)
        if ");" in original_line:
            break
    
    elif "module" in original_line:
        started = True
        final_module_description.append(original_line)

# Get port mapping
port_map_dict = {}
assign_statements = []
wire_definitions = []
for map_line in yosys_port_map_txt:
    port_type, input_nb, bit_nb, port_name = map_line.split(" ")
    # We expect that value0 represents the port number
    # Which should match the input number of mockturtle output
    # TODO check what happens (in terms of numbers) with more ports
    if port_type == "input":
        mockturtle_name = f"x{input_nb}"
    elif port_type == "output":
        mockturtle_name = f"y{input_nb}"
    
    port_map_dict[mockturtle_name] = port_name
    
    # Create wire definition
    wire_definitions.append(
        f"wire {port_name};"
    )
    
    # Create port to wire assignment
    operand_name = remove_port_name_suffix(port_name)
    assign_statements.append(
        f"assign {port_name} = {operand_name}[{bit_nb}];"
    )
    
# Rename ports
for mt_portname, origin_portname in port_map_dict.items():
    mockturtle_design_txt = mockturtle_design_txt.replace(f"{mt_portname} ", f"{origin_portname} ")

# Replace mockturtle top by original top
mockturtle_design_txt = mockturtle_design_txt.splitlines()


# Reconstruct final file
for wire_definition in wire_definitions:
    final_module_description.append(wire_definition)
for assign_statement in assign_statements:
    final_module_description.append(assign_statement)
    
for line in mockturtle_design_txt:
    if line.startswith("module"):
        continue
    elif "input" in line:
        continue
    elif "output" in line:
        continue
    else:
        final_module_description.append(line)
    

# Save
output_filepath = Path("synth/out/mydesign_mockturtle_cleaned.v")
output_filepath.write_text("\n".join(final_module_description))
