# Blue gym run

Failure bank: 10 items; types {'control|cardiomediastinal|false_alarm': 1, 'laterality|bone|missed': 1, 'laterality|lung|missed': 1, 'laterality|lung|wrong_sentence': 1, 'presence_absence|pleura|missed': 1, 'severity|cardiomediastinal|missed': 1, 'severity|cardiomediastinal|wrong_category': 1, 'severity|device|missed': 1, 'severity|lung|missed': 1, 'severity|lung|wrong_category': 1}
Gym session: solved first try 0, with feedback 4, unsolved 6
Memory diff: {'rules_added': 4, 'rules_removed': 0, 'rules_rejected': 0, 'exemplars_added': 4, 'exemplars_removed': 0, 'exemplars_rejected': 0}
GEPA: disabled 

| set | n | detection before | after | control flags before | after | discrimination before | after | fixed | broken |
|---|---|---|---|---|---|---|---|---|---|
| fresh | 10 | 3/9 | 7/9 | 0/1 | 0/1 | 0.3333 | 0.7778 | 4 | 0 |
| regression | 8 | 1/8 | 5/8 | 0/0 | 0/0 | None | None | 4 | 0 |
| ordinary | 16 | 4/8 | 5/8 | 0/8 | 2/8 | 0.5 | 0.375 | 1 | 2 |
