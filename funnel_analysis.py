import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os

np.random.seed(42)

# ── output folder ──────────────────────────────────────────────────────────────
os.makedirs("outputs", exist_ok=True)

# ── simulate marketing funnel data ─────────────────────────────────────────────
channels = ["Organic", "Paid", "Email", "Social", "Referral"]
stages   = ["Awareness", "Interest", "Consideration", "Intent", "Conversion"]

# realistic lead volumes per channel at awareness stage
awareness_leads = {
    "Organic":  3200,
    "Paid":     2800,
    "Email":    1500,
    "Social":   2100,
    "Referral":  900,
}

# conversion rates per stage per channel (awareness → interest → ... → conversion)
# each tuple: (mean, std) for a normal draw, clipped to reasonable bounds
stage_rates = {
    "Organic":  [0.52, 0.31, 0.48, 0.62],
    "Paid":     [0.44, 0.27, 0.41, 0.55],
    "Email":    [0.61, 0.38, 0.52, 0.70],
    "Social":   [0.38, 0.22, 0.35, 0.50],
    "Referral": [0.65, 0.45, 0.58, 0.75],
}

records = []
for ch in channels:
    count = awareness_leads[ch]
    records.append({"channel": ch, "stage": "Awareness", "leads": count})
    for i, rate in enumerate(stage_rates[ch]):
        # add a little noise so the data doesn't look perfectly smooth
        noisy_rate = np.clip(rate + np.random.normal(0, 0.02), 0.10, 0.95)
        count = int(count * noisy_rate)
        records.append({"channel": ch, "stage": stages[i + 1], "leads": count})

df = pd.DataFrame(records)

# ── overall funnel (summed across channels) ────────────────────────────────────
overall = df.groupby("stage")["leads"].sum().reindex(stages).reset_index()
overall.columns = ["stage", "leads"]

overall["conversion_from_awareness"] = (
    overall["leads"] / overall.loc[overall["stage"] == "Awareness", "leads"].values[0] * 100
).round(2)

overall["stage_to_stage_rate"] = (
    overall["leads"] / overall["leads"].shift(1) * 100
).round(2)

overall["drop_off"] = overall["leads"].shift(1) - overall["leads"]
overall["drop_off_pct"] = (overall["drop_off"] / overall["leads"].shift(1) * 100).round(2)

# ── channel-level summary ──────────────────────────────────────────────────────
channel_summary = []
for ch in channels:
    sub = df[df["channel"] == ch].set_index("stage")["leads"].reindex(stages)
    top  = sub["Awareness"]
    bot  = sub["Conversion"]
    rate = round(bot / top * 100, 2)
    channel_summary.append({
        "channel":          ch,
        "awareness_leads":  top,
        "conversions":      bot,
        "overall_cvr":      rate,
    })

ch_df = pd.DataFrame(channel_summary)

# ── 1. overall funnel chart ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 7))

colors = ["#2196F3", "#42A5F5", "#64B5F6", "#90CAF9", "#BBDEFB"]
max_val = overall["leads"].max()

for idx, row in overall.iterrows():
    width  = row["leads"] / max_val
    left   = (1 - width) / 2
    ax.barh(
        y=4 - idx,
        width=width,
        left=left,
        color=colors[idx],
        edgecolor="white",
        height=0.6
    )
    # label always placed at center of full chart width, outside the bar if narrow
    label = f'{row["stage"]}  —  {int(row["leads"]):,} leads'
    ax.text(0.5, 4 - idx, label,
            ha="center", va="center", fontsize=10, fontweight="bold",
            color="white" if width > 0.3 else "#333")

    if idx > 0:
        ax.text(0.5, 4 - idx + 0.42,
                f'drop-off: {row["drop_off_pct"]:.1f}%',
                ha="center", va="bottom", fontsize=8, color="#555")

ax.set_xlim(0, 1)
ax.set_ylim(-0.5, 4.8)
ax.axis("off")
ax.set_title("Overall Marketing Funnel", fontsize=14, fontweight="bold", pad=12)
plt.tight_layout()
plt.savefig("outputs/01_overall_funnel.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 2. stage-to-stage conversion rates (overall) ──────────────────────────────
stage_pairs = [
    f"{stages[i]} →\n{stages[i+1]}" for i in range(len(stages) - 1)
]
rates = overall["stage_to_stage_rate"].dropna().values

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(stage_pairs, rates, color="#42A5F5", edgecolor="white", width=0.55)

for bar, val in zip(bars, rates):
    ax.text(bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{val:.1f}%",
            ha="center", va="bottom", fontsize=10, fontweight="bold")

ax.set_ylim(0, 100)
ax.set_ylabel("Conversion Rate (%)", fontsize=11)
ax.set_title("Stage-to-Stage Conversion Rates", fontsize=14, fontweight="bold")
ax.axhline(50, color="#e53935", linestyle="--", linewidth=1, alpha=0.6, label="50% benchmark")
ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig("outputs/02_stage_conversion_rates.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 3. channel performance — overall conversion rate ──────────────────────────
ch_sorted = ch_df.sort_values("overall_cvr", ascending=True)

fig, ax = plt.subplots(figsize=(8, 5))
bar_colors = ["#ef5350" if v < 10 else "#66BB6A" if v > 14 else "#FFA726"
              for v in ch_sorted["overall_cvr"]]
bars = ax.barh(ch_sorted["channel"], ch_sorted["overall_cvr"],
               color=bar_colors, edgecolor="white", height=0.55)

for bar, val in zip(bars, ch_sorted["overall_cvr"]):
    ax.text(val + 0.2, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%", va="center", fontsize=10, fontweight="bold")

ax.set_xlabel("Overall Conversion Rate (%)", fontsize=11)
ax.set_title("Conversion Rate by Channel (Awareness → Conversion)", fontsize=13, fontweight="bold")
ax.axvline(ch_df["overall_cvr"].mean(), color="#1565C0", linestyle="--",
           linewidth=1.2, label=f'avg: {ch_df["overall_cvr"].mean():.1f}%')
ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig("outputs/03_channel_conversion_rates.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 4. leads by channel and stage (grouped bar) ────────────────────────────────
pivot = df.pivot_table(index="stage", columns="channel", values="leads", aggfunc="sum")
pivot = pivot.reindex(stages)

fig, ax = plt.subplots(figsize=(10, 6))
pivot.plot(kind="bar", ax=ax, width=0.65, colormap="Blues_r", edgecolor="white")
ax.set_xlabel("Funnel Stage", fontsize=11)
ax.set_ylabel("Number of Leads", fontsize=11)
ax.set_title("Leads by Stage and Channel", fontsize=14, fontweight="bold")
ax.legend(title="Channel", bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=9)
ax.set_xticklabels(stages, rotation=15, ha="right")
sns.despine()
plt.tight_layout()
plt.savefig("outputs/04_leads_by_channel_stage.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 5. drop-off heatmap by channel and stage transition ───────────────────────
transition_order = [f"{stages[i][:5]}→{stages[i+1][:5]}" for i in range(len(stages) - 1)]

drop_records = []
for ch in channels:
    sub = df[df["channel"] == ch].set_index("stage")["leads"].reindex(stages)
    for i in range(len(stages) - 1):
        pair = transition_order[i]
        top  = sub[stages[i]]
        bot  = sub[stages[i + 1]]
        pct  = round((top - bot) / top * 100, 1) if top > 0 else 0
        drop_records.append({"channel": ch, "transition": pair, "drop_off_pct": pct})

drop_df       = pd.DataFrame(drop_records)
heatmap_pivot = drop_df.pivot(index="channel", columns="transition", values="drop_off_pct")
heatmap_pivot = heatmap_pivot[transition_order]  # enforce correct column order

fig, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(
    heatmap_pivot, annot=True, fmt=".1f", cmap="YlOrRd",
    linewidths=0.5, linecolor="white",
    cbar_kws={"label": "Drop-off %"},
    ax=ax
)
ax.set_title("Drop-off % by Channel and Funnel Transition", fontsize=13, fontweight="bold")
ax.set_xlabel("Funnel Transition", fontsize=11)
ax.set_ylabel("Channel", fontsize=11)
plt.tight_layout()
plt.savefig("outputs/05_dropoff_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()

# ── print analysis report ──────────────────────────────────────────────────────
print("=" * 62)
print("  MARKETING FUNNEL & CONVERSION PERFORMANCE REPORT")
print("=" * 62)

print("\n--- overall funnel summary ---")
for _, row in overall.iterrows():
    if pd.isna(row["drop_off_pct"]):
        print(f"  {row['stage']:<18}  {int(row['leads']):>5} leads")
    else:
        print(f"  {row['stage']:<18}  {int(row['leads']):>5} leads   "
              f"(drop-off from prev: {row['drop_off_pct']:.1f}%)")

total_awareness   = overall.loc[overall["stage"] == "Awareness",   "leads"].values[0]
total_conversions = overall.loc[overall["stage"] == "Conversion",  "leads"].values[0]
overall_rate      = round(total_conversions / total_awareness * 100, 2)
print(f"\n  overall awareness-to-conversion rate: {overall_rate}%")

print("\n--- biggest drop-off stage ---")
worst = overall.dropna(subset=["drop_off_pct"]).sort_values("drop_off_pct", ascending=False).iloc[0]
print(f"  {worst['stage']} stage has the highest drop-off at {worst['drop_off_pct']:.1f}%")
print(f"  ({int(worst['drop_off']):,} leads lost at this step)")

print("\n--- channel performance ---")
for _, row in ch_df.sort_values("overall_cvr", ascending=False).iterrows():
    print(f"  {row['channel']:<10}  {row['awareness_leads']:>4} leads in  "
          f"→  {row['conversions']:>3} conversions  "
          f"({row['overall_cvr']:.1f}% CVR)")

best    = ch_df.sort_values("overall_cvr", ascending=False).iloc[0]
weakest = ch_df.sort_values("overall_cvr").iloc[0]
print(f"\n  best performing channel:    {best['channel']} ({best['overall_cvr']:.1f}% CVR)")
print(f"  weakest performing channel: {weakest['channel']} ({weakest['overall_cvr']:.1f}% CVR)")

print("\n--- actionable recommendations ---")
print(f"  1. focus on the {worst['stage']} stage — it has the steepest drop-off.")
print(f"     investigate friction points: content gaps, unclear cta, slow follow-up.")
print(f"  2. replicate what {best['channel']} does well — its nurturing or targeting")
print(f"     approach appears more effective than other channels.")
print(f"  3. {weakest['channel']} has the lowest conversion rate ({weakest['overall_cvr']:.1f}%).")
print(f"     review targeting criteria, ad creative, or audience quality for this channel.")
print(f"  4. the intent-to-conversion step is typically where purchase friction lives.")
print(f"     consider retargeting campaigns or incentives (trial, discount) at this stage.")
print(f"  5. overall funnel efficiency is {overall_rate}% — benchmark against industry")
print(f"     averages (b2b saas: ~3-7%, e-commerce: ~1-4%) to gauge performance.")

print("\n--- saved charts ---")
for f in sorted(os.listdir("outputs")):
    print(f"  outputs/{f}")

print("\n" + "=" * 62)