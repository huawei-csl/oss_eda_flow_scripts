import subprocess
from pathlib import Path
import tempfile
import shutil
import concurrent.futures
from tqdm import tqdm
from argparse import Namespace
from string import Template
from time import time
import json
import random
import numpy as np
import pandas as pd


def run_bash_command(command):
  """Runs a bash command and returns its output."""
  result = subprocess.run(command, shell=True, capture_output=True, text=True)
  if result.returncode == 0:
    return result.stdout
  else:
    return f"Error executing command: {result.stderr}"


def run_mig_synth_explorer_single(tmp_dir:Path, random_seed:int, final_synth_script_template:Template):
    """
    Performs:
    1) Unique (restart=1) MIG exploration with random seed `random_seed`
    2) Final synthesis stage to get number of cells and number of transistors
    """
    
    output_verilog_path = tmp_dir / f"mydesign_mockturtle_{random_seed}.v"
    res_dict = {
        "design_path": str(output_verilog_path)
        }
    
    # ======== First run the MIG exploration for a single design (random=unique identifier) current design ======== #
    cmd_template = Template("mockturtle/build/examples/mig_synthesis_explorer_single out/mydesign_yosys.aig ${output_verilog_path} ${random_seed}")
    command = cmd_template.substitute({
        "output_verilog_path":output_verilog_path,
        "random_seed":random_seed,
    })
    stdout = run_bash_command(command)
    # print(f"{random_seed}: {stdout}")
    
    current_cost = None
    for line in stdout.splitlines():
        if "overall best cost" in line:
            current_cost = int("".join(filter(str.isdigit, line)))
            
    # If mockturtle did not successfully finish, return a dummy dictionnary
    if current_cost is None:
        res_dict.update({"mktl_cost":int(2**31)})
        res_dict.update({"nb_transistors":int(2**31)})
        res_dict.update({"nb_cells":int(2**31)})
        print(f"ERROR in design random seed {random_seed}")
        return pd.DataFrame([res_dict])
    else:
        res_dict.update({"mktl_cost":current_cost})
    
    # ======== Then run final yosys synth part to get final numebr of transistors ======== #
    # Build the script
    output_json_filepath = tmp_dir / f"mydesign_mockturtle_{random_seed}.rpt.json"
    tmp_yosys_script_filapth = tmp_dir / f"yosys_script_final_{random_seed}.ys"
    script_txt = final_synth_script_template.substitute({
        "mockturtle_verilog_filepath":output_verilog_path,
        "json_report_filepath":output_json_filepath,
    })
    tmp_yosys_script_filapth.write_text(script_txt)
    # print(f"yosys script written in {tmp_yosys_script_filapth}")
    
    # Run the script
    command = f"yosys -c {tmp_yosys_script_filapth}"
    stdout = run_bash_command(command)
    # print(stdout)
    
    # Extract nb_transistors from report
    assert output_json_filepath.exists()
    report_dict = json.load(open(output_json_filepath, "r"))
    nb_cells = report_dict["design"]["num_cells"]
    nb_transistors_str = report_dict["design"]["estimated_num_transistors"]
    nb_transistors = int(nb_transistors_str.replace("+", ""))
    
    res_dict.update({
        "nb_transistors":nb_transistors,
        "nb_cells": nb_cells
        })
    
    return pd.DataFrame([res_dict])
        
    # try:
        
    #     return {str(output_verilog_path):current_cost,}
    # except:
    #     print("ERROR")
    #     print(f"{random_seed}: {stdout}")
    #     print("ERROR")
        
    #     return {str(output_verilog_path):int(2**31),}


def prepare_temporary_directory(shared_files:list[str|Path], delete:bool=True) -> tempfile.TemporaryDirectory:
    """
    This function sets up the temporary directory that will be mounted to the docker container as the /app/tmp directory
    """

    tmp_dir = tempfile.TemporaryDirectory(delete=delete)
    tmp_dir_path = Path(tmp_dir.name)

    # Copy all required files into the temporary directory
    for file in shared_files:
        if file.is_file():
            shutil.copy(file, tmp_dir_path)
        elif file.is_dir():
            assert file.name == "hdl"
            shutil.copytree(file, tmp_dir_path/"mydesign_hdl")

    return tmp_dir


def copy_all(tmp_dir_path:Path, tgt_dir_path:Path):
    for filepath in tmp_dir_path.iterdir():
        shutil.copy(filepath, tgt_dir_path /filepath.name)
    print(f"All files copied in {tgt_dir_path}")


def copy_winner(winner_path:Path, output_file_path:Path, res_dict:pd.DataFrame):
    if not winner_path.exists():
        raise ValueError(f"No synthesized file was generated.")
    shutil.copy(winner_path, output_file_path)
    
    # Extend cost to verilog file
    with open(output_file_path, "a") as f:
        for key, value in res_dict.to_dict().items():
            if key in ["mktl_cost", "nb_transistors", "nb_cells",]:
                f.write(f"\n//{key}:{value}\n")
    
    return None

def extract_mockturtle_cost(mockturtle_design_filepath:Path, best_criterion_name:str) -> int:
    original_mockturtle_cost = 0
    if mockturtle_design_filepath.exists():
        print(f"Extracting mockturtle cost from {mockturtle_design_filepath}")
        for line in mockturtle_design_filepath.read_text().splitlines():
            if best_criterion_name in line:
                original_mockturtle_cost = int("".join(filter(str.isdigit, line)))
        
    else:
        original_mockturtle_cost = 0
        
    return original_mockturtle_cost
    

def main(config):
    
    print("\n\n\n\n||========== PARALLEL MIG SYNTH EXPLORATION ==========||")
    
    print(f"nb_workers: {config.nb_workers} | nb_explored_scripts: {config.nb_restart}")
    
    
    # Extract current best mockturtle cost
    initial_mockturtle_filepath = Path(config.output_file_path)
    initial_mockturtle_cost = extract_mockturtle_cost(initial_mockturtle_filepath, config.best_criterion_name)
    
    # Read the synthesis part2 (final) script template
    with open(f"scripts/mydesign_notech_part2.ys.temp", "r") as f:
        final_synth_script_template = Template(f.read())
        
    
    # Prepare loop iteration storage variables
    tmp_dir = prepare_temporary_directory([], config.delete_tmp_dir)
    tmp_dir_path = Path(tmp_dir.name)
    res_dict = {}
    start_time = time()
    all_rows = []
    
    # Generate nb_restart random seeds
    if not config.seed is None:
        np.random.seed(config.seed)
    # random_integers = np.random.randint(1, np.iinfo(np.int64).max, size=config.nb_restart)
    random_integers = [2961117592790456252, 2088982207528943731, 3081631283570641468, 8995691763708460349, 4000403330823451636, 8340277551684584699, 4566788430246393127, 7600200035383095473, 2526317863656036632, 3962261494338773582, 3876959730493650161, 1037541385382358912, 1563606473002719751, 6529088322566579797, 2827346520451154704, 1474604590820959927, 7809417260860624931, 4167557155661664268, 1642267083232652958, 3031663374858588445, 8076260634657040038, 1976914570869114533, 3797019844903461837, 8064401917883778634, 4474282323894547811, 1431232741557951960, 6533432712165113895, 3819795048219773393, 8663594576030996008, 43619766979426289, 1505672038245335502, 2365500719954317019, 3869532470932946242, 1979571012237322463, 4378877619400273706, 8235834762636749987, 6933635805513244280, 6803371644830037103, 8630419751348583910, 8668768550578269795, 978490019062649973, 2492878069463728954, 6652936779678624522, 7837621703167184385, 4219524484672053421, 8586448846069910341, 1219551650593397160, 4614134575893284015, 2521180514302221196, 139461803194149163, 2429728845466792908, 1228114123412736828, 4020768933101726430, 5692475401135302516, 3398814225678216569, 552290420987581740, 809298291649084419, 3591036264735500290, 5990505058925022818, 5874548813433087504, 7273536979313159183, 1273992669979648702, 3937802502879282638, 1091586218429721774, 228402149009085889, 2097956487931670290, 5789268053371892729, 5477772463964859202, 7412677839256348158, 6873843748892639842, 1052373710513739668, 2310108886895402997, 4926558352806861983, 7110797152462971082, 5747404167437911069, 7718815854268114326, 6024513004670654227, 4204041335626434951, 2536160096115540659, 1872279649410221100, 551950983081441485, 2625234395870439720, 6607990591740276195, 7989219119998145726, 8685780248886961404, 8046725210455633916, 1686709441611246941, 322317053683935433, 7991733967151390367, 7434762842259515666, 5875182878953926212, 4396281671499961421, 6553246579369642593, 5875123000307758785, 118339050979037248, 2838576438053272923, 3074873212924904995, 2092552930943852837, 8960030690846070253, 1732009262058213432, 7765955805309249551, 8018965125559947094, 7833525024034857817, 1228700132010997597, 3819117996944905869, 4838737828381976268, 1148003592400811394, 5160585785695766927, 7539619660456535156, 6902901662218104679, 6727565861915126749, 2545652242780269044, 2862811504807858974, 62517528374648822, 2879256780639842195, 2842959847675554699, 1127677878813442233, 3725034168828744838, 389965989429828546, 9089701806854254761, 5126846437543357142, 3808780860185721772, 1958625272157173626, 2790711419368514863, 2305096097354188453, 7065657362366750938, 2044078197709512540, 7912200479305982760, 753353071543136778, 6651565947122766398, 2363744695358878823, 3065971164555219629, 7206069772710886274, 7956679457841656153, 8527873278218613491, 481614900094072698, 799026459232226727, 4860017554013734301, 3175025049527397333, 2714627936329108874, 8144991102880308005, 7286894715331108680, 8358852844041337714, 2316408910255363585, 2820163739107064618, 7994839191697997137, 1837110878530132226, 5989471734298534538, 5398099987035054751, 5356934894778064771, 4275324487009744653, 7469430626497428486, 3810942196217759279, 1526698611471544148, 1760404649879361, 3032158188095227355, 7596270640071972258, 3579370988324826172, 2376588134342496232, 2261085437298408515, 7427396541482963110, 8404940687792170894, 1052670265110005618, 2816975807372483513, 8361492820760402780, 4902702938219195807, 8175440895529777701, 4638160435143726915, 3469653465397890466, 6762418829037179066, 1916296393286851101, 2800687127012012888, 7343721558327493366, 4159526281658148267, 8700085121677913627, 8878515729764798292, 700628955209967503, 4038191618356884228, 6108977265190936315, 159306958056327382, 6672746344867748936, 6794202434822632105, 7029743886884746636, 3824434960559758067, 3127587462842780835, 1431858841242236731, 492169320565796628, 3681090740387275110, 1634845765294129736, 3497520790063866490, 1368197861702748112, 8650038192491235475, 1336625451542335641, 1746045589037256503, 5462048600586130856, 2391004804683265536, 6123382770032871032, 6747182391538446665]
    
    # Iterate over all random seeds
    with tqdm(total=len(random_integers), desc="Running MIG Synthesis Exploration ... ") as pbar: # Progress bar
            with concurrent.futures.ProcessPoolExecutor(max_workers=config.nb_workers) as executor:
                futures = [
                    executor.submit(run_mig_synth_explorer_single, tmp_dir_path, random_seed, final_synth_script_template)
                    # for random_seed in range(150, 151) # Range shifted by 1 because of seeding issues
                    for random_seed in random_integers
                ]
                
                # Collect results as they become available (order not guaranteed)
                for future in concurrent.futures.as_completed(futures):
                    all_rows.append(future.result())
                    pbar.update(1)
    
    # Build up the final dataframe
    results_df = pd.concat(all_rows, ignore_index=True)
    
    
    # Keep only the very best one
    # winner_path_str = min(res_dict, key=res_dict.get)
    # winner_cost = res_dict[winner_path_str]
    
    # Save results as csv
    if not Path("analysis").exists():
        Path("analysis").mkdir()
    results_df.to_csv(f"analysis/all_results_{config.exp_name}.csv")
    print(f"Result Database saved at {results_df}")
    # json.dump(res_dict, open(f"analysis/results_{config.exp_name}.json", "w"))
    
    # Save all verilog netlists if wanted
    if config.keep_all_files:
        tgt_dirpath = Path(f"all_mockturtle_designs_iter{config.iter_nb}")
        if not tgt_dirpath.exists():
            tgt_dirpath.mkdir()
        else:
            shutil.rmtree(tgt_dirpath)
            tgt_dirpath.mkdir()
            
        copy_all(tmp_dir_path, tgt_dirpath)
        results_df.to_csv(tgt_dirpath / f"0_results_{config.exp_name}.csv")
        # json.dump(res_dict, open(tgt_dirpath/f"0_results_{config.exp_name}.json", "w"))
        
    
    # Extract best design row (based on best criterion)
    print(results_df)
    winner_row = results_df.iloc[results_df[config.best_criterion_name].idxmin()]
    winner_cost = winner_row[config.best_criterion_name]
    winner_path_str = winner_row["design_path"]
    
    # Save the best verilog netlist
    if not config.is_first_iter:
        print(f"Winner cost: {winner_cost} | Initial mockturtle cost: {initial_mockturtle_cost}")
        if winner_cost < initial_mockturtle_cost:
            copy_winner(winner_path=Path(winner_path_str), output_file_path=config.output_file_path, res_dict=winner_row)
        else:
            print(f"Winner cost is not lower than the original best cost. The original mockturtle design has not been overwritten.")
    else:
        copy_winner(winner_path=Path(winner_path_str), output_file_path=config.output_file_path,  res_dict=winner_row)
    
    print(f"Best one has been selected based on criterion name `{config.best_criterion_name}`")
    print(f"mktl cost: {winner_row['mktl_cost']} | nb_transistors {winner_row['nb_transistors']}")
    print(f"Best design out of {config.nb_restart} iterations has been saved in {config.output_file_path}")
    end_time = time()
    
    print(f"All done in {end_time-start_time:.0f}s.")
    

if __name__ == "__main__":
    
    import argparse
    
    valid_best_criterion_names = ["nb_transistors", "mktl_cost", "nb_cells"]
    
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("--tgt_criterion_name", type=str, help=f"Criterion to use to decide whih design is the champion.", choices=valid_best_criterion_names)
    arg_parser.add_argument("--nb_restart", type=int, default=200)
    arg_parser.add_argument("--keep_all_files", action="store_true")
    arg_parser.add_argument("--iter_nb", type=int, default=1, help="Iteration number. Should be at least 1.")
    
    args = arg_parser.parse_args()
    
    assert args.iter_nb > 0, f"iter_nb argument should be at least 1"
    
    
    # Configuration
    config_dict = vars(args)
    config_dict.update({
        "nb_workers" : 50,
        "output_file_path" : Path("out/mydesign_mockturtle.v"),
        "delete_tmp_dir": True,
        "exp_name": "dev",
        "seed":None,
        "is_first_iter": args.iter_nb == 1,
        "best_criterion_name": args.tgt_criterion_name
    })
    config = Namespace(**config_dict)
    
    
    
    main(config)
    
    print("Exited properly\n\n\n\n.")
    