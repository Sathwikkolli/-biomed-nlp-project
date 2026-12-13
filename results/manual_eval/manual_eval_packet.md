# Manual evaluation packet (blind)

12 documents, two summaries each. Fill in `manual_eval_sheet.csv` while reading this file.

## Rubric

| Field | Scale | Meaning |
|---|---|---|
| faithfulness | 1-5 | 5 = every statement supported by the source; 3 = minor imprecision or small unsupported detail; 1 = major fabricated or contradicting claim |
| main_finding | 0-2 | 2 = main result / conclusion conveyed; 1 = partly; 0 = missing |
| unsupported_claim | Y/N | the summary states a medical claim the source does not support |
| omission | Y/N | a key entity or result from the reference conclusion is missing |
| readability | 1-5 | fluency and coherence |
| notes | text | describe each error (quote the problematic phrase) |

Judge each summary against the SOURCE text (sections shown below). Use the
reference conclusion only for `main_finding` and `omission`.


---

## Document 1: PMID 39675683

**Title:** A Randomized Study of Consolidation Chemoradiotherapy Versus Observation After First-line Chemotherapy in Advanced Gallbladder Cancers: RACE-GB study.

### Source (model input)

**PURPOSE:** Chemotherapy (CT) is the standard of care for patients presenting with unresectable advanced gallbladder carcinoma (GBC) but their prognosis remains poor. The value of consolidation CT and radiation therapy (RT) after initial CT is uncertain. We, therefore, conducted a single-center open-label randomized trial evaluating consolidation CTRT versus observation after 4 cycles of CT in patients whose disease did not progress during CT (partial responders/stable disease).

**METHODS AND MATERIALS:** Responders to 4 cycles of CT were randomized (1:1) to CTRT versus observation (n = 135). CTRT was delivered using 3-dimensional-conformal RT (Field in the field when required) along with concurrent capecitabine. The dose of RT was 45 Gy in 25 fractions to GBC and lymphatics followed by a boost of 9 Gy in 5 fractions to the GBC. The primary endpoint was overall survival (OS) which was calculated from the date of randomization.

**RESULTS:** A total of 67 patients were randomized to observation and 68 to CTRT. Consolidation CTRT led to an improvement in median OS from 4 to 10 months (hazard ratio, 0.43; 95% CI, 0.32-0.62; P < .001). The actual median OS from accrual was 7 months (95% CI, 6.114-7.88 months) versus 13 months (95% CI, 11.13 -14.84 months). Adverse events (grade 3 or higher) because of CTRT were nausea (3%), anemia (9%), gastrointestinal bleeding (5.8%), and hepatotoxicity (13%). Functional Assessment of Cancer Therapy-General score and the Functional Assessment of Cancer Therapy-Hepatobiliary score did not deteriorate because of CTRT compared with observation (P values, .053 and .097).

### Reference conclusion

> To our knowledge, this is the first-ever randomized study in a low-middle-income country setting to demonstrate that consolidation CTRT significantly prolonged OS without deterioration in quality of life and should be the alternative standard of care in advanced unresectable GBC.

### Summary A

> The value of consolidation CT and radiation therapy after initial CT is uncertain . We conducted a single-center open-label randomized trial evaluating consolidation CTRT versus observation after 4 cycles of CT in patients whose disease did not progress during CT .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['first-ever', 'unresectable gbc']*

### Summary B

> The value of consolidation CT and radiation therapy (RT) after initial CT is uncertain. We, therefore, conducted a single-center open-label randomized trial evaluating consolidation CTRT versus observation after 4 cycles of CT in patients whose disease did not progress during CT (partial responders/stable disease). Responders to 4 cycles of CT were randomized (1:1) to CTRT versus observation (n = 135).

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['first-ever', 'unresectable gbc']*


---

## Document 2: PMID 39676189

**Title:** An Online Mindfulness-based Intervention Decreases Stress, Anxiety, and Depression in Indian Healthcare Providers during the COVID-19 Pandemic: A Prospective Randomized Controlled Study.

### Source (model input)

**BACKGROUND:** The coronavirus disease 2019 (COVID-19) pandemic contributed enormously to the psychosocial distress of Indian healthcare providers. The mental well-being of the healthcare community remains an underappreciated priority in India. The primary objective was to observe the results of an online brief mindfulness-based intervention on stress, anxiety, and depression, and the secondary objective was to examine its effects on mindfulness characteristics and World health Organization (WHO) quality of life among Indian healthcare providers during pandemic times.

**METHODS:** The study population was randomized into two groups to attend either "mindfulness" sessions or "usual care" sessions. The outcome variables were stress (using the perceived stress scale: PSS), anxiety (generalized anxiety disorder scores: GAD7), depression (patient health questionnaire: PHQ9), mindfulness characteristics (Freiburg mindfulness inventory: FMI), and quality of life (WHO-QOL100). These variables were recorded pre- and postprogram. Statistical analysis included the use of unpaired and paired t -tests.

**RESULTS:** The postsession mean scores in the "mindfulness" group compared to the "usual care" group decreased significantly in PSS, GAD7, and PHQ9, with p < 0.0001, p = 0.0102, and p = 0.0462, respectively. There was an increase in FMI with p < 0.0001 and in WHO-QOL domains 1, 2, and 4, with p = 0.0008, p < 0.0001, and p = 0.0194, respectively.

### Reference conclusion

> The online brief mindfulness-based intervention created a positive effect on stress, anxiety, and depression. The postprogram mindfulness characteristics and WHO quality of life also improved in Indian healthcare providers during pandemic times. Further large-scale research will be needed to support these beneficial effects.

### Summary A

> The mental well-being of the healthcare community remains an underappreciated priority in India . The coronavirus disease 2019 (COVID-19) pandemic contributed enormously to psychosocial distress of Indian healthcare providers .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['anxiety', 'depression']*

### Summary B

> The outcome variables were stress (using the perceived stress scale: PSS), anxiety (generalized anxiety disorder scores: GAD7), depression (patient health questionnaire: PHQ9), mindfulness characteristics (Freiburg mindfulness inventory: FMI), and quality of life (WHO-QOL100). The postsession mean scores in the "mindfulness" group compared to the "usual care" group decreased significantly in PSS, GAD7, and PHQ9, with p < 0.0001, p = 0.0102, and p = 0.0462, respectively.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*


---

## Document 3: PMID 39680515

**Title:** Economic evaluation of an adjunctive intraocular and peri-ocular steroid vitreoretinal surgery for open globe trauma: Cost-effectiveness of the ASCOT randomised controlled trial.

### Source (model input)

**BACKGROUND:** In the United Kingdom, it is estimated that 5,000 patients sustain eye injuries or ocular trauma requiring hospital admission annually, of which 250 patients will be permanently blinded. This study explores the cost-effectiveness of Adjunctive Steroid Combination in Ocular Trauma (ASCOT) given during surgery versus standard treatment in vitreoretinal surgery in patients with open globe trauma.

**METHODS:** This economic evaluation was embedded alongside the ASCOT RCT (ClinicalTrials.gov Identifier: NCT02873026). We conducted a primary cost-effectiveness analysis from a National Health Service perspective using the proportion of patients who achieved a visual acuity of 10 or more letter improvement on the Early Treatment Diabetic Retinopathy Study (ETDRS) scale as the measure of effect, in developing incremental cost-effectiveness ratios (ICERs). Secondary cost-utility analysis using the EuroQol 5 Dimension 5 Level (EQ-5D-5L) to generate a cost per quality-adjusted life-year (QALY), and a cost-effectiveness analysis using vision-specific quality of life (QoL) was conducted. Sensitivity analyses were also applied to investigate parameter uncertainties.

**RESULTS:** The sample size of the ASCOT intervention arm and standard care arm of this study was 130 and 129, respectively. The intervention cost per patient was estimated at £132. The proportion of participants with an ETDRS of 10 or more letter improvement was 0.47 for the ASCOT group with a mean cost of £5,526 per patient, while the standard care group had an effect of 0.43 with a mean cost of £5,099 per patient. The ICER value of the primary outcome was £12,178 per 10 or more letter improvement on the ETDRS score. The secondary result in terms of cost per QALYs gained had a probability of 44% being cost-effective at a willingness-to-pay threshold of £30,000/QALY gained.

### Reference conclusion

> Though there is no formally accepted cost-effectiveness willingness-to-pay threshold for 10-letter or more improvement, the ASCOT intervention for open globe trauma is a low-cost intervention. The ASCOT intervention is not cost-effective when compared to the standard care in this group and setting. The proportion of patients in the ASCOT intervention arm with 10 or more letter improvement produced some positive results but this is outweighed by the costs.

### Summary A

> Study explores cost-effectiveness of Adjunctive Steroid Combination in Ocular Trauma (ASCOT) given during surgery versus standard treatment in vitreoretinal surgery in patients with open globe trauma .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> We conducted a primary cost-effectiveness analysis from a National Health Service perspective using the proportion of patients who achieved a visual acuity of 10 or more letter improvement on the Early Treatment Diabetic Retinopathy Study (ETDRS) scale as the measure of effect, in developing incremental cost-effectiveness ratios (ICERs). The proportion of participants with an ETDRS of 10 or more letter improvement was 0.47 for the ASCOT group with a mean cost of £5,526 per patient, while the standard care group had an effect of 0.43 with a mean cost of £5,099 per patient.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['trauma']*


---

## Document 4: PMID 39680823

**Title:** Phase II Trial of Risk-Enabled Therapy After Neoadjuvant Chemotherapy for Muscle-Invasive Bladder Cancer (RETAIN 1).

### Source (model input)

**PURPOSE:** Cisplatin-based neoadjuvant chemotherapy (NAC) followed by cystectomy is the standard of care for patients with muscle-invasive bladder cancer (MIBC). Mutations in DNA damage repair genes are associated with pathologic downstaging after NAC. We hypothesized that a combination of biomarker selection and clinical staging would identify patients for cystectomy-sparing active surveillance (AS).

**PATIENTS AND METHODS:** We conducted a single-arm, phase II, noninferiority trial to evaluate a risk-adapted approach for MIBC. Patients with cT2-T3N0M0 MIBC underwent NAC with accelerated methotrexate, vinblastine, doxorubicin, and cisplatin (AMVAC). Pre-NAC transurethral bladder tumor specimens were sequenced for mutations in ATM, ERCC2, FANCC, and RB1. Patients with ≥1 mutation and cT0 post-NAC began AS. The primary end point was metastasis-free survival (MFS) at 2 years for the entire cohort with the null hypothesis rejected if the lower bound exact one-sided 95% CI exceeds 64%.

**RESULTS:** Seventy patients were enrolled, 33 (47%) had a mutation, and 25 (36%) began per-protocol AS. With a median follow-up of 40 months, the 2-year MFS for all patients was 72.9% (lower bound exact one-sided 95% CI, 62.8). The 2-year MFS was 76.0% in the AS group (95% CI, 54.2 to 88.4) and 71.1% (95% CI, 55.5 to 82.1) in the remaining patients. In the AS group, 17 patients (68%) had some recurrence and 12 (48%) were metastasis-free with an intact bladder. The 2-year overall survival (OS) was 84.3% (95% CI, 73.4 to 91.0); OS was 88.0% (95% CI, 67.3 to 96.0) and 82.2% (95% CI, 67.6 to 90.7) in the AS and not-AS groups, respectively.

### Reference conclusion

> Patients with MIBC treated with AMVAC followed by a risk-adapted approach to local consolidation achieved a 2-year MFS rate of 73%. The primary end point was not met, but 17% of all enrolled patients and 48% of the AS group avoided cystectomy without metastatic disease.

### Summary A

> Mutations in DNA damage repair genes are associated with pathologic downstaging after NAC . We hypothesized that a combination of biomarker selection and clinical staging would identify patients for cystectomy-sparing active surveillance (AS)

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['amvac', 'mibc']*

### Summary B

> Cisplatin-based neoadjuvant chemotherapy (NAC) followed by cystectomy is the standard of care for patients with muscle-invasive bladder cancer (MIBC). Patients with ≥1 mutation and cT0 post-NAC began AS. The primary end point was metastasis-free survival (MFS) at 2 years for the entire cohort with the null hypothesis rejected if the lower bound exact one-sided 95% CI exceeds 64%. The 2-year MFS was 76.0% in the AS group (95% CI, 54.2 to 88.4) and 71.1% (95% CI, 55.5 to 82.1) in the remaining patients.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['amvac']*


---

## Document 5: PMID 39681780

**Title:** Tai Chi and Wellness Interventions for Veterans with Gulf War Illness: A Randomized Controlled Feasibility Trial.

### Source (model input)

**BACKGROUND:** Gulf War Illness (GWI) is a chronic multi-symptom illness that affects up to one-third of the 700,000 American military personnel deployed to the Persian Gulf region in 1990 and 1991. We conducted a randomized controlled trial to examine feasibility and the relative efficacy of two 12-week in-person group treatments (Tai Chi and Wellness) to address GWI symptoms of chronic pain, fatigue, and changes in mood and cognitive functioning.

**METHOD:** Male and female veterans were randomly assigned to Tai Chi (n = 27) or Wellness (n = 26) group interventions and assessed at four time points: baseline, post-treatment, 3-, and 9-month follow-up. Multilevel models with a treatment-by-time interaction term were utilized to evaluate treatment effects and changes in GWI-related outcomes over time.

**RESULTS:** Satisfaction was high, there were no adverse events, and over half the participants attended 75% or more sessions with no significant differences between groups. For pain interference, analyses revealed a significant quadratic effect of time with no differences between treatment groups. For general fatigue and a cognitive test of trail making, no significant effects were detected. For depressed mood, linear and quadratic time effects and the group x linear time interaction were significant indicating greater reductions for Tai Chi participants. For a verbal learning test, linear and quadratic time and the group x quadratic time interaction significantly predicted total recall with Tai Chi participants demonstrating more rapid initial improvements.

### Reference conclusion

> Findings indicate that both Tai Chi and Wellness are feasible and acceptable. Both interventions may have a salutary impact on pain interference, depression, and verbal learning with some advantages for Tai Chi.

### Summary A

> Gulf War Illness is a chronic multi-symptom illness that affects up to one-third of the 700,000 American military personnel deployed to the Persian Gulf region in 1990 and 1991 . We conducted a randomized controlled trial to examine feasibility and the relative efficacy of two 12-week in-person group treatments .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['depression', 'pain']*

### Summary B

> For pain interference, analyses revealed a significant quadratic effect of time with no differences between treatment groups. For depressed mood, linear and quadratic time effects and the group x linear time interaction were significant indicating greater reductions for Tai Chi participants. For a verbal learning test, linear and quadratic time and the group x quadratic time interaction significantly predicted total recall with Tai Chi participants demonstrating more rapid initial improvements.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['depression']*


---

## Document 6: PMID 39695496

**Title:** Antidepressant response time across intermittent theta burst stimulation regimens and efficacy indicators in adolescents depression: a secondary analysis from a randomized controlled trial.

### Source (model input)

**BACKGROUND:** Accelerated intermittent theta burst stimulation (aiTBS), which involves the administration of multiple daily sessions of iTBS, represents a novel regimen of repetitive transcranial magnetic stimulation. Studies have suggested that aiTBS may facilitate a fast response among patients with major depressive disorders. However, whether aiTBS can accelerate antidepressant response in adolescents suffering from depression is still unclear. Additionally, the potential indicators associated with antidepressant response in this population are still understudied.

**METHODS:** Ninety adolescents with depression were recruited and randomly assigned to aiTBS (two 600-pulse sessions of iTBS spaced for 10 min, N = 31), iTBS (one 600-pulse session, N = 29), or sham iTBS (N = 30) for two treatment weeks. Kaplan-Meier analysis was used to estimate the mean time to antidepressant response among the three groups. The analysis of covariance and the multiple logistic regression were applied to identify potential indicators associated with treatment response.

**RESULTS:** The mean time to antidepressant response was 7.45 weeks (95% CI: 6.19-8.72) in the aiTBS group, 5.62 weeks (95% CI: 4.09-7.16) in the iTBS group, and 5.07 weeks (95% CI: 3.56-6.58) in the sham group, respectively. The log rank test revealed no significant difference in the mean time to antidepressant response among the three groups (χ2 = 4.156, p = 0.125). For the antidepressant response, there were also no significant interactions between iTBS treatment regimens and the baseline characteristics. Notably, participants with higher motor threshold and worse global function at baseline were likely to be associated with early response and final response, respectively, while those who experiencing child-parent separation were associated with both early and final response. In addition, younger participants were more likely to experience recurrence during follow-up.

### Reference conclusion

> aiTBS did not demonstrate an advantage in terms of a fast antidepressant response. However, some pretreatment characteristics might serve as indicators of antidepressant response. This relatively simple application based on pretreatment characteristics seems to be a cost-effective method to identify adolescents who are more likely to develop an early antidepressant response and sustain it.

### Summary A

> AiTBS represents a novel regimen of repetitive transcranial magnetic stimulation . The study found no significant differences in the mean time to antidepressant response among the three groups .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> However, whether aiTBS can accelerate antidepressant response in adolescents suffering from depression is still unclear. Additionally, the potential indicators associated with antidepressant response in this population are still understudied. Kaplan-Meier analysis was used to estimate the mean time to antidepressant response among the three groups. For the antidepressant response, there were also no significant interactions between iTBS treatment regimens and the baseline characteristics.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*


---

## Document 7: PMID 39695579

**Title:** Client experiences of a task-shifting supported self-management intervention for depression in Vietnam.

### Source (model input)

**BACKGROUND:** The global burden of mental illness is substantial, with depression impacting close to 300 million people worldwide. This has been exacerbated within the context of the COVID-19 pandemic. Yet, in many low- and middle-income countries including Vietnam, there is a substantial treatment gap, with many requiring mental health care unable to access it. Task-shifting is an evidence-based approach that seeks to address this gap by utilizing non-specialist providers to provide care. While there is a large body of literature exploring task-shifting, there is little that explores the client experience. This paper describes the facilitators and barriers impacting the client experience of a task-shifting supported self-management (SSM) intervention for depression in Vietnam. SSM involves a client workbook and supportive coaching by non-specialist providers.

**METHODS:** This paper is situated within a randomized controlled trial that demonstrated the effectiveness of the SSM intervention in adult populations across eight provinces in Vietnam. Semi-structured interviews were conducted with a convenience sample of clients (recipients of the intervention) with depression caseness as measured by the Self-Report Questionnaire-20 depression screening measure, and providers (non-specialist "social collaborators") to explore SSM's acceptability and factors influencing participation and adherence. This paper presents the qualitative findings from an analysis of the interviews, focusing on the client perspective. Qualitative descriptive methods and thematic analysis were used.

**RESULTS:** Forty-five clients were interviewed. Sub-themes reported for the facilitators and benefits for the client experience of the SSM intervention were client-provider relationship building and family and community connections. Sub-themes reported for the barriers were clients' responsibilities, clients' health conditions, and consequences of stigma.

### Reference conclusion

> Due to challenges with sustaining and scaling up the in-person SSM intervention in Vietnam, the research team has pivoted to delivering the SSM intervention digitally through a smartphone-based app adapted from SSM, with direction from the Government of Vietnam. Findings from this study suggest that while digital interventions may support accessibility and convenience, they may neglect the critical human contact component of mental health care. Ultimately, a model that combines digital delivery with some form of human contact by a support person may be important.

### Summary A

> Task-shifting is an evidence-based approach that seeks to address this gap by utilizing non-specialist providers to provide care . In many low- and middle-income countries including Vietnam, there is a substantial treatment gap, with many requiring mental health care unable to access it .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> This paper describes the facilitators and barriers impacting the client experience of a task-shifting supported self-management (SSM) intervention for depression in Vietnam. Semi-structured interviews were conducted with a convenience sample of clients (recipients of the intervention) with depression caseness as measured by the Self-Report Questionnaire-20 depression screening measure, and providers (non-specialist "social collaborators") to explore SSM's acceptability and factors influencing participation and adherence. Sub-themes reported for the facilitators and benefits for the client experience of the SSM intervention were client-provider relationship building and family and community connections.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*


---

## Document 8: PMID 39699896

**Title:** Brief Outpatient Rehabilitation Program for Post-COVID-19 Condition: A Randomized Clinical Trial.

### Source (model input)

**IMPORTANCE:** Post-COVID-19 condition (PCC) is emerging as a common and debilitating condition with few treatment options.

**OBJECTIVE:** To assess the effectiveness of a brief outpatient rehabilitation program based on a cognitive and behavioral approach for patients with PCC.

**DESIGN, SETTING, AND PARTICIPANTS:** Patients with mild to moderate PCC were randomized 1:1 to an established transdiagnostic rehabilitation program or care as usual at a single referral center recruiting from the region of the South-Eastern Norway Regional Health Authority. Participants were followed up after treatment completion and 12 months after enrollment using participant-reported outcome measures. Data were collected from February 22, 2022, until April 15, 2024. Intention-to-treat analysis was performed.

**INTERVENTION:** The program consisted of 2 to 8 outpatient encounters with approximately 2 to 6 weeks between each encounter. The intervention was theoretically grounded in the cognitive activation theory of stress, and physicians and physiotherapists were trained in cognitive and behavioral approaches with targeted negative stimuli and response outcome expectancies being particularly important.

**MAIN OUTCOMES AND MEASURES:** Participant-reported physical function assessed by the Short-Form Health Survey 36 Physical Function Subscale (SF-36-PFS) served as the primary outcome. Secondary outcome measures were the remaining subscales of the SF-36, return to work self-efficacy and symptom scores on fatigue, postexertional malaise, breathlessness, cognitive difficulties, sleep problems, anxiety and depression symptoms, and smell and taste abnormalities. Safety measures included primary health care contacts; hospital admissions; initiation of pharmacologic and/or nonpharmacologic therapy; occurrence of novel disease, illness, or other health problems; worsening of selected key symptoms; working abilities; and thoughts of suicide.

**RESULTS:** A total of 473 patients with mild to moderate PCC were assessed for eligibility (n = 364 physician referred; n = 109 self-referred); 314 were included (225 females [72%]; mean [SD] age, 43 [12] years) and 231 completed the primary end point evaluation. The SF-36-PFS scores improved statistically and clinically significantly in the intervention group (score difference between groups, 9.2; 95% CI, 4.3-14.2; P < .001; Cohen d = 0.43; intention-to-treat analysis). The effect was sustained over time. Most secondary and safety measures favored the intervention.

### Reference conclusion

> In this randomized clinical trial, a brief outpatient rehabilitation program with a cognitive and behavioral approach in patients with PCC was effective and safe. This trial adds to the evidence supporting such interventions in routine clinical care. Future research should investigate which elements of this approach are the most effective and identify subgroups for which the current treatment is most relevant.

### Summary A

> To assess the effectiveness of a brief outpatient rehabilitation program based on a cognitive and behavioral approach for patients with PCC. Secondary outcome measures were the remaining subscales of the SF-36, return to work self-efficacy and symptom scores on fatigue, postexertional malaise, breathlessness, cognitive difficulties, sleep problems, anxiety and depression symptoms, and smell and taste abnormalities. The SF-36-PFS scores improved statistically and clinically significantly in the intervention group (score difference between groups, 9.2; 95% CI, 4.3-14.2; P < .001; Cohen d = 0.43; intention-to-treat analysis).

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> Post-COVID-19 condition (PCC) is emerging as a common and debilitating condition with few treatment options . Patients with mild to moderate PCC were randomized 1:1 to an established transdiagnostic rehabilitation program or care as usual at a single referral center . Participants were followed up after treatment completion and 12 months after enrollment using participant-reported outcome measures .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*


---

## Document 9: PMID 39709135

**Title:** Effects of a Comprehensive Program on Reducing Cancer-Related Fatigue: A Randomized Controlled Trial.

### Source (model input)

**CONTEXT:** Cancer-related fatigue (CRF) can affect patients undergoing chemotherapy severely. A comprehensive intervention targeted for reducing CRF is lacking.

**OBJECTIVES:** To evaluate the effectiveness of an innovative multifaceted web-based patient-empowered CRF management program for improving CRF, perceived self-efficacy for fatigue self-management (PSEFSM), physical activity, quality of sleep, anxiety, depression, pain and quality of life (QoL) among gastric cancer patients undergoing chemotherapy in China.

**METHODS:** A total of 92 eligible gastric cancer patients undergoing chemotherapy were recruited and randomly assigned to two groups. Participants in the intervention group received a 12-week CRF intervention including eight online sessions, patient diary for self-management practice; telephone follow-up and online support via WeChat. The control group received routine care. Primary outcome was CRF. Secondary outcomes included PSEFSM, physical activity, quality of sleep, anxiety, depression, pain, and QoL. Outcome variables were measured three times: at admission(T0), post-intervention(T1) and one-month post-intervention(T2). Repeated measures ANOVA or generalized estimating equations were used to evaluate the intervention effect.

**RESULTS:** Significant group by time interaction was found in the scores of total CRF and its three dimensions, PSEFSM, total physical activities, quality of sleep, anxiety, depression, and QoL of the two groups (P <0.05). No significant difference was found in pain scores (P >0.05).

### Reference conclusion

> This study provides evidence that an innovative multifaceted web-based patient-empowered CRF management program is effective in reducing CRF and improving related symptoms (depression, anxiety, quality of sleep), physical activity, PSEFSM and QoL for gastric cancer patients undergoing chemotherapy.

### Summary A

> Cancer-related fatigue (CRF) can affect patients undergoing chemotherapy severely . A comprehensive intervention targeted for reducing CRF is lacking in China .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['anxiety', 'depression', 'gastric cancer']*

### Summary B

> To evaluate the effectiveness of an innovative multifaceted web-based patient-empowered CRF management program for improving CRF, perceived self-efficacy for fatigue self-management (PSEFSM), physical activity, quality of sleep, anxiety, depression, pain and quality of life (QoL) among gastric cancer patients undergoing chemotherapy in China. Significant group by time interaction was found in the scores of total CRF and its three dimensions, PSEFSM, total physical activities, quality of sleep, anxiety, depression, and QoL of the two groups (P <0.05).

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*


---

## Document 10: PMID 39727036

**Title:** Impact of Bifurcation Lesions on Outcomes After FFR-Guided PCI or CABG.

### Source (model input)

**BACKGROUND:** In the era of first-generation drug-eluting stents and angiography-guided percutaneous coronary intervention (PCI), the presence of a bifurcation lesion was associated with adverse outcomes after PCI. In contrast, the presence of a bifurcation lesion had no impact on outcomes following coronary artery bypass grafting (CABG). Therefore, the presence of a coronary bifurcation lesion requires special attention when choosing between CABG and PCI. The aim of this study is to assess whether the presence of a bifurcation lesion still influences clinical outcomes after contemporary PCI using second-generation drug-eluting stent and fractional flow reserve (FFR) guidance versus CABG.

**METHODS:** The randomized FAME 3 trial (Fractional Flow Reserve Versus Angiography for Multivessel Evaluation) compared FFR-guided PCI using current drug-eluting stents with CABG in patients with 3-vessel coronary artery disease. The prespecified key end point at 3-year follow-up was the composite of death, myocardial infarction, or stroke. In this substudy, the impact of bifurcation lesions on outcomes after FFR-guided PCI and CABG was investigated.

**RESULTS:** The FAME 3 trial enrolled 1500 patients and 653 (45.2%) patients had at least 1 true bifurcation lesion. There was no difference in the composite of death, myocardial infarction, or stroke at the 3-year follow-up between patients with or without at least 1 true bifurcation lesion (11.6% versus 10.0%; hazard ratio, 1.17 [95% CI, 0.86-1.61]; P=0.32), regardless of revascularization strategy. The composite end point was not statistically different between FFR-guided PCI and CABG in patients with at least 1 true bifurcation lesion (hazard ratio, 1.27 [95% CI, 0.80-2.00]) or without a true bifurcation lesion (hazard ratio, 1.36 [95% CI, 0.87-2.12]), with no significant interaction (Pinteraction=0.81).

### Reference conclusion

> In patients with 3-vessel coronary artery disease, the presence of a true bifurcation lesion was not associated with a different treatment effect after FFR-guided PCI with contemporary drug-eluting stent versus CABG.

### Summary A

> The randomized FAME 3 trial (Fractional Flow Reserve Versus Angiography for Multivessel Evaluation) compared FFR-guided PCI using current drug-eluting stents with CABG in patients with 3-vessel coronary artery disease. The composite end point was not statistically different between FFR-guided PCI and CABG in patients with at least 1 true bifurcation lesion (hazard ratio, 1.27 [95% CI, 0.80-2.00]) or without a true bifurcation lesion (hazard ratio, 1.36 [95% CI, 0.87-2.12]), with no significant interaction (Pinteraction=0.81).

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> In the era of first-generation drug-eluting stents and angiography-guided percutaneous coronary intervention (PCI) the presence of a bifurcation lesion was associated with adverse outcomes after PCI . In contrast, the presence had no impact on outcomes following coronary artery bypass grafting (CABG) The presence of the presence requires special attention when choosing between CABG and PCI .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['3-vessel coronary artery disease']*


---

## Document 11: PMID 39740619

**Title:** Effectiveness of internet-based cognitive behavioral therapy in reducing suicidality among high-risk patients with depression: A multicenter randomized controlled trial in Korea.

### Source (model input)

**OBJECTIVES:** To compare the effectiveness of Internet-based cognitive behavioral therapy (iCBT) + treatment as usual (TAU) to TAU in patients with major depressive disorder (MDD) and suicidal risk.

**DESIGN:** This study was a multicenter, 1:1 single-blind randomized controlled trial (RCT) in which only the assessors were blinded.

**SETTING:** 5 tertiary hospitals in Korea.

**PARTICIPANTS:** 190 patients with depression aged 18-44 years who had suicidal ideation at baseline or had attempted suicide within the past month.

**INTERVENTION:** iCBT, consisted of five sessions over 4 weeks, and TAU including psychotherapy and pharmacotherapy. Data were collected through assessments and self-reports at baseline and at 6, 16, and 28 weeks after randomization.

**RESULTS:** 200 patients were randomized, while 10 patients withdrew their consent to the study. (iCBT + TAU = 97, TAU = 93). 39 patients in iCBT + TAU group and 30 patients in TAU group completed final follow-up. Suicidal attempt was observed in 3 patients in iCBT + TAU group and 2 patients in TAU group.

### Reference conclusion

> No significant difference presented in the number of suicide attempts between groups during the follow-up period. However, iCBT + TAU showed faster improvements in suicidal ideation intensity, depressive symptoms, and social stress than TAU in the short term, but were not sustained at the long-term follow-up.

### Summary A

> 190 patients with depression aged 18-44 years who had suicidal ideation at baseline or had attempted suicide within the past month. iCBT, consisted of five sessions over 4 weeks, and TAU including psychotherapy and pharmacotherapy. (iCBT + TAU = 97, TAU = 93). 39 patients in iCBT + TAU group and 30 patients in TAU group completed final follow-up. Suicidal attempt was observed in 3 patients in iCBT + TAU group and 2 patients in TAU group.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['depressive']*

### Summary B

> This study was a multicenter, 1:1 single-blind randomized controlled trial (RCT) in which only the assessors were blinded . 190 patients with depression aged 18-44 years had suicidal ideation at baseline or had attempted suicide within the past month . iCBT consisted of five sessions over 4 weeks, and TAU including psychotherapy and pharmacotherapy . Suicidal attempt was observed in 3 patients in iCbt + TAU group and 30 patients

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['depressive']*


---

## Document 12: PMID 39770886

**Title:** Effects of Nutritional Support with a Leucine-Enriched Essential Amino Acid Supplement on Body Composition, Muscle Strength, and Physical Function in Stroke Patients Undergoing Rehabilitation.

### Source (model input)

**BACKGROUND/OBJECTIVES:** Dietary protein intake can potentially influence renal function. This study aimed to elucidate the association between dietary protein supplementation and a decrease in the estimated glomerular filtration rate (eGFR) in Japanese stroke patients undergoing rehabilitation.

**METHODS:** From July 2017 to June 2021, 60 patients undergoing post-stroke rehabilitation were randomly assigned to a rehabilitation alone or rehabilitation nutrition group, which received 120 g Reha-Time Jelly® after each session. Both groups were followed up for 3 months. Serum nutritional markers (prealbumin and retinol-binding protein), muscle strength, body composition, renal function markers (eGFR based on creatinine [eGFR-Cr] and cystatin C [eGFR-Cys]), urinary protein-to-creatinine ratio (UPCR), and motor function (walking speed, 2-min walk distance, and chair stand test) were assessed at baseline and post-intervention.

**RESULTS:** Of the 60 participants (mean age: 70.2 ± 10.0 years), 39 were men (65.0%) and 19 (31.7%) had chronic kidney disease. Initial eGFR-Cr and eGFR-Cys values were 70.5 ± 17.2 and 66.6 ± 14.8 mL/min/1.73 m2, respectively. After the intervention, the rehabilitation nutrition group demonstrated a significantly greater increase in body mass index (BMI) and a smaller decrease in bone mineral content than the rehabilitation alone group. However, no significant between-group differences were noted in serum marker levels or motor function, including grip strength and knee extensor strength, on the paralyzed and non-paralyzed sides. The change in chair stand test performance indicated a trend toward improvement in the rehabilitation nutrition group. No significant differences were observed in the changes in renal function.

### Reference conclusion

> A 3-month nutritional supplementation intervention may help increase BMI, preserve bone mineral content, and support physical activity levels in patients undergoing post-stroke rehabilitation without negatively affecting renal function.

### Summary A

> 60 patients undergoing post-stroke rehabilitation were randomly assigned to a rehabilitation alone or rehabilitation nutrition group, which received 120 g Reha-Time Jelly after each session . Serum nutritional markers (prealbumin and retinol-binding protein) were assessed at baseline and post-intervention . No significant differences were observed in the changes in renal function .

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = []*

### Summary B

> This study aimed to elucidate the association between dietary protein supplementation and a decrease in the estimated glomerular filtration rate (eGFR) in Japanese stroke patients undergoing rehabilitation. Serum nutritional markers (prealbumin and retinol-binding protein), muscle strength, body composition, renal function markers (eGFR based on creatinine [eGFR-Cr] and cystatin C [eGFR-Cys]), urinary protein-to-creatinine ratio (UPCR), and motor function (walking speed, 2-min walk distance, and chair stand test) were assessed at baseline and post-intervention.

*Automatic flags: unsupported entities = []; numbers not in source = []; missing conclusion entities = ['post-stroke']*
