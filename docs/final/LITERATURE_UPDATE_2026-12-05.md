# Literature update: radiology report verification and red/blue adversarial arenas

Checked December 5, 2026. This adds to [TARGETED_LITERATURE_REVIEW.md](TARGETED_LITERATURE_REVIEW.md) and does not repeat what it covers: CheXagent, MAIRA-2, Lingshu, MedGemma 2, HuatuoGPT-Vision, POPE, VCD, RadCliQ/ReXVal, RadFlag, FactCheXcker, Self-Refine, Reflexion, ExpeL, Voyager, and Huang et al. 2024. It also addresses the related-work gaps raised in the [simulated panel review](../../reports/review_2026-12-06/editorial_decision_package.md): SC-1, SC-2, SC-3, SC-4, SC-23 and SC-31.

## Method and limits

This is a targeted narrative review, not a systematic one. Two parallel searches covered (a) radiology report error detection, factuality metrics, CXR grounding and LLM-judge bias, and (b) red-teaming, self-play, arena evaluation, medical adversarial testing and experiential-memory agents. A paper is listed only if its primary record was opened: the arXiv abs page or API record, ACL Anthology, PMLR, NeurIPS proceedings or PMC. The 2026 records and the key 2025 arXiv records were then re-checked independently against arXiv and ACL Anthology. All claims come from abstracts or record pages; no full texts were read. A venue marked *(unconfirmed)* was not shown on the record that was opened. Many entries are preprints and have not been peer reviewed. Because the search was not exhaustive, no claim is made that any area is fully covered.

## Theme A: Radiology report error detection and synthetic error injection (SC-1)

The closest prior work treats error injection as a **static** process. ReXErr uses LLMs to inject errors that follow a radiologist-designed taxonomy [A1]. CorBenchX builds 26k injected CXR reports and finds the best zero-shot VLM detects only 50.6% of errors [A2]. Sun et al. fine-tune Llama-3-70B on four synthetic error types and reach F1 0.78 [A3]. Kim et al. show that when errors are rare, single-prompt detection has a PPV of 0.063; their multi-pass pipeline raises it to 0.159, and they validate externally on Open-i, the source of IU X-ray [A4]. Mahmood et al. train an image-grounded fact-checker on synthetic perturbations of findings and their locations (MICCAI 2025) [A5]. Wu et al. were early to test MLLMs on report error-checking [A6].

**Positioning:** RadArena's Red is an *adaptive* successor to ReXErr- and CorBenchX-style static injectors. The direct test of whether adaptation helps is a comparison of Red against a frozen ReXErr-style attack bank. The base-rate result in [A4] means precision measured on balanced injected sets will overstate real-world PPV.

## Theme B: Factuality metrics and their validity (SC-2)

Metrics have moved from label F1 to LLM error counting. GREEN counts clinically significant errors and is the most robust of the existing metrics [B1, B8]. RaTEScore is entity-aware and sensitive to negation [B2]. FineRadScore proposes line-level corrections with severity ratings [B3]. CheXprompt is a GPT-4 metric [B4]. CRIMSON (2026) adds a severity-weighted taxonomy covering false findings, missing findings and 8 attribute errors, plus the RadJudge and RadPref judge benchmarks [B5]. RadEval packages BLEU, BERTScore, CheXbert F1, RadGraph F1 and GREEN with significance tests and 450+ expert error labels [B6]. ReXrank reports 8 metrics and includes IU X-ray [B7]. VERT (2026) finds metrics systematically miscount omissions [B8]. RadGraph-XL is the successor to the original RadGraph extractor [B9].

**Positioning:** describe RadGraph as the basis for RadGraph F1, not only an extractor. Align Red's edit families with the CRIMSON or ReXErr taxonomy. Use GREEN or RaTEScore through RadEval as a deterministic cross-check on the LLM reviewers. Report reviewer agreement separately for omission edits.

## Theme C: CXR grounding, image reliance and context disruption (SC-3)

Several recent papers show that RadArena's image channel cannot be assumed to carry the evidence. Lotfinia et al. (2026) swap, occlude and remove images. When the image is swapped for one with the opposite label, 4 of 8 CXR VLMs keep about half their correct answers, and a text-only model beats two multimodal ones [C1]. MIRAGE (2026) shows frontier models describing images they were never given [C2]. MC-CXR (Findings of EMNLP 2026) holds the image fixed and finds misleading text context flips CXR decisions 45.6–78.1% of the time, usually toward the misleading label [C3]. Of all these papers, this is the closest measurement of how a Red-edited report can sway Blue. MedHEval's "context misalignment" category describes the same failure [C4]. MedVH finds medical LVLMs hallucinate more than general ones [C5]. ReXVQA offers a skill split (presence, location, negation) that can be used to stratify Blue's accuracy [C6]. Gu et al. report shortcut answering and brittleness to small prompt changes across health benchmarks [C7].

**Positioning:** this addresses review item SC-22, which says the claim that the image is discriminative is unsupported. Add swapped-image, blank-image and text-only controls for Blue, and report context-induced flip rates.

## Theme D: Red-teaming and attacker–defender co-evolution (SC-4)

The line of work runs from LM-on-LM red-teaming [D1], through alternating attacker and target updates (MART) [D2], quality-diversity attack archives (Rainbow Teaming) [D3] and novelty-rewarded attackers [D4], to 2025–2026 co-evolution. Self-RedTeam has one model play attacker and defender in online RL. It reports more diverse attacks and a more robust defender than training against a static attacker [D5]. DuoGuard frames generator and classifier as a minimax game [D6]. MAGIC (2026) trains *separate* attacker and defender agents and claims the defender generalises to unseen attacks [D7]. SSP (2026) adds UCB-scheduled replay of past failures [D8]. In medicine, DAS uses adaptive red-teaming agents, checked against clinicians, and finds models above 80% on MedQA become unreliable under dynamic attack [D9]. Other medical work includes clinician red-team workshops [D10], cross-modality mismatch attacks on medical MLLMs [D11], and static robustness benchmarks [D12, D13].

**Positioning:** Self-RedTeam, MAGIC and DAS are the strongest support for an adaptive attacker. Every one of them updates weights, except DAS, which is not co-evolutionary. RadArena's distinct contribution is bounded strategy memory with no weight updates. SSP is a warning that replay of hard cases could explain the gains on its own, which justifies RadArena's replay-curriculum control. Attack diversity [D3, D4] should be reported alongside success rate.

## Theme E: Self-play, debate and prover–verifier games (SC-4)

Prover–Verifier Games [E1] and SPC [E2] are structurally almost identical to RadArena. A "sneaky" generator injects plausible errors, and a verifier or critic learns to catch them. Both report verifier gains, though with RL rather than memory. R-Zero [E3] shows the challenger working explicitly as a curriculum generator, and Absolute Zero [E4] depends on a verifiable reward. These are the two readings RadArena must separate: genuine co-evolution versus a curriculum effect, and verifiable versus LLM-judged reward. The debate literature [E5–E8] shows adversarial pressure can help weaker judges. That benefit depends on the task and on information asymmetry [E7], and Blue's image access is exactly such an asymmetry. SPIN [E9] and SPAG [E10] evaluate against earlier frozen versions and on held-out tasks.

## Theme F: Arena evaluation, frozen opponents and red/blue protocols (SC-4)

PSRO shows that policies trained against one opponent overfit to it, which motivates cross-play against a population of past opponents [F1]. AI Control introduces the red-team/blue-team protocol: the blue protocol is frozen and the red team optimises against it [F2]. Ctrl-Z extends this to multi-step agents [F3]. Chatbot Arena supports Bradley–Terry ratings over pairwise outcomes [F4]. Cybench is a frozen, held-out agent benchmark from the security red-team tradition [F5]. CyberSecEval [F6] is weaker background.

**Positioning:** report a Red × Blue cross-play matrix over memory checkpoints, not only the latest co-evolved pair. Frame the frozen-opponent evaluation in AI Control terms.

## Theme G: LLM-as-judge bias (SC-31, SC-18)

Position, verbosity and self-enhancement biases [G1]. Order swaps flip verdicts, with balanced position calibration as a fix [G2]. Self-recognition drives self-preference [G3]. Position bias grows as the quality gap between candidates shrinks [G4], and subtle Red edits create exactly that small-gap condition. In radiology, LLM judges agreed with radiologists at QWK of −0.04 to 0.15 and preferred LLM-generated text 70–99% of the time [G5]. CRIMSON's RadJudge and RadPref [B5] and VERT [B8] offer ways to calibrate judges.

**Positioning:** Gemini 2.5 Flash serves as both a contestant and a reviewer. Per [G3], that shared family is a concrete threat, not a minor caveat. Use a reviewer from a different model family, judge in both orders, and validate on a radiologist-adjudicated subset if one is feasible.

## Theme H: Experiential memory agents beyond Reflexion and ExpeL (SC-23)

Dynamic Cheatsheet [H1] (curated memory at test time, no weight updates) is the closest match to RadArena's bounded memories, and it supplies a ready ablation set: no memory, full history, curated memory. ACE [H2] warns about "context collapse" when contexts are rewritten repeatedly. ReasoningBank [H3] learns from failures as well as successes. AWM [H4] and Evo-Memory [H5] provide held-out transfer and task-order protocols. Memento [H6] is another example of adaptation without weight updates. GEPA [H7] is a DSPy optimiser that gives the natural baseline of optimising Blue's prompt offline against a fixed attack bank. Comparing against that baseline is the cleanest test of whether co-evolution is needed at all.

## Design implications, ranked

These are inferences for RadArena, not findings reported by the cited papers.

1. **Image-reliance controls for Blue**: swapped, blank and text-only image conditions, plus context-flip rate [C1–C3]. This responds directly to SC-22.
2. **Static baselines for both roles**: Red against a frozen ReXErr/CorBenchX-style attack bank [A1, A2]. Blue against a GEPA-optimised prompt trained on that bank [H7]. Optionally, add a text-only fine-tuned detector [A3].
3. **Reviewer de-circularisation**: a reviewer from a different model family, judging in both orders, cross-checked with GREEN or RaTEScore via RadEval, and validated on a small adjudicated subset [B1, B6, G1–G5].
4. **Taxonomy and severity**: map edit families to CRIMSON or ReXErr categories and use severity-weighted scoring [A1, B3, B5].
5. **Cross-play and replay controls**: a Red × Blue checkpoint matrix [F1, F2] and a replay-curriculum arm [D8, E3]. Report attack diversity [D3, D4].
6. **Low-prevalence reporting**: report PPV at realistic error rates [A4].

## References

All entries were verified against the primary record linked. arXiv-only entries are preprints.

**A. Error detection and injection**
- [A1] Rao, Zhang, Acosta et al. (2024). ReXErr: Synthesizing clinically meaningful errors in diagnostic radiology reports. arXiv:2409.10829 (PSB 2025 per PhysioNet, unconfirmed). https://arxiv.org/abs/2409.10829
- [A2] Zou, Li, Lian et al. (2025). CorBenchX: Large-scale chest X-ray error dataset and vision-language model benchmark for report error correction. arXiv:2505.12057. https://arxiv.org/abs/2505.12057
- [A3] Sun, Teichman, Zhou et al. (2025). Generative large language models trained for detecting errors in radiology reports. arXiv:2504.04336. https://arxiv.org/abs/2504.04336
- [A4] Kim, Lee, Lee et al. (2025). A multi-pass large language model framework for precise and efficient radiology report error detection. arXiv:2506.20112. https://arxiv.org/abs/2506.20112
- [A5] Mahmood, Machado-Reyes, Wu et al. (2025). Phrase-grounded fact-checking for automatically generated chest X-ray reports. MICCAI 2025. https://arxiv.org/abs/2509.21356
- [A6] Wu, Kim, Keller et al. (2023). Exploring multimodal large language models for radiology report error-checking. arXiv:2312.13103. https://arxiv.org/abs/2312.13103

**B. Metrics**
- [B1] Ostmeier, Xu, Chen et al. (2024). GREEN: Generative radiology report evaluation and error notation. Findings of EMNLP 2024. https://aclanthology.org/2024.findings-emnlp.21
- [B2] Zhao, Wu, Zhang et al. (2024). RaTEScore: A metric for radiology report generation. EMNLP 2024. https://aclanthology.org/2024.emnlp-main.836
- [B3] Huang, Banerjee, Wu et al. (2024). FineRadScore. PMLR 252 (MLHC). https://proceedings.mlr.press/v252/huang24a.html
- [B4] Zambrano Chaves, Huang, Xu et al. (2025). Towards a clinically accessible radiology foundation model (LLaVA-Rad, CheXprompt). Nature Communications 16:3108. https://arxiv.org/abs/2403.08002
- [B5] Baharoon, Heintz, Raissi et al. (2026). CRIMSON: A clinically-grounded LLM-based metric for generative radiology report evaluation. arXiv:2603.06183. https://arxiv.org/abs/2603.06183
- [B6] Xu, Zhang, Abderezaei et al. (2025). RadEval: A framework for radiology text evaluation. EMNLP 2025 Demos. https://aclanthology.org/2025.emnlp-demos.40
- [B7] Zhang, Zhou, Yang et al. (2025). ReXrank: A public leaderboard for AI-powered radiology report generation. PMLR 281. https://proceedings.mlr.press/v281/zhang25b.html
- [B8] Bologna, Corbeil, Wilkens, Ben Abacha (2026). Towards better aligned LLM judges for radiology report evaluation across modalities and anatomies (VERT). arXiv:2604.03376. https://arxiv.org/abs/2604.03376
- [B9] Delbrouck et al. (2024). RadGraph-XL. Findings of ACL 2024. https://aclanthology.org/2024.findings-acl.765

**C. Grounding and image reliance**
- [C1] Lotfinia, Ziegelmayer, Adams et al. (2026). Vision-language models for chest radiography do not always need the image. arXiv:2606.17710. https://arxiv.org/abs/2606.17710
- [C2] Asadi, O'Sullivan, Cao et al. (2026). MIRAGE: The illusion of visual understanding. arXiv:2603.21687. https://arxiv.org/abs/2603.21687
- [C3] Lee, Kim, Choi (2026). MC-CXR: A multi-context chest X-ray benchmark for context-induced disruption in vision-language models. Findings of EMNLP 2026. https://aclanthology.org/2026.findings-emnlp.1681
- [C4] Chang, Huang, Bhatia et al. (2025). MedHEval. arXiv:2503.02157. https://arxiv.org/abs/2503.02157
- [C5] Gu, Chen, Liu et al. (2025). MedVH. Advanced Intelligent Systems. https://pmc.ncbi.nlm.nih.gov/articles/PMC12363988/
- [C6] Pal, Lee, Zhang et al. (2025). ReXVQA. arXiv:2506.04353. https://arxiv.org/abs/2506.04353
- [C7] Gu, Fu, Liu et al. (2025). The illusion of readiness in health AI. arXiv:2509.18234. https://arxiv.org/abs/2509.18234

**D. Red-teaming and co-evolution**
- [D1] Perez, Huang, Song et al. (2022). Red teaming language models with language models. arXiv:2202.03286 (EMNLP 2022, unconfirmed). https://arxiv.org/abs/2202.03286
- [D2] Ge, Zhou, Hou et al. (2023). MART: Multi-round automatic red-teaming. arXiv:2311.07689 (NAACL 2024, unconfirmed). https://arxiv.org/abs/2311.07689
- [D3] Samvelyan, Raparthy, Lupu et al. (2024). Rainbow Teaming. arXiv:2402.16822 (NeurIPS 2024, unconfirmed). https://arxiv.org/abs/2402.16822
- [D4] Hong, Shenfeld, Wang et al. (2024). Curiosity-driven red-teaming for LLMs. ICLR 2024. https://arxiv.org/abs/2402.19464
- [D5] Liu, Jiang, Liang et al. (2025). Chasing moving targets with online self-play RL for safer language models (Self-RedTeam). arXiv:2506.07468. https://arxiv.org/abs/2506.07468
- [D6] Deng, Yang, Zhang et al. (2025). Enhancing LLM safety through a theoretical minimax game lens (DuoGuard). arXiv:2502.05163. https://arxiv.org/abs/2502.05163
- [D7] Wen, He, Qi et al. (2026). MAGIC: A co-evolving attacker-defender adversarial game for robust LLM safety. arXiv:2602.01539. https://arxiv.org/abs/2602.01539
- [D8] Wang, Wang, Li et al. (2026). Be your own red teamer: Safety alignment via self-play and reflective experience replay. arXiv:2601.10589. https://arxiv.org/abs/2601.10589
- [D9] Pan, Jian, Hager et al. (2025). Addressing benchmarking gaps in LLMs for health and medicine with dynamic red-teaming. arXiv:2508.00923. https://arxiv.org/abs/2508.00923
- [D10] Balazadeh, Cooper, Pellow et al. (2025). Red teaming large language models for healthcare. arXiv:2505.00467. https://arxiv.org/abs/2505.00467
- [D11] Huang, Wang, Zhang et al. (2024). Medical MLLM is vulnerable: Cross-modality jailbreak and mismatched attacks. arXiv:2405.20775. https://arxiv.org/abs/2405.20775
- [D12] Xia, Chen, Tian et al. (2024). CARES: Trustworthiness in medical vision language models. NeurIPS 2024 D&B. https://arxiv.org/abs/2406.06007
- [D13] Chen, Li, Zhang et al. (2025). CARES: Safety and adversarial robustness in medical LLMs. arXiv:2505.11413. https://arxiv.org/abs/2505.11413

**E. Self-play, debate, prover–verifier**
- [E1] Kirchner, Chen, Edwards et al. (2024). Prover-verifier games improve legibility of LLM outputs. arXiv:2407.13692. https://arxiv.org/abs/2407.13692
- [E2] Chen, Zhang, Ma et al. (2025). SPC: Evolving self-play critic via adversarial games for LLM reasoning. arXiv:2504.19162. https://arxiv.org/abs/2504.19162
- [E3] Huang, Yu, Wang et al. (2025). R-Zero: Self-evolving reasoning LLM from zero data. arXiv:2508.05004. https://arxiv.org/abs/2508.05004
- [E4] Zhao, Wu, Yue et al. (2025). Absolute Zero: Reinforced self-play reasoning with zero data. arXiv:2505.03335. https://arxiv.org/abs/2505.03335
- [E5] Irving, Christiano, Amodei (2018). AI safety via debate. arXiv:1805.00899. https://arxiv.org/abs/1805.00899
- [E6] Khan, Hughes, Valentine et al. (2024). Debating with more persuasive LLMs leads to more truthful answers. arXiv:2402.06782. https://arxiv.org/abs/2402.06782
- [E7] Kenton, Siegel, Kramár et al. (2024). On scalable oversight with weak LLMs judging strong LLMs. arXiv:2407.04622. https://arxiv.org/abs/2407.04622
- [E8] Du, Li, Torralba et al. (2023). Improving factuality and reasoning through multiagent debate. arXiv:2305.14325. https://arxiv.org/abs/2305.14325
- [E9] Chen, Deng, Yuan et al. (2024). Self-play fine-tuning (SPIN). ICML 2024. https://arxiv.org/abs/2401.01335
- [E10] Cheng, Hu, Xu et al. (2024). Self-playing adversarial language game enhances LLM reasoning (SPAG). NeurIPS 2024. https://arxiv.org/abs/2404.10642

**F. Arena and red/blue protocols**
- [F1] Lanctot, Zambaldi, Gruslys et al. (2017). A unified game-theoretic approach to multiagent RL (PSRO). NIPS 2017. https://arxiv.org/abs/1711.00832
- [F2] Greenblatt, Shlegeris, Sachan et al. (2023). AI Control: Improving safety despite intentional subversion. arXiv:2312.06942. https://arxiv.org/abs/2312.06942
- [F3] Bhatt, Rushing, Kaufman et al. (2025). Ctrl-Z: Controlling AI agents via resampling. arXiv:2504.10374. https://arxiv.org/abs/2504.10374
- [F4] Chiang, Zheng, Sheng et al. (2024). Chatbot Arena. arXiv:2403.04132. https://arxiv.org/abs/2403.04132
- [F5] Zhang, Perry, Dulepet et al. (2024). Cybench. ICLR 2025. https://arxiv.org/abs/2408.08926
- [F6] Bhatt, Chennabasappa, Nikolaidis et al. (2023). Purple Llama CyberSecEval. arXiv:2312.04724. https://arxiv.org/abs/2312.04724

**G. LLM-as-judge bias**
- [G1] Zheng, Chiang, Sheng et al. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. NeurIPS 2023 D&B. https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract.html
- [G2] Wang, Li, Chen et al. (2024). Large language models are not fair evaluators. ACL 2024. https://aclanthology.org/2024.acl-long.511
- [G3] Panickssery, Bowman, Feng (2024). LLM evaluators recognize and favor their own generations. arXiv:2404.13076. https://arxiv.org/abs/2404.13076
- [G4] Shi, Ma, Liang et al. (2025). Judging the judges: Position bias in LLM-as-a-judge. IJCNLP-AACL 2025. https://aclanthology.org/2025.ijcnlp-long.18
- [G5] Yamagishi, Takamatsu, Hamaguchi et al. (2026). Blinded radiologist and LLM-based evaluation of LLM-generated Japanese translations of chest CT reports. arXiv:2604.02207. https://arxiv.org/abs/2604.02207

**H. Experiential memory**
- [H1] Suzgun, Yuksekgonul, Bianchi et al. (2025). Dynamic Cheatsheet: Test-time learning with adaptive memory. arXiv:2504.07952. https://arxiv.org/abs/2504.07952
- [H2] Zhang, Hu, Upasani et al. (2025). Agentic context engineering (ACE). ICLR 2026. https://arxiv.org/abs/2510.04618
- [H3] Ouyang, Yan, Hsu et al. (2025). ReasoningBank. ICLR 2026. https://arxiv.org/abs/2509.25140
- [H4] Wang, Mao, Fried et al. (2024). Agent workflow memory. arXiv:2409.07429. https://arxiv.org/abs/2409.07429
- [H5] Wei, Sachdeva, Coleman et al. (2025). Evo-Memory. arXiv:2511.20857. https://arxiv.org/abs/2511.20857
- [H6] Zhou, Chen, Guo et al. (2025). Memento: Fine-tuning LLM agents without fine-tuning LLMs. arXiv:2508.16153. https://arxiv.org/abs/2508.16153
- [H7] Agrawal, Tan, Soylu et al. (2025). GEPA: Reflective prompt evolution can outperform reinforcement learning. ICLR 2026. https://arxiv.org/abs/2507.19457

**Found in search but not verified** (do not cite without checking): LLM-RadJudge (arXiv 2404.00998), GEMeX (arXiv 2411.16778), AlphaStar league training (Nature 2019, page not opened), Red-teaming ChatGPT in medicine (npj Digit. Med. 2025), arXiv 2604.09841, arXiv 2603.20985, JMIR 2026 e86841 and e106250.

*AI disclosure: the searches, verification and synthesis were done with AI research agents (Claude). Entries were checked against primary records but should be read before being cited in the paper.*
