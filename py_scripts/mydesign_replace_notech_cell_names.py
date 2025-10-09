from pathlib import Path
from string import Template

def replace_notech_primitives(design_path:str|Path) -> None:
    """ This function replace all verilog primitives in the synthesized design (for no tech designs). """
    primitives_template_dict = {
        "_AND_": "AND",
        "_NAND_": "NAND",
        "_OR_": "OR",
        "_NOR_": "NOR",
        "_NOT_": "NOT",
        "_XOR_": "XOR",
        "_XNOR_": "XNOR",
        "_ANDNOT_": "ANDNOT",
        "_ORNOT_": "ORNOT",
        "_MUX_": "MUX",
        "_DFF_PN0_": "DFF_PN0",
    }
    
    template_lines = design_path.read_text()
    template = Template(template_lines.replace("\\$", "$"))
    template_substitute = template.substitute(primitives_template_dict)
    design_path.write_text(str(template_substitute))
    # logger.debug(f"Synthesized design re-written for simulation (gate primitives templated)")

    return None

yosys_design_filepath = Path("synth/out/mydesign_yosys.v")
replace_notech_primitives(yosys_design_filepath)
