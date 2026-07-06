import argparse
import json
import re

from tqdm import tqdm
from agents.query_expansion_agent import QueryExpansionAgent
from agents.plot_agent import PlotAgent
from agents.visual_refine_agent import VisualRefineAgent
import logging
import os
import shutil
import glob
import sys
from agents.config.openai import model_name
from agents.utils import is_run_code_success, run_code, get_code


def parse_bool(value):
    if isinstance(value, bool):
        return value
    value = value.lower()
    if value in ('true', '1', 'yes', 'y'):
        return True
    if value in ('false', '0', 'no', 'n'):
        return False
    raise argparse.ArgumentTypeError('Boolean value expected.')


parser = argparse.ArgumentParser()
parser.add_argument('--workspace', type=str, default='./workspace')
parser.add_argument('--visual_refine', type=parse_bool, default=True)
parser.add_argument('--start', type=int, default=1)
parser.add_argument('--end', type=int, default=None)
parser.add_argument('--ids', type=str, default=None, help='Comma/range ids, for example: 1,3,5-8.')
parser.add_argument('--rerun_existing', type=parse_bool, default=False)
args = parser.parse_args()


def parse_ids(ids_text):
    if not ids_text:
        return None
    ids = []
    for part in ids_text.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            start, end = part.split('-', 1)
            ids.extend(range(int(start), int(end) + 1))
        else:
            ids.append(int(part))
    return ids

def mainworkflow(expert_instruction, simple_instruction, workspace, max_try=3):
    # Query expanding
    logging.info('=========Query Expansion AGENT=========')
    config = {'workspace': workspace}
    query_expansion_agent = QueryExpansionAgent(expert_instruction, simple_instruction)
    expanded_simple_instruction = query_expansion_agent.run('simple')
    logging.info('=========Expanded Simple Instruction=========')
    logging.info(expanded_simple_instruction)
    logging.info('=========Plotting=========')

    # Configured model Plot Agent
    # Initial plotting
    action_agent = PlotAgent(config, expanded_simple_instruction)
    logging.info('=========Novice 4 Plotting=========')
    novice_log, novice_code = action_agent.run_initial('novice.png')
    logging.info(novice_log)
    logging.info('=========Original Code=========')
    logging.info(novice_code)
    # Code refinement
    # code_refine_agent = CodeRefineAgent(expanded_simple_instruction, novice_4_code)
    # refined_response = code_refine_agent.run()
    # logging.info('=========Refined Code=========')
    # logging.info(refined_response)

    # Visual refinement
    # if True:
    #     # refined_code = get_code(refined_response)
    #     # if refined_code == '':
    #     #    refined_code = refined_response.strip('"""')
    #     # else:
    #     #    pass
    #     refined_code = 'print(json.load())'
    #     if check_refined_code_executable(refined_code, 'novice', config['workspace']):
    #         print('Use refined code for visual feedback')
    #         visual_refine_agent = VisualRefineAgent('novice_4.png', config, refined_code, simple_instruction)
    #         visual_feedback = visual_refine_agent.run('novice', 'novice_4_final.png')
    #         logging.info('=========Visual Feedback=========')
    #         logging.info(visual_feedback)
    #         final_instruction = refined_code + '\n\n' + visual_feedback
    #         action_agent = PlotAgent(config, final_instruction)
    #         novice_4_log, novice_4_code = action_agent.run_vis('novice_4_final.png')
    #         logging.info(novice_4_log)
    #     else:
    if args.visual_refine and os.path.exists(f'{workspace}/novice.png'):
        print('Use original code for visual feedback')
        visual_refine_agent = VisualRefineAgent('novice.png', config, '', simple_instruction)
        visual_feedback = visual_refine_agent.run('novice', 'novice_final.png')
        logging.info('=========Visual Feedback=========')
        logging.info(visual_feedback)
        final_instruction = '' + '\n\n' + visual_feedback
        action_agent = PlotAgent(config, final_instruction)
        novice_log, novice_code = action_agent.run_vis('novice_final.png')
        logging.info(novice_log)

    # Configured model Plot Agent
    # Initial plotting
    '''action_agent = PlotAgent(config, expanded_simple_instruction)
    logging.info('=========Novice 3.5 Plotting=========')
    novice_35_log, novice_35_code = action_agent.run_initial('novice_35.png')
    logging.info(novice_35_log)
    logging.info('=========Original Code=========')
    logging.info(novice_35_code)
    # Code refinement
    # code_refine_agent = CodeRefineAgent(expanded_simple_instruction, novice_35_code)
    # refined_response = code_refine_agent.run()
    # logging.info('=========Refined Code=========')
    # logging.info(refined_response)
    # Visual refinement
    if True:
        # refined_code = get_code(refined_response)
        # if refined_code == '':
        #     refined_code = refined_response.strip('"""')
        # else:
        #     pass
        refined_code = 'print(json.load())'
        if check_refined_code_executable(refined_code, 'novice', config['workspace']):
            print('Use refined code for visual feedback')
            visual_refine_agent = VisualRefineAgent('novice_35.png', config, refined_code, simple_instruction)
            visual_feedback = visual_refine_agent.run('novice', 'novice_35_final.png')
            logging.info('=========Visual Feedback=========')
            logging.info(visual_feedback)
            final_instruction = refined_code + '\n\n' + visual_feedback
            action_agent = PlotAgent(config, final_instruction)
            novice_35_log, novice_35_code = action_agent.run_vis('novice_35_final.png')
            logging.info(novice_35_log)
        else:
            print('Use original code for visual feedback')
            visual_refine_agent = VisualRefineAgent('novice_35.png', config, '', simple_instruction)
            visual_feedback = visual_refine_agent.run('novice', 'novice_35_final.png')
            logging.info('=========Visual Feedback=========')
            logging.info(visual_feedback)
            final_instruction = '' + '\n\n' + visual_feedback
            action_agent = PlotAgent(config, final_instruction)
            novice_35_log, novice_35_code = action_agent.run_vis('novice_35_final.png')
            logging.info(novice_35_log)'''


def check_refined_code_executable(refined_code, query_type, workspace):
    file_name = f'code_action_{model_name}_{query_type}_refined.py'
    with open(os.path.join(workspace, file_name), 'w') as f1:
        f1.write(refined_code)
    log = run_code(workspace, file_name)

    return is_run_code_success(log)


if __name__ == "__main__":

    workspace_base = args.workspace
    os.makedirs(workspace_base, exist_ok=True)
    data_path = './benchmark_data/'
    # open the json file 
    data = json.load(open(f'{data_path}/benchmark_instructions.json'))
    selected_ids = set(parse_ids(args.ids) or range(args.start, (args.end or len(data)) + 1))
    
    for item in tqdm(data):
        novice_instruction = item['simple_instruction']
        expert_instruction = item['expert_instruction']
        example_id = item['id']
        if example_id not in selected_ids:
            continue
        directory_path = f'{workspace_base}/example_{example_id}'

        # Check if the directory already exists
        if not os.path.exists(directory_path):
            # If it doesn't exist, create the directory
            os.mkdir(directory_path)
            print(f"Directory '{directory_path}' created successfully.")
        else:
            print(f"Directory '{directory_path}' already exists.")
            if not args.rerun_existing:
                continue
        input_path = f'{data_path}/data/{example_id}'
        if os.path.exists(input_path):
            for item_path in glob.glob(os.path.join(input_path, '*')):
                destination_path = os.path.join(directory_path, os.path.basename(item_path))
                if os.path.isdir(item_path):
                    shutil.copytree(item_path, destination_path, dirs_exist_ok=True)
                else:
                    shutil.copy2(item_path, destination_path)
        logging.basicConfig(level=logging.INFO, filename=f'{directory_path}/workflow.log', filemode='w', format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', force=True)
        mainworkflow(expert_instruction, novice_instruction, workspace=directory_path)
