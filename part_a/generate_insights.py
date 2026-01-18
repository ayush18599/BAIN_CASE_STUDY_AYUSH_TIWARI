"""Part A Use Case 2: Generate insights and visualizations from extracted data"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Setup
plt.style.use('seaborn-v0_8-whitegrid')
OUTPUT_DIR = "visualizations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load data
segment = pd.read_csv("csv_outputs/1_segment_performance.csv")
metrics = pd.read_csv("csv_outputs/2_key_financial_metrics.csv")
channels = pd.read_csv("csv_outputs/4_distribution_channels.csv")
geo = pd.read_csv("csv_outputs/5_geographic_breakdown.csv")

# INSIGHT 1: China growth outperforms while Hong Kong struggles
fig, ax = plt.subplots(figsize=(10, 6))
x = range(len(segment)-1)
width = 0.35
seg_data = segment[segment['Segment'] != 'Total']
ax.bar([i - width/2 for i in x], seg_data['NBP_2022_$m'], width, label='2022', color='#2E86AB')
ax.bar([i + width/2 for i in x], seg_data['NBP_2021_$m'], width, label='2021', color='#A23B72')
ax.set_xlabel('Segment')
ax.set_ylabel('New Business Profit ($m)')
ax.set_title('Insight 1: NBP by Segment - China Growth vs Hong Kong Decline')
ax.set_xticks(x)
ax.set_xticklabels(seg_data['Segment'], rotation=45, ha='right')
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/insight1_segment_nbp.png", dpi=150)
plt.close()

# INSIGHT 2: Bancassurance channel shows strongest growth
fig, ax = plt.subplots(figsize=(8, 6))
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']
ax.bar(channels['Channel'], channels['Growth_%'], color=colors)
ax.set_ylabel('Growth (%)')
ax.set_title('Insight 2: Distribution Channel Growth - Bancassurance Leads')
ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
for i, v in enumerate(channels['Growth_%']):
    ax.text(i, v + 0.2, f'{v}%', ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/insight2_channel_growth.png", dpi=150)
plt.close()

# INSIGHT 3: Geographic diversification - SE Asia resilience
fig, ax = plt.subplots(figsize=(10, 6))
colors = ['red' if x < 0 else 'green' for x in geo['YoY_Change_%']]
ax.barh(geo['Region'], geo['YoY_Change_%'], color=colors, alpha=0.7)
ax.set_xlabel('Year-over-Year Change (%)')
ax.set_title('Insight 3: Geographic Performance - SE Asia Resilience vs HK Decline')
ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
for i, v in enumerate(geo['YoY_Change_%']):
    ax.text(v + 0.3, i, f'{v}%', va='center')
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/insight3_geographic_yoy.png", dpi=150)
plt.close()

# INSIGHT 4: Margin vs Volume trade-off
fig, ax = plt.subplots(figsize=(10, 6))
seg_plot = segment[segment['Segment'] != 'Total']
scatter = ax.scatter(seg_plot['APE_Sales_2022_$m'], seg_plot['NBP_Margin_2022_%'], 
                     s=seg_plot['NBP_2022_$m']/2, alpha=0.6, c=range(len(seg_plot)), cmap='viridis')
for i, row in seg_plot.iterrows():
    ax.annotate(row['Segment'], (row['APE_Sales_2022_$m'], row['NBP_Margin_2022_%']), 
                xytext=(5, 5), textcoords='offset points', fontsize=9)
ax.set_xlabel('APE Sales ($m)')
ax.set_ylabel('NBP Margin (%)')
ax.set_title('Insight 4: Volume vs Margin Trade-off (bubble size = NBP)')
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/insight4_margin_volume.png", dpi=150)
plt.close()

# INSIGHT 5: Key metrics YoY comparison
fig, ax = plt.subplots(figsize=(10, 6))
metrics_plot = metrics[metrics['Metric'].isin(['New Business Profit', 'Adjusted Operating Profit', 'IFRS Profit After Tax'])]
x = range(len(metrics_plot))
width = 0.35
ax.bar([i - width/2 for i in x], pd.to_numeric(metrics_plot['2022_$m']), width, label='2022', color='#2E86AB')
ax.bar([i + width/2 for i in x], pd.to_numeric(metrics_plot['2021_$m']), width, label='2021', color='#A23B72')
ax.set_ylabel('Amount ($m)')
ax.set_title('Insight 5: Key Profitability Metrics - Operating Profit Up Despite NBP Decline')
ax.set_xticks(x)
ax.set_xticklabels(metrics_plot['Metric'], rotation=15, ha='right')
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/insight5_profitability.png", dpi=150)
plt.close()

print("Generated 5 visualizations in", OUTPUT_DIR)

# Print insights summary
insights = """
================================================================================
PRUDENTIAL PLC 2022 - KEY INSIGHTS
================================================================================

INSIGHT 1: China Growth Outperforms While Hong Kong Struggles
- CPL (China) NBP grew 10% YoY ($387m vs $352m) despite challenging conditions
- Hong Kong NBP declined 48% ($384m vs $736m) due to Covid restrictions
- China's Greater Bay Area cluster grew 72%, offsetting Shanghai softness
- Visualization: insight1_segment_nbp.png

INSIGHT 2: Bancassurance Channel Shows Strongest Growth
- Bancassurance grew 9.1% YoY, outpacing all other channels
- Agency channel grew only 2.4% despite higher margins (65% vs 43%)
- Digital/Direct channel grew 3.2%, showing steady digital adoption
- Visualization: insight2_channel_growth.png

INSIGHT 3: Geographic Diversification Provides Resilience
- SE Asian markets (Indonesia +5.6%, Malaysia +5.9%, Singapore +7.1%) offset HK decline
- Hong Kong was the only market with negative growth (-14.3%)
- Africa showed solid 7.1% growth, validating expansion strategy
- Visualization: insight3_geographic_yoy.png

INSIGHT 4: Volume vs Margin Trade-off Across Segments
- Hong Kong maintains highest margin (74%) but lowest volume growth
- Singapore achieves strong balance: 65% margin with 13% APE growth
- Growth Markets have lowest margin (39%) but provide scale
- Visualization: insight4_margin_volume.png

INSIGHT 5: Operating Profit Resilience Despite NBP Decline
- Adjusted Operating Profit grew 8% to $3,375m despite 14% NBP decline
- Cost discipline: central expenses down 26%
- IFRS profit impacted by market volatility (-53%)
- Visualization: insight5_profitability.png

================================================================================
"""
print(insights)

with open("insights_summary.txt", "w") as f:
    f.write(insights)
