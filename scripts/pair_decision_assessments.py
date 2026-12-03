"""Authored pair assessments, 2026-12-03. No numerical classifier or adoption."""
GROUPS={
0:{'separate':'0/1 0/2 1/2 3/5 3/6 5/6 10/11 11/12 12/13 24/25 29/32 31/33 32/33 38/39 39/40 39/41 44/45 45/47 45/49 46/47',
   'sparse':'26/27','subgroup':'29/30 45/48','identity':'40/41 41/42 52/53','events':'43/44'},
1:{'separate':'1/3 5/6 6/7 7/8 10/11 15/16 15/17 23/24 27/28','sparse':'28/29','merge_test':'9/10 16/17',
   'unsupported':'0/1 1/2 11/12 11/13 14/15 21/23 22/23 26/28 28/30'},
2:{'separate':'1/2 2/3 4/6 7/8 9/10 10/11 12/13 13/14 13/16 14/15 15/16 16/17 17/18 17/19 18/21 20/21 20/23 22/23 22/24 23/24 23/25 23/26 25/26 28/29 29/30 37/39',
   'events':'0/1','merge_test':'4/5','identity':'27/28 37/38 38/39','sparse':'36/38',
   'unsupported':'30/31 30/32 35/38 39/40 41/42'},
3:{'separate':'0/1 0/2 0/4 2/3 3/4 4/5 10/11 11/12 14/16 15/16 19/20 22/23 25/26 30/31 31/32',
   'merge_test':'0/3 1/2 12/13','identity':'21/22 24/25','sparse':'8/10',
   'unsupported':'5/6 9/10 16/17 18/19 29/30 32/33 34/35'}
}
TITLES={'separate':'Keep separate populations; do not merge','sparse':'Identity unresolved: sparse evidence','subgroup':'Investigate internal subgroup; no whole-cluster merge','identity':'Identity unresolved: targeted isolation review','events':'Keep whole clusters separate; investigate coincident events','merge_test':'Test split-neuron hypothesis before deciding on a merge','unsupported':'Retain current exclusion; no supported merge or second unit'}
NEXT={
'separate':'Retain separate cluster IDs. Resolve each held cluster’s own quality concerns before accepting it as a putative single unit.',
'sparse':'Inspect every available event and its local spatial waveform, compare time-matched neighbors, and retain uncertainty if the recording cannot supply stronger isolation evidence.',
'subgroup':'Evaluate the documented within-cluster subgroup against the competing population across time and quality strata; do not pool whole clusters or delete a subgroup from mean similarity.',
'identity':'Review full shared-channel features and individual spatial waveforms in time strata, testing both separate-population and split-population explanations. A similar pooled mean or empty central bin is insufficient.',
'events':'Attribute the near-coincident events in shared raw/preprocessed windows before any deduplication. Recompute per-unit and hypothetical-union refractory evidence under an explicit event policy.',
'merge_test':'Create a diagnostic union without modifying originals; evaluate full-dimensional feature continuity, individual spatial waveforms, temporal drift and union refractory behavior. Compare against the separate-population explanation. Only a validated follow-up could justify a merge.',
'unsupported':'Keep original events and the existing withheld disposition. Do not absorb unsupported events into a neighboring unit merely to improve counts; any attribution change requires event-level evidence.'}
NOTES={
'0:0/1':'Same pooled peak does not imply one neuron: waveform polarity/shape and shared-feature populations differ. c1 is already accepted; c0 retains its own R/short-interval concern.',
'0:0/2':'The user’s Phy observation agrees with the raw maps: b3 versus b0, 90 um apart, stable in all four sampled quarters. Prior feature populations also separate; both remain held for their own purity concerns.',
'0:1/2':'Distinct waveform shape and feature populations support separation despite strongly similar amplitude envelopes. c1 acceptance does not transfer to c2.',
'0:3/5':'Prior common-channel features separate the main populations; c3 peak variation across quarters and R failure remain individual concerns.',
'0:3/6':'The selected-run feature populations separate, and the dominant spatial peaks differ. c3’s variable peak neighborhood is not a reason to merge it into c6.',
'0:5/6':'Only one electrode pitch separates raw peaks and waveform means are similar, but common-channel features separate. Preserve the two already accepted identities.',
'0:10/11':'Distinct stable footprints support separation; only two shared PC channels limit isolation inference. c11’s R/Q failures are not repaired by combining it with c10.',
'0:11/12':'Different dominant footprints and mostly separated projected populations argue against pooling. c12’s internal 402/71 grouping needs its own review.',
'0:12/13':'Dominant feature populations and spatial means differ. The unresolved c12 subgroup and c13 amplitude/purity concerns prevent automatic individual acceptance.',
'0:24/25':'Different raw/feature populations favor keeping IDs separate, with limited confidence because counts and late c24 support are sparse. Absence of close cross-pairs is not proof of a shared neuron.',
'0:26/27':'16 versus 35 events, unstable sampled peak locations and only three shared feature channels leave identity unresolved; pooling for more events is unjustified.',
'0:29/30':'The 57-event minority inside c29, not its dominant population, is the relevant competitor to c30. HR2 found its raw difference persists through quarters; assess this subgroup rather than merging both clusters.',
'0:29/32':'Different stable footprints and separated feature populations support separation. The sharp lagged cross-event peak needs attribution if pursued; it establishes neither a merge nor a connection.',
'0:31/33':'The dominant populations separate in stored features and spatial means. c31’s historical consolidation and persistent internal groups are a separate within-cluster question.',
'0:32/33':'Distinct stable footprints and clear feature separation support keeping both accepted populations. Numerous near-coincident pairs and the broad central elevation are uncorrected timing evidence, not grounds for merging or a synchrony claim.',
'0:38/39':'Distinct raw footprints favor separation. There are no shared stored PC channels in the old comparison, so feature isolation is unavailable rather than negative.',
'0:39/40':'Main feature populations separate and footprints differ. c40’s persistent internal 92/180 grouping remains unresolved independently of c39.',
'0:39/41':'Main feature populations and raw footprints differ. c41’s overlap with c42 is a different pair question.',
'0:40/41':'Pooled waveform similarity and partial feature overlap are confounded by c40’s internal subgroups. Assess the subgroup boundary jointly before concluding two pure units or a merge.',
'0:41/42':'Full shared-PC neighbor mixing (about .230/.102) and drifting nearby quarter peaks leave overlap unresolved; two near-coincident pairs alone do not settle identity.',
'0:43/44':'49 near-coincident one-to-one pairs were inspected in HR2. Most full-feature neighborhoods remain distinct (.043/.030 other-cluster fractions), while an unmodified union has 119 short adjacent intervals. Target the coincident subset, not a wholesale merge.',
'0:44/45':'Dominant feature populations differ, while c44 coincidence attribution and c45 internal structure remain open. Whole-cluster pooling would conflate those problems.',
'0:45/47':'Dominant projected populations differ; c47 retains its accepted status. c45’s subgroup/background structure does not support absorbing it into c47.',
'0:45/48':'Whole-cluster feature neighborhoods are mostly distinct, but c45’s 123/223 subgroup structure persists. Similar pooled means and zero near-coincident matches do not establish one neuron.',
'0:45/49':'Distinct spatial means support separation; no shared stored PC channels means the pair lacks independent feature-isolation coverage.',
'0:46/47':'Same raw peak and similar means are outweighed by separated tested feature populations. c46’s R failure remains an individual hold concern.',
'0:52/53':'Full shared-feature overlap (.141/.329 other-neighbor fractions), sparse early c53 evidence and changing c53 peak support leave identity unresolved.',
'1:9/10':'Strong raw similarity, nearby/overlapping quarter peaks and partly overlapping feature clouds make a split-neuron test worthwhile. Zero near-coincident events in these low-count trains is not enough to authorize a merge.',
'1:16/17':'Same pooled raw peak, similar means and partial feature overlap support a split-neuron hypothesis, but only 32/58 events and sparse cross-timing evidence prevent a final merge recommendation.',
'1:23/24':'Stable distinct spatial footprints and dominant feature clouds support separation. c24’s 3- and 4-sample within-cluster pairs require event attribution, not merging with c23.',
'1:28/29':'Eight c29 events and unstable quarter peaks cannot establish an independent identity or a split of c28. c28 also has its own 3-sample pair.',
'2:0/1':'Stable distinct maxima argue against a whole-cluster merge, but eight near-coincident pairs show attribution-ambiguous shared deflections in W16B. Retain the accepted c1/held c0 distinction pending event-level resolution.',
'2:4/5':'Overlapping features and raw means, a shared pooled peak and similar quarter neighborhoods warrant a split-neuron test. Low counts and c5 R/Q failure mean even a merged population might remain unsuitable.',
'2:14/15':'Different stable footprints and dominant feature populations support separation despite similar raw means. c14’s 3-sample event and clipping concerns remain individual.',
'2:20/21':'Highly similar amplitude envelopes and one-pitch peak separation do not override clear feature-population separation. Keep the accepted units distinct.',
'2:22/24':'Main feature clouds differ despite nearby peaks. c24’s R failure and complex short intervals remain a purity problem, not evidence to merge into accepted c22.',
'2:25/26':'Shared-channel features separate despite similar raw means and nearby peaks. Retain both accepted identities.',
'2:27/28':'Overlapping feature tails and similar means leave isolation unresolved. c27’s changed membership and R failure cannot be fixed by copying control events or pooling with c28.',
'2:36/38':'17 c36 events have variable quarter backgrounds and wandering peak support; a localized mean alone cannot settle the relationship to c38.',
'2:37/38':'Partly overlapping feature populations, c38 refractory failures and varying nearby peaks require joint isolation review. Current evidence supports neither a whole-cluster merge nor two accepted units.',
'2:37/39':'Main projected populations and raw footprints differ, favoring separate IDs. Their respective overlap with c38 remains unresolved and prevents counting this as two newly accepted units.',
'2:38/39':'Substantial feature overlap and similar spatial means remain concerning despite different pooled peaks. c39’s improved automatic label and weaker quarter3 do not resolve identity.',
'3:0/3':'Same pooled peak, similar means and partly overlapping features make a split-neuron test plausible. c3 has only 32 events and variable backgrounds; c0 also has refractory concerns.',
'3:1/2':'Same stable raw peak and shared control origin favor testing a split-neuron explanation, but separated dominant feature clouds and different waveform shapes are counterevidence. No automatic merge; c2 also has quality exceptions.',
'3:12/13':'Raw maps shift the maxima apart, but amplitude envelopes remain highly similar and feature tails overlap. This conflicts with treating peak distance as decisive; test split/drift versus separate populations across time and quality strata.',
'3:15/16':'Dominant feature populations and footprints differ. c15’s detached subgroup and quality exposure remain unresolved within c15; preserve accepted c16 separately.',
'3:21/22':'Limited two-channel feature coverage, sparse events and weaker late c21 support leave separation unresolved despite different pooled maxima.',
'3:24/25':'Both lack first-quarter events, have variable backgrounds and overlap in limited features. Distinct raw maxima do not establish two pure units; close pairs also need attribution.',
'3:30/31':'Very different raw spatial waveforms support separation despite feature overlap. c31’s limited/variable quarter support prevents automatic acceptance.'
}

def assessments():
    result={}
    for s,groups in GROUPS.items():
        for category,pairs in groups.items():
            for pair in pairs.split():
                key=f'{s}:{pair}';assert key not in result
                note=NOTES.get(key)
                if note is None:
                    if category=='unsupported':note='At least one member is already withheld for insufficient repeatable unit evidence or incomplete boundary context. Its apparent map maximum is not a reliable neuron location; this comparison does not justify adding it to its neighbor.'
                    elif category=='sparse':note='Very few events and unstable quarter spatial support limit the pair interpretation. Preserve separate IDs provisionally without declaring two neurons.'
                    else:note='The reviewed multichannel waveform/footprint differences favor retaining separate populations. The feature and timing panels provide limited corroboration rather than a formal isolation test; sparse or quality-affected members retain their individual limitations.'
                result[key]=dict(category=category,recommendation=TITLES[category],reason=note,next_action=NEXT[category])
    return result
