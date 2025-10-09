import subprocess
from pathlib import Path
import shutil
from argparse import Namespace
from string import Template
import json

import os
import pandas as pd

import matplotlib.pyplot as plt
import numpy as np


def run_bash_command(command):
  """Runs a bash command and returns its output."""
  result = subprocess.run(command, shell=True, capture_output=True, text=True)
  if result.returncode == 0:
    return result.stdout
  else:
    return f"Error executing command: {result.stderr}"

def run_final_synth_n_build_database(all_designs_dirpath:Path, nb_designs_to_do:int, iteration:int) -> pd.DataFrame:
    
    # Setup output dataframe
    all_res_list = []
    
    # Get dictionnary of mockturtle MIG Explorer scores
    mockturtle_scores_dict = json.load(open(all_designs_dirpath/"0_results_dev.json", "r"))
    nb_designs = len(list(mockturtle_scores_dict.values()))
    zfill_len = len(str(nb_designs))
    
    # Reshape dictionnary
    new_dict = {}
    for key, value in mockturtle_scores_dict.items():
        key_path = Path(key)
        design_number = int("".join(filter(str.isdigit, key_path.name)))
        new_dict.update({
            design_number: value
        })
    mockturtle_scores_dict = new_dict
    
    src_wdir = Path.cwd()
    
    count = 0 
    design_name_pattern = "mydesign_mockturtle_"
    for filepath in all_designs_dirpath.iterdir():
        if design_name_pattern in filepath.name:
            
            # Get design_number
            design_number = int("".join(filter(str.isdigit, filepath.name)))
            
            # Copy design to synth/out/mydesign_mockturtle.v
            shutil.copy(filepath, Path("synth/out/mydesign_mockturtle.v"))
            
            # Launch end of synth flow script
            commands = [
                'python py_scripts/mydesign_mockturtle_out_to_original.py',
                'make -B BENDER_STEP="mockturtle" TOP_DESIGN="mydesign_top" pickle',
                'python py_scripts/mydesign_remove_pickle_suffix.py --top_name mydesign_top',
            ]
            for command in commands:
                run_bash_command(command)
            
            # Go to synth dir    
            os.chdir(Path("synth"))
            
            # Run last yosys script part
            command = "yosys -c scripts/mydesign_notech_part2.ys"
            std_out = run_bash_command(command)
            
            # Get json report
            report_dict = json.load(open(Path("reports/mydesign_area_logic.rpt.json")))
            
            nb_cells = report_dict["design"]["num_cells"]
            nb_transistors_str = report_dict["design"]["estimated_num_transistors"]
            nb_transistors = int(nb_transistors_str.replace("+", ""))
            
            # Extract number of cells and nb_transistors for current design number 
            row_dict = {
                "design_number": str(design_number).zfill(zfill_len),
                "mktl_score": mockturtle_scores_dict[design_number],
                "nb_cells": nb_cells,
                "nb_transistors": nb_transistors
            }
            new_row = pd.DataFrame([row_dict])
            print(new_row)
            
            all_res_list.append(new_row)
    
            # Return to original working directory
            os.chdir(src_wdir)
            
            # Stop early is wanted
            count += 1
            if nb_designs_to_do != 0 and count == nb_designs_to_do:
                break
            
    res_df = pd.concat(all_res_list, ignore_index=True)
    res_df.to_csv(f"score_vs_cells_iter{iteration}.csv")
    
    return res_df
    

if __name__ == "__main__":
    
    import argparse
    
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("--rebuild_db", action="store_true", help="Whether or not to relanch final synthesis step on all mockturtle designs analyzed. If not set, DBs will be loaded from existing one.")
    arg_parser.add_argument("--nb_designs", type=int, default=0, help="[DEBUG] set a value >0 to indicate how many designs should be tested.")
    arg_parser.add_argument("--design_type", type=str, help="The design name that will be displayed on the final graph")
    arg_parser.add_argument("--target_technology", type=str, help="The taret technology that will be displayed on the final graph")
    arg_parser.add_argument("--exp_name", type=str, required=True, help="Name of the experiment that will be used to generate the output directory")
    arg_parser.add_argument("--repeat_number", type=int, default=0, required=True, help="Number used to expend the graph and databases names to save all the data without overwriting previously existing data.")
    args = arg_parser.parse_args()
    
    # Configuration
    config_dict = vars(args)
    config_dict.update({
    
    })
    config = Namespace(**config_dict)
    
    # Setup output directory
    output_dir_path:Path = Path("output_meta_correlation") / args.exp_name
    if not output_dir_path.exists():
        output_dir_path.mkdir(parents=True)
        
    # Setup total database save
    total_df_list = []
    
    ax0:plt.axes
    fig, (ax0, ax1) = plt.subplots(1,2, figsize=(20,10))
    
    for i in range(10, 0, -1):

        if config.rebuild_db:
            # This is now done in mockturtle parallel directly
            # Setup up source directory
            all_designs_dirpath = Path(f"synth/all_mockturtle_designs_iter{i}")
            res_df = run_final_synth_n_build_database(all_designs_dirpath, config.nb_designs, iteration=i)
        else:
            res_df = pd.read_csv(Path(f"synth")/f"all_mockturtle_designs_iter{i}"/"0_results_dev.csv")
        
        
        
        res_df = res_df.replace(2**31, np.nan)
        res_df.dropna(axis="index")
        res_df["iter_nb"] = i
        total_df_list.append(res_df)
        
        

        y_vals_0 = res_df["nb_cells"]
        y_vals_1 = res_df["nb_transistors"]
        x_vals = res_df["mktl_cost"]

        ax0.scatter(x_vals, y_vals_0, label=f"iter{i}")
        ax0.set_xlabel("Mockturtle Final Score")
        ax0.set_ylabel("Number of Cells")
        
        plt.minorticks_on()
        plt.grid(visible=True, which='major', color='grey', linestyle='-', alpha=0.5)
        plt.grid(visible=True, which='minor', color='grey', linestyle='--', alpha=0.2)

        ax1.scatter(x_vals, y_vals_1, label=f"iter{i}")
        ax1.set_xlabel("Mockturtle Final Score")
        ax1.set_ylabel("Number of Transistors")

        plt.suptitle(f"Correlation between Mockturtle final score and Synthesis results\nNb mockturtle runs per iteration: {len(x_vals)}\nDesign type: {args.design_type} | Target tech: {args.target_technology} ")
        plt.minorticks_on()
        plt.grid(visible=True, which='major', color='grey', linestyle='-', alpha=0.5)
        plt.grid(visible=True, which='minor', color='grey', linestyle='--', alpha=0.2)

        # ax1 = ax0.secondary_yaxis("right", functions=(relative_diff, get_back))
        # ax1.set_ylabel("Relative Distance to Minimum (%)")

        ax0.legend()
        ax1.legend()
        plt.tight_layout()

        filepath = output_dir_path / f"meta{args.repeat_number}_mockturtle_score_vs_synth_results.png"
        plt.savefig(filepath, dpi=200)
        print(f"Figure saved at {filepath}")
        # input("continue?")


    # Add this database to the total database that will be saved for potential later use
    total_df = pd.concat(total_df_list)
    df_filepath = output_dir_path / f"meta{args.repeat_number}_database.pqt"
    total_df.to_parquet(df_filepath)
    print(f"Database saved at {df_filepath}")

    print("Exited properly\n\n\n\n.")
    