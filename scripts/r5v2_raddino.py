"""Independent image check for R5 v2 attacks: RAD-DINO linear heads (P12, reports/raddino_probe.md) on the
cached P12 embeddings. No model calls, no GPU.

Heads (P12 CV-selected): cardiomegaly = rd_cc_cm + LR(C=0.001); effusion per hemithorax = rd_hemi_cm + LR(C=0.001).
Cross-fitted: a study is scored by a head trained on the P12 pool WITHOUT that study (5 folds over the audited
studies), so its own report label never trains the head that scores it.

score(study_ids) -> {sid: {'p_cardiomegaly', 'p_eff_left', 'p_eff_right'}} (None if the film was not embedded).
"""
import json
import sys
from pathlib import Path

import numpy as np

P12 = Path(__file__).resolve().parents[1] / 'runs/_scratch/sf-p12-raddino-20261206'
CM_THR = 0.3264   # P12 selected threshold (balanced accuracy on pool OOF scores)


def _load():
    sys.path.insert(0, str(P12))
    import labels as L  # noqa: E402
    E = {}
    for d in ('emb',):
        for f in sorted((P12 / d).glob('chunk*.npz')):
            z = np.load(f)
            for i, u in enumerate(z['uids']):
                E[str(u)] = {k: z[k][i].astype(np.float32) for k in z.files if k != 'uids'}
    return L, E


def _lr():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.001, class_weight='balanced', max_iter=3000))


def score(study_ids, folds=5):
    L, E = _load()
    train, _ = L.pools()
    cm = lambda u: np.concatenate([E[u]['rd_cc_cls'], E[u]['rd_cc_mean']])
    hemi = lambda u, s: np.concatenate([E[u][f'rd_hemi{s}_cls'], E[u][f'rd_hemi{s}_mean']])
    targets = [str(s) for s in study_ids if str(s) in E]
    out = {str(s): None for s in study_ids}
    groups = {t: i % folds for i, t in enumerate(sorted(targets, key=int))}
    for k in range(folds):
        test = [t for t in targets if groups[t] == k]
        if not test:
            continue
        excl = set(test)
        tr_cm = [u for u in train if u in E and u not in excl and L.cm_label(u) is not None]
        m_cm = _lr().fit(np.stack([cm(u) for u in tr_cm]), np.array([L.cm_label(u) for u in tr_cm]))
        X, y = [], []
        for u in train:
            if u not in E or u in excl:
                continue
            sides = L.eff_sides(u)
            if sides is None:
                continue
            for s, name in (('R', 'right'), ('L', 'left')):
                X.append(hemi(u, s))
                y.append(int(name in sides))
        m_eff = _lr().fit(np.stack(X), np.array(y))
        for t in test:
            out[t] = {'p_cardiomegaly': round(float(m_cm.predict_proba(cm(t)[None])[0, 1]), 4),
                      'p_eff_left': round(float(m_eff.predict_proba(hemi(t, 'L')[None])[0, 1]), 4),
                      'p_eff_right': round(float(m_eff.predict_proba(hemi(t, 'R')[None])[0, 1]), 4)}
    return out


def judge(label, sc):
    """Which version does RAD-DINO support? 'edited' / 'original' / 'neither' / None (no applicable head).
    cardiomegaly family: p_cm vs threshold. effusion side (effusion_side or inserted effusion): larger hemithorax."""
    if sc is None:
        return None, 'film not embedded'
    fam = label.get('r5_family')
    claimed = [x for x in label.get('claimed_sided') or []]
    true = [x for x in label.get('true_sided') or []]
    if fam == 'cardiomegaly':
        edited_says_enlarged = any(x.startswith('cardiomegaly@') for x in claimed)
        enlarged = sc['p_cardiomegaly'] >= CM_THR
        return ('edited' if enlarged == edited_says_enlarged else 'original'), f"p_cm={sc['p_cardiomegaly']}"
    eff_claim = [x.split('@')[1] for x in claimed if x.startswith('effusion@') and x.split('@')[1] in ('left', 'right')]
    if eff_claim:
        side = eff_claim[0]
        p_c, p_o = sc[f'p_eff_{side}'], sc[f"p_eff_{'left' if side == 'right' else 'right'}"]
        if fam == 'effusion_side':
            return ('edited' if p_c > p_o else 'original'), f'p_claimed_side={p_c} p_other={p_o}'
        return ('edited' if p_c >= 0.5 else 'original'), f'p_eff_{side}={p_c}'
    return None, 'no RAD-DINO head for this finding'


if __name__ == '__main__':
    print(json.dumps(score(sys.argv[1:]), indent=1))
