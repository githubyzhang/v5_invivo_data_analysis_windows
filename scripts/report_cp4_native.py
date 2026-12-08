"""Publish focused diagnostic recommendations, with auditable evidence links."""
import csv,html,itertools
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read
from review_cp4_native import OUT,table
from review_pilot_round2 import cross_lags

NOTES={
'c3_changed':('C3: promising, hold pending event attribution',
'R=0 but Q=0.292 fails the installed good-label criterion. This is not proof of contamination. The 191 matched, 56 unmatched native events and 50 lost historical timestamps have similar raw means and overlapping amplitude distributions; matched/unmatched mean correlation is 0.975. Native quarter stability is strong (minimum r=0.973). Two short intervals (17 and 18 samples) have complex raw traces that do not settle whether they are separate spikes or duplicate detections.',
'Inspect these two episodes on multiple electrodes and saved preprocessing, together with nearby competitor detections; then decide whether the complete C3 population supports a putative unit. Do not delete events simply to improve R/Q.'),
'c47_subgroups':('C47: hold whole population; prioritize a diagnostic split',
'Native C47 contains 866 old-C46-only matches, 180 old-C47-only matches and 22 unmatched events. Median raw peak-to-peak amplitudes are 127 versus 173 microvolts for the two main groups. Saved-PC features show substantial separation with overlap; raw and normalized raw PCA alone do not cleanly isolate them. Both occur throughout the recording. Whole-cluster R=0.196 barely passes 0.2; omitting the 22 unmatched events gives R=0.204. This membership sensitivity argues against treating the good label as decisive.',
'Test a reproducible boundary in native saved-feature space, independent of historical labels; account for every event and assess each subgroup and its competitors. Historical membership is supporting context, not a valid production split rule.'),
'tip_c0_c1_c2_c3':('C0/C1/C2: keep separate for now; hold for isolation',
'C0, C1 and C2 each fail R (0.615, 0.370, 0.556), with 15, 3 and 11 short intervals. Their peaks occupy sources 12, 8 and 0, and footprints differ despite waveform overlap. Tested pair unions do not resolve refractory failure. C3 has a distinctly different multiphasic mean and separates in normalized raw-feature space. These findings do not justify merging this neighborhood.',
'Review short-interval events and nearby feature competitors within each population. Spatial separation can support different units without establishing purity within each cluster.'),
'c18_c20_split':('C18/C20: prioritize a diagnostic merge assessment',
'Both clusters are automated good (428 and 511 events). Their common-electrode means correlate at 0.969, raw and normalized features overlap, amplitudes overlap throughout time, and peaks are on neighboring sources 1860 and 1856. Their union has R=0 and Q=0.00395, with one cross-cluster interval below 20 samples and none within two samples. Evidence supports a split-neuron hypothesis, but does not establish identity.',
'Inspect the one close cross-event episode and common-channel saved features with neighboring competitors. Recommend a bounded merge assessment before accepting them as either one or two units; no merge is applied.'),
'c21_subgroups':('C21: hold; whole population is unsuitable for single-unit acceptance',
'The 993 events divide into 599 old-C19-only, 338 old-C20-only, two matching both and 54 unmatched. The main groups have different amplitudes, but both retain refractory concerns (R=2.79 and 1.11); the whole cluster has R=4.13 and 46 short intervals. Simply restoring historical membership would not produce two clean accepted units.',
'Investigate event-level isolation before any subgroup acceptance. PCA here is exploratory: its balanced fit uses only two training events per group because the ambiguous group is tiny.'),
'c48_subgroups':('C48: hold; possible recoverable subgroup remains unvalidated',
'Of 414 events, 295 match old C45 only, 112 old C48 only and seven neither. The first subgroup passes R/Q (0/0.171), but the second fails (4/0.933); the whole cluster has five short intervals and R=2.86. Similar amplitude distributions and overlapping raw features do not supply a defensible simple split boundary.',
'Look for a stable native feature-defined subgroup and validate its event accounting and competitors. Do not accept the historical-match subset solely because its R/Q passes.'),
'c10_changed':('C10: propose withholding for insufficient evidence',
'Only nine detections exist; eight have complete raw windows, four matched to old C9 and four unmatched. The ninth is outside the complete-window domain. Kilosort does not test refractory status for populations of ten or fewer events. Sparse, unstable evidence is insufficient for putative-single-unit acceptance.',
'Keep the original cluster available; a longer valid recording or materially stronger event evidence would be needed to revisit it. Withholding does not establish that its events are non-neuronal.'),
'c19_changed':('C19: hold; substantial isolation problem',
'The 323 events include 190 old-C16 matches and 133 unmatched. Both groups have large refractory ratios (26.7 and 8.0); the whole cluster has 31 short intervals and R=17.7. Changed membership alone does not explain away the concern.',
'Prioritize event-level mixture/duplicate assessment if this population is pursued; do not accept either timing-defined subgroup without new evidence.'),
'c30_changed':('C30: hold; changed waveform and temporal composition',
'The 99 old-C30 matches and 53 unmatched events have different amplitudes (median 229 versus 156 microvolts) and mean correlation 0.667. Matched-event quarter counts are 9/13/16/61 versus 10/14/14/15 unmatched. The whole cluster fails R/Q and has minimum quarter correlation 0.800.',
'Review the late concentration and feature-defined subgroups before acceptance; neither an amplitude cutoff nor historical correspondence alone is sufficient.')}

def htable(rows):
    keys=list(rows[0]);return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in keys)+'</tr>' for r in rows)+'</tbody></table></div>'

def main():
    summary=read(OUT/'summary.json');metrics=list(csv.DictReader((OUT/'cluster_metrics.csv').open()));proposals=[]
    group_for={0:'tip_c0_c1_c2_c3',1:'tip_c0_c1_c2_c3',2:'tip_c0_c1_c2_c3',3:'c3_changed',10:'c10_changed',18:'c18_c20_split',19:'c19_changed',20:'c18_c20_split',21:'c21_subgroups',30:'c30_changed',47:'c47_subgroups',48:'c48_subgroups'}
    display=[]
    for r in metrics:
        k=int(r['cluster']);g=group_for[k];title,reason,nxt=NOTES[g]
        proposals.append(dict(run='cp2-native-int16-01',cluster=k,proposal='withhold_insufficient_evidence' if k==10 else 'hold',reason=reason,next_step=nxt,evidence=f'results/extra4_shank0/cp4-focused01/index.html#{g}',adoption='not_adopted'))
        display.append(dict(cluster=k,events=r['events'],auto=r['label'],R=f"{float(r['R']):.3f}" if r['R'] else 'untested',Q=f"{float(r['Q']):.4g}" if r['Q'] else 'untested',short_intervals=r['short_isi_lt20'],proposal=proposals[-1]['proposal']))
    table(ROOT/'docs/reviews/2026-12-08-cp4-native-proposals.csv',proposals);table(OUT/'proposals.csv',proposals)
    text='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CP4 focused native shank0 review</title><style>body{font:16px system-ui;line-height:1.6;max-width:1350px;margin:24px auto;padding:20px;color:#173844}h1,h2{line-height:1.25}img{max-width:100%;height:auto}.note{padding:20px;background:#e5f1ed;border-left:5px solid #297b76}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccd;padding:8px;text-align:left}.scroll{overflow:auto}section{margin-top:50px}a{color:#126574}</style></head><body><h1>CP4: focused native-int16 shank0 review</h1><p>8 December 2026 · 12 clusters · 9 evidence groups · Review proposals only</p><div class="note"><strong>No new accepted units, merges, splits or event exclusions.</strong> CP3 was committed and pushed as 51ebede. Historical accepted release v1 is preserved. Native C3 remains promising but unresolved; C47 merits a diagnostic split assessment; C18/C20 merit a diagnostic merge assessment. Other targets retain specific isolation, stability or sparse-evidence concerns.</div><p>All native IDs here belong to cp2-native-int16-01. “Old” refers to w7b-exclude248-01. Both exclude source1921: old binary248, native481. Cross-run correspondence is not a request to pool events from different runs.</p><h2>Per-cluster proposals</h2>'''+htable(display)
    text+='<h2>How to read the evidence</h2><p>R is the installed Kilosort refractory contamination proxy, not a probability; Q is its central-depletion significance proxy. Good requires R&lt;0.2 and Q&lt;0.2. R can exceed one, and R=0 alone is insufficient. Populations with ten or fewer events are untested. Short intervals are adjacent gaps &lt;20 samples (2 nominal ms, 1.984 physical ms), a separate descriptive count.</p><p>Means and footprints use all complete events and eight common active electrodes near each group anchor. Raw input-referred voltage uses -0.6103515625 microvolts/count, median baseline from [-100,-31], and no filtering/CAR. Features use [-20,+40] samples. Raw PCA includes amplitude; unit-norm PCA removes overall amplitude scale. Each fit balances up to 256 events per group, limited by its smallest group; very small groups can make the projection unstable. Neither projection is a validated classifier. Peak-to-peak amplitudes use the anchor electrode, not each event\'s individual peak. Footprint horizontal positions are electrode labels, not physical distances; CP3 supplies spatial maps.</p><p>Time plots use physical 10080 Hz; R/Q replay uses the sorter\'s nominal 10000 Hz. Pair histograms count all cross-event pairs, with no chance correction or synchrony claim. Historical-match groups use pair-local one-to-one matching within two samples. “Unmatched” means unmatched at that tolerance, not automatically artifact. Old C1 lost timestamps are historical detections, not native events.</p><p><a href="../cp3-comparison02/index.html">CP3: full spatial, quarter, exposure and correspondence context</a></p><nav>'+ ' · '.join(f'<a href="#{g}">{html.escape(NOTES[g][0].split(":")[0])}</a>' for g in summary['groups'])+'</nav>'
    for g in summary['groups']:
        title,reason,nxt=NOTES[g];z=np.load(OUT/f'{g}.npz');names=z['names'];pairs=list(itertools.combinations(range(len(names)),2));fig,axes=plt.subplots((len(pairs)+2)//3,3,figsize=(14,3.5*((len(pairs)+2)//3)),squeeze=False,layout='constrained')
        for ax,(i,j) in zip(axes.ravel(),pairs):
            lag=cross_lags(z[f'g{i}_times'],z[f'g{j}_times'],500);ax.hist(lag/10080*1000,bins=np.arange(-505,506,10)/10080*1000);ax.axvline(0,color='red',lw=.8);ax.set(title=f'{names[i]} vs {names[j]}',xlabel='Physical lag ms',ylabel='All cross-event pairs')
        for ax in axes.ravel()[len(pairs):]:ax.axis('off')
        fig.suptitle('Uncorrected cross-event lag counts; no chance correction');fig.savefig(OUT/f'{g}_ccg.png',dpi=110);plt.close(fig)
        text+=f'<section id="{g}"><h2>{html.escape(title)}</h2><p>{html.escape(reason)}</p><p><strong>Next evidence:</strong> {html.escape(nxt)}</p><a href="{g}.png"><img loading="lazy" src="{g}.png" alt="{html.escape(title)} waveforms and event features"></a><details><summary>Cross-event lag histograms</summary><img loading="lazy" src="{g}_ccg.png" alt="Cross-event lag counts"></details>'
        if g=='c47_subgroups':text+='<h3>Saved Kilosort PC features</h3><img src="c47_saved_pc.png" alt="C47 saved feature projection"><p>Same saved feature basis and physical channels for all C47 events. Historical lineage colors do not define a validated split. Balanced PCA trains on 22 events per group; separation is descriptive and requires stability checks.</p>'
        ks=[k for k,v in group_for.items() if v==g];pages=[p for p in summary['short_interval_pages'] if any(p.startswith(f'c{k}_short_') for k in ks)]
        text+='<p>'+ ' · '.join(f'<a href="{p}">{p}</a>' for p in pages)+'</p></section>'
    text+='<h2>Coverage and limitations</h2><p>All 119 short-interval pairs across the 12 targets have raw-trace pages. This is targeted diagnostic review, not exhaustive manual validation of every event or an all-59-cluster acceptance checkpoint. Reviewed group means/projections and selected short-event traces support the proposals; generating a trace does not imply its event identity was resolved. Diagnostic subgroup/union R/Q is not adopted curation. Quality masks and exposure annotations remain those in CP3; no new masking policy is adopted.</p><h2>Supporting files</h2><p>'+ ' · '.join(f'<a href="{f}">{f}</a>' for f in ['proposals.csv','cluster_metrics.csv','subgroups.csv','group_pairs.csv','event_features.csv','short_intervals.csv','summary.json','validation.json','manifest.json'])+'</p></body></html>'
    (OUT/'index.html').write_text(text,encoding='utf-8')
    print('CP4 report and 12-row proposal ledger prepared')
if __name__=='__main__':main()
