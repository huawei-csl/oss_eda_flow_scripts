from pathlib import Path
import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams['font.size'] = 20

percentile_nbs = [1,5,10,25,50,75,90,99]

def get_values_at_draw_number(values:list[int], nb_values_drawn:int, nb_repeat:int=1000):
    count = 0
    minimums = []
    percentiles = []
    while count < nb_repeat:
        draws = np.random.choice(values, size=nb_values_drawn, replace=False)
        minimums.append(np.amin(draws))
        count += 1
        percentiles.append(np.percentile(draws, percentile_nbs))
    average_min = np.mean(minimums)
    avg_percentiles = np.vstack(percentiles)
    avg_percentiles = np.mean(avg_percentiles, axis=0)
    
    return average_min, avg_percentiles


def plot_average_value(values:np.ndarray, num_restarts:int, exp_name:str, nb_repeat:int=10, value_type:str="mktl_cost", cost_target:str="mktl_cost"):
    """Plots the average value reached at each number of draws from a list of values.

    Args:
        values: A list of values to draw from.
        num_draws: The maximum number of draws to perform.
    """
    
    real_minimum = np.amin(values)

    # Compute distribution steps
    nb_restart_sim = []
    averages_sim_list = []
    avg_percentiles_sim_list = []
    
    for i in range(1, num_restarts):
        nb_restart_sim.append(i)
    
        average_min_sim, avg_percentiles_sim = get_values_at_draw_number(values, i, nb_repeat=nb_repeat)
        averages_sim_list.append(average_min_sim)
        avg_percentiles_sim_list.append(avg_percentiles_sim)
        
    avg_percentiles_sim_array = np.vstack(avg_percentiles_sim_list)
        
        # print(f"Nb values drawn: {i} | Average minimum cost reached: {averages_sim[-1]} | Real Minimum: {real_minimum}")
    
    relative_diff = lambda x: - (real_minimum - x)/real_minimum*100
    get_back = lambda y: (y/100*real_minimum + real_minimum)
    # percentages_sim = np.abs(real_minimum - averages_sim)/real_minimum*100
   
    ax0:plt.axes
    fig, ax0 = plt.subplots(1,1, figsize=(15, 15))

    ax0.plot(nb_restart_sim, averages_sim_list, label="(L) Average minimum over N restarts", c="red")
    for idx, percentile_nb in enumerate(percentile_nbs):
        ax0.plot(nb_restart_sim, avg_percentiles_sim_array[:,idx], label=f"(L) Average percentile {percentile_nb} over N restarts")
    ax0.set_xlabel("Number of Restarts Done")
    ax0.set_ylabel(f"MIG Explorer Results | {value_type}")
    ax0.set_title(f"{value_type} vs. Number of Draws | {exp_name}\nCost target of python wrapper was: {cost_target}")
    ax0.axhline(real_minimum, label=f"(L) Absolute Minimum after {len(values)} restarts", c="red")
    ax0.set_xscale('log')
    
    # Set ylim correclty
    ax0.set_ylim(real_minimum*0.99, np.percentile(averages_sim_list, 99.9))
    
    plt.minorticks_on()
    plt.grid(visible=True, which='major', color='grey', linestyle='-', alpha=0.5)
    plt.grid(visible=True, which='minor', color='grey', linestyle='--', alpha=0.2)
    
    ax1 = ax0.secondary_yaxis("right", functions=(relative_diff, get_back))
    ax1.set_ylabel("Relative Distance to Minimum (%)")
    
    # ax1.minorticks_on()
    # second_ticks = ax1.get_yticks()
    for tick in [5,10,15,20]:
        ax0.axhline(get_back(tick),  color='darkgreen', linestyle='-', alpha=0.5)
        print(tick)
        print(get_back(tick))
    # ax1.grid(visible=True, axis='y', which='major', color='darkgreen', linestyle='-', alpha=0.5)
    # ax1.grid(visible=True, , which='minor', color='darkgreen', linestyle='--', alpha=0.2)
    
    ax0.legend()
    plt.tight_layout()

    filepath = Path(f"synth/mn_restart_vs_avg_cost-{value_type}-_{exp_name}.png")
    plt.savefig(filepath, dpi=200)
    print(f"Figure saved at {filepath}")



def main(exp_name):
    # res_dict = pd.read_csv(f"synth/all_mockturtle_designs_iter1/0_results_dev.csv")
    res_dict = pd.read_csv(f"synth/analysis/all_results_dev.csv")
    
    
    for value_type in ["mktl_cost", "nb_transistors"]:
        print(f"Analyzing chances of getting good results for synth flow V2 (== iter1 of synth flow V3) for cost: {value_type}")
        values = res_dict[value_type].to_numpy()
        np.nan_to_num(values, nan=1e9)
        
        plot_average_value(values, len(values)+1, exp_name, nb_repeat=1000, value_type=value_type, cost_target="mktl_cost")
    

if __name__ == "__main__":
    
    exp_name = "MULT4BLUT_MKTLCOST_TOT3000"
    main(exp_name)
    # exp_name = "MULT4BSTAR"
    # main(exp_name)
    # exp_name = "MULT3BLUT"
    # main(exp_name)
    # exp_name = "MULT3BSTAR"
    # main(exp_name)
    