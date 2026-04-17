# Marketing Funnel & Conversion Performance Analysis

Task 3 of the Data Science & Analytics Internship at Future Interns.

## Overview

This project analyzes a simulated marketing funnel dataset across five channels
(Organic, Paid, Email, Social, Referral) and five funnel stages
(Awareness → Interest → Consideration → Intent → Conversion).

The goal is to identify where leads are dropping off, which channels perform
best, and what actionable steps can improve overall conversion.

## Key Findings

- Overall awareness-to-conversion rate: 4.7%
- Biggest drop-off: Interest → Consideration stage (69.2% drop-off)
- Best performing channel: Referral (11.4% CVR)
- Weakest performing channel: Social (1.1% CVR)

## Charts Generated

| File | Description |
|------|-------------|
| `outputs/01_overall_funnel.png` | Full funnel with stage-level drop-off |
| `outputs/02_stage_conversion_rates.png` | Stage-to-stage conversion rates |
| `outputs/03_channel_conversion_rates.png` | Overall CVR by channel |
| `outputs/04_leads_by_channel_stage.png` | Leads by channel across all stages |
| `outputs/05_dropoff_heatmap.png` | Drop-off % heatmap by channel and transition |

## Recommendations

1. The Interest → Consideration transition is the weakest point — 3,589 leads
   lost here. Investigate content gaps, CTA clarity, and follow-up timing.
2. Referral converts at 11.4% — understand what makes it work and apply
   those principles to other channels.
3. Social has a 1.1% CVR — review audience targeting and ad creative quality.
4. Consider retargeting at the Intent stage to recover near-converts.
5. Overall 4.7% funnel efficiency sits within the typical B2B SaaS benchmark
   (3–7%), but there is clear room to improve.

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python funnel_analysis.py
```

## Tools Used

- Python 3.x
- pandas, numpy — data generation and analysis
- matplotlib, seaborn — visualization
