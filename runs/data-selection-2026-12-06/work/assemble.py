import json
J = lambda p: json.load(open(p))
t3 = {}
for k in ('proxy_vis/t1_image', 'proxy_vis/t1_noguard_image', 't2_qwen'):
    a = J(f'../../arena-v3/red/{k}/aggregate.json')
    t3[k] = {'headline_visible_paired_vs_random': a['headline_visible']['paired_vs_random'], 'label_noise': a['label_noise'],
             'matched_coarse_cells_vs_random': a['matched_coarse_cells_vs_random'],
             'blue': 'real Qwen3.8-27B (1 seed)' if 't2' in k else 'proxy stand-in scorer (10 seeds)'}
out = {'date': '2026-12-06',
       'part1_r5_visibility': J('part1.json'),
       'part1_open_blue_failure_selection': {**J('p3_selection.json'), 'fisher': {
           'wrong_vs_right_visible_of_tagged': {'wrong': '723/1174', 'right': '1604/2187', 'OR': 0.583, 'p': 3.5e-12},
           'wrong_vs_right_lns': {'wrong': '181/1833', 'right': '116/2377', 'OR': 2.14, 'p': 4.4e-10},
           'adversary400_vs_all_visible_of_tagged': {'adv': '116/238', 'all': '2327/3361', 'OR': 0.42, 'p': 2.5e-10},
           'adversary400_vs_all_lns': {'adv': '55/400', 'all': '297/4210', 'OR': 2.10, 'p': 1.1e-5}}},
       'part1e_arena_v3_head_rerank': J('agg_arm.json'),
       'part2_r5_vs_procedural': J('part2.json'),
       'part2_family_matched_fisher': {'side_block1': {'r5': '17/18', 'ev4': '5/10', 'p': 0.0126},
                                       'side_all': {'r5': '63/80', 'ev4': '5/10', 'p': 0.060},
                                       'cardiomegaly_all': {'r5': '21/37', 'ev4': '4/15', 'p': 0.068},
                                       'inserted_all': {'r5': '8/23', 'ev4': '1/4', 'p': 1.0}},
       'part2_t3_arena_v3': t3,
       'part3_lora_eval_v5_graded_PRIMARY': J('part3_v5.json'),
       'part3_lora_eval_v4_and_devsel_SECONDARY': J('part3.json'),
       'part3_selection': {**J('p3_selection.json'), 'controls': {'random': '400 uniformly sampled train items (seed 20261206), 195 base-wrong', 'visible': '400 sampled from 2197 visible & not-suspect items regardless of base outcome, 112 base-wrong'}, 'eval_v5_study_overlap': {'adversary': 0, 'teacher': 0, 'random': 0, 'visible': 0, 'w3_train_pool': 0}},
       'spend': J('spend.json')}
json.dump(out, open('../../../reports/adversary_vs_teacher.json', 'w'), indent=1)
print('ok')
