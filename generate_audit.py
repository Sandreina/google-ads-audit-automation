#!/usr/bin/env python3
"""
RoadGuard Interlock - Comprehensive Google Ads Audit Report Generator
Reporting Period: Jan 16, 2026 - Feb 15, 2026
Comparison Period: Dec 16, 2025 - Jan 15, 2026
Account ID: 963-262-0331
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
import os

# ============================================================
# DATA
# ============================================================

# Current Period Account Totals (Jan 16 - Feb 15, 2026)
current = {
    'spend': 21633.03,
    'clicks': 7236,
    'impressions': 116455,
    'conversions': 2829.97,
    'conv_value': 738274.48,
}
current['ctr'] = current['clicks'] / current['impressions'] * 100  # 6.21%
current['avg_cpc'] = current['spend'] / current['clicks']  # $2.99
current['cpa'] = current['spend'] / current['conversions']  # $7.65
current['roas'] = current['conv_value'] / current['spend']  # 34.13
current['conv_rate'] = current['conversions'] / current['clicks'] * 100  # 39.1%

# Previous Period Account Totals (Dec 16, 2025 - Jan 15, 2026)
previous = {
    'spend': 20654.15,
    'clicks': 8793,
    'impressions': 210325,
    'conversions': 3130.31,
    'conv_value': 670230.47,
}
previous['ctr'] = previous['clicks'] / previous['impressions'] * 100  # 4.18%
previous['avg_cpc'] = previous['spend'] / previous['clicks']  # $2.35
previous['cpa'] = previous['spend'] / previous['conversions']  # $6.60
previous['roas'] = previous['conv_value'] / previous['spend']  # 32.45
previous['conv_rate'] = previous['conversions'] / previous['clicks'] * 100  # 35.6%

# Campaign Performance Data - Current Period
campaigns_current = [
    {'name': 'SG - TOF - Search - NonBrand - Virginia', 'clicks': 347, 'cost': 2796.53, 'conv': 92.76, 'value': 44676.13, 'imp': 6136, 'status': 'Enabled'},
    {'name': 'SG - MOF - Pmax - Remarketing - Tier 1', 'clicks': 2807, 'cost': 2417.96, 'conv': 1572.40, 'value': 18636.08, 'imp': 44456, 'status': 'Enabled'},
    {'name': 'SG - BOF - Search - Brand - Virginia', 'clicks': 428, 'cost': 2244.93, 'conv': 106.87, 'value': 47340.50, 'imp': 2150, 'status': 'Enabled'},
    {'name': 'SG - TOF - Search - NonBrand - Tier 1', 'clicks': 401, 'cost': 2243.01, 'conv': 104.84, 'value': 90888.08, 'imp': 8226, 'status': 'Enabled'},
    {'name': 'SG - BOF - Search - Brand - Tier 1', 'clicks': 501, 'cost': 2230.48, 'conv': 178.48, 'value': 140837.20, 'imp': 3655, 'status': 'Enabled'},
    {'name': 'SG - BOF - Search - Brand - Tier 2', 'clicks': 300, 'cost': 2001.19, 'conv': 93.39, 'value': 90513.23, 'imp': 1188, 'status': 'Enabled'},
    {'name': 'SG - TOF - Search - Competitors - Tier 1', 'clicks': 485, 'cost': 1748.94, 'conv': 94.35, 'value': 105594.51, 'imp': 7229, 'status': 'Enabled'},
    {'name': 'SG - MOF - Pmax - Remarketing - Tier 2', 'clicks': 1339, 'cost': 1745.09, 'conv': 418.70, 'value': 61807.96, 'imp': 30536, 'status': 'Enabled'},
    {'name': 'SG - TOF - Search - NonBrand - Tier 2', 'clicks': 224, 'cost': 1504.75, 'conv': 86.20, 'value': 63777.31, 'imp': 4894, 'status': 'Enabled'},
    {'name': 'SG - TOF - Search - Competitors - Tier 2', 'clicks': 334, 'cost': 1352.51, 'conv': 74.98, 'value': 66295.14, 'imp': 5200, 'status': 'Enabled'},
    {'name': 'SG - TOF - Search - NonBrand - Military Bases', 'clicks': 48, 'cost': 957.68, 'conv': 1, 'value': 1325, 'imp': 2573, 'status': 'Enabled'},
    {'name': 'July*Draeger - Brand Manual', 'clicks': 22, 'cost': 389.86, 'conv': 5.98, 'value': 6583.36, 'imp': 200, 'status': 'Paused'},
    {'name': 'SG - MOF - Demand Gen - Virginia', 'clicks': 0, 'cost': 0.11, 'conv': 0, 'value': 0, 'imp': 12, 'status': 'Enabled'},
]

# Campaign Performance Data - Previous Period
campaigns_previous = [
    {'name': 'SG - MOF - Pmax - Remarketing - Tier 1', 'clicks': 2575, 'cost': 2443.60, 'conv': 1251.91, 'value': 36552.64, 'imp': 71397},
    {'name': 'SG - BOF - Search - Brand - Tier 2', 'clicks': 396, 'cost': 2429.33, 'conv': 121.64, 'value': 105694.13, 'imp': 1732},
    {'name': 'SG - TOF - Search - NonBrand - Tier 2', 'clicks': 434, 'cost': 2378.91, 'conv': 104.96, 'value': 85138.43, 'imp': 9732},
    {'name': 'SG - TOF - Search - NonBrand - Tier 1', 'clicks': 488, 'cost': 2319.20, 'conv': 102.50, 'value': 106075.28, 'imp': 9720},
    {'name': 'SG - MOF - Pmax - Remarketing - Tier 2', 'clicks': 3287, 'cost': 2261.54, 'conv': 1046.14, 'value': 18585.17, 'imp': 101640},
    {'name': 'SG - BOF - Search - Brand - Tier 1', 'clicks': 579, 'cost': 2183.71, 'conv': 173.88, 'value': 141603.69, 'imp': 5451},
    {'name': 'SG - BOF - Search - Brand - Virginia', 'clicks': 458, 'cost': 2007.85, 'conv': 136.35, 'value': 55856.54, 'imp': 2127},
    {'name': 'July*Draeger - Brand Manual', 'clicks': 151, 'cost': 1992.62, 'conv': 60.21, 'value': 44401.27, 'imp': 891},
    {'name': 'SG - TOF - Search - NonBrand - Virginia', 'clicks': 314, 'cost': 1699.67, 'conv': 108.40, 'value': 51064.25, 'imp': 5479},
    {'name': 'SG - TOF - Search - NonBrand - Military Bases', 'clicks': 10, 'cost': 527.97, 'conv': 1.00, 'value': 1328.62, 'imp': 234},
    {'name': 'SG - TOF - Search - Competitors - Tier 2', 'clicks': 57, 'cost': 209.14, 'conv': 11, 'value': 12005.75, 'imp': 982},
    {'name': 'SG - TOF - Search - Competitors - Tier 1', 'clicks': 44, 'cost': 200.61, 'conv': 12.33, 'value': 11924.71, 'imp': 940},
]

# ============================================================
# CHART GENERATION
# ============================================================

output_dir = '/Users/sonianunez/Documents/Claude Code'

def create_spend_comparison_chart():
    """Bar chart comparing spend by campaign type between periods."""
    categories = ['Brand\nSearch', 'NonBrand\nSearch', 'Competitor\nSearch', 'PMax\nRemarketing', 'Military\nBases', 'Other']

    # Current period by category
    curr_brand = 2244.93 + 2230.48 + 2001.19  # Brand VA + Tier 1 + Tier 2
    curr_nonbrand = 2796.53 + 2243.01 + 1504.75  # NonBrand VA + Tier 1 + Tier 2
    curr_competitor = 1748.94 + 1352.51  # Competitor Tier 1 + Tier 2
    curr_pmax = 2417.96 + 1745.09  # PMax Tier 1 + Tier 2
    curr_military = 957.68
    curr_other = 389.86 + 0.11  # Draeger + Demand Gen

    # Previous period by category
    prev_brand = 2007.85 + 2183.71 + 2429.33
    prev_nonbrand = 1699.67 + 2319.20 + 2378.91
    prev_competitor = 200.61 + 209.14
    prev_pmax = 2443.60 + 2261.54
    prev_military = 527.97
    prev_other = 1992.62

    current_vals = [curr_brand, curr_nonbrand, curr_competitor, curr_pmax, curr_military, curr_other]
    previous_vals = [prev_brand, prev_nonbrand, prev_competitor, prev_pmax, prev_military, prev_other]

    x = range(len(categories))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    bars1 = ax.bar([i - width/2 for i in x], previous_vals, width, label='Previous Period', color='#94a3b8', edgecolor='white')
    bars2 = ax.bar([i + width/2 for i in x], current_vals, width, label='Current Period', color='#3b82f6', edgecolor='white')

    ax.set_ylabel('Spend ($)', fontsize=11)
    ax.set_title('Spend by Campaign Category: Period-over-Period', fontsize=13, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9)
    ax.legend(fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    ax.grid(axis='y', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()
    path = os.path.join(output_dir, 'chart_spend_comparison.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

def create_roas_by_campaign_chart():
    """Horizontal bar chart showing ROAS by campaign."""
    campaigns_for_chart = []
    for c in campaigns_current:
        if c['cost'] > 100 and c['conv'] > 0:
            roas = c['value'] / c['cost']
            short_name = c['name'].replace('SG - ', '').replace(' - Search', '').replace(' - Pmax', '')
            campaigns_for_chart.append((short_name, roas, c['cost']))

    campaigns_for_chart.sort(key=lambda x: x[1])

    names = [c[0] for c in campaigns_for_chart]
    roas_vals = [c[1] for c in campaigns_for_chart]
    colors = ['#ef4444' if r < 10 else '#f59e0b' if r < 20 else '#22c55e' for r in roas_vals]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(names, roas_vals, color=colors, edgecolor='white')

    for bar, val in zip(bars, roas_vals):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                f'{val:.1f}x', va='center', fontsize=9)

    ax.set_xlabel('ROAS (Return on Ad Spend)', fontsize=11)
    ax.set_title('ROAS by Campaign (Current Period)', fontsize=13, fontweight='bold')
    ax.axvline(x=10, color='#ef4444', linestyle='--', alpha=0.5, label='Min Target (10x)')
    ax.legend(fontsize=9)
    ax.grid(axis='x', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()
    path = os.path.join(output_dir, 'chart_roas_by_campaign.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

def create_key_metrics_comparison_chart():
    """Multi-metric comparison chart."""
    metrics = ['Spend', 'Clicks', 'Impressions', 'Conversions', 'Conv Value']
    current_pct = [
        (current['spend'] - previous['spend']) / previous['spend'] * 100,
        (current['clicks'] - previous['clicks']) / previous['clicks'] * 100,
        (current['impressions'] - previous['impressions']) / previous['impressions'] * 100,
        (current['conversions'] - previous['conversions']) / previous['conversions'] * 100,
        (current['conv_value'] - previous['conv_value']) / previous['conv_value'] * 100,
    ]

    colors = ['#22c55e' if v > 0 else '#ef4444' for v in current_pct]
    # For metrics where decrease is bad (clicks, impressions, conversions), red if negative
    # For spend, increase is neutral/yellow
    colors[0] = '#f59e0b'  # Spend increase is neutral

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(metrics, current_pct, color=colors, edgecolor='white', width=0.6)

    for bar, val in zip(bars, current_pct):
        y_pos = bar.get_height() + (1 if val >= 0 else -3)
        ax.text(bar.get_x() + bar.get_width()/2, y_pos, f'{val:+.1f}%',
                ha='center', va='bottom' if val >= 0 else 'top', fontsize=10, fontweight='bold')

    ax.set_ylabel('% Change', fontsize=11)
    ax.set_title('Key Metrics: Period-over-Period Change', fontsize=13, fontweight='bold')
    ax.axhline(y=0, color='black', linewidth=0.5)
    ax.grid(axis='y', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()
    path = os.path.join(output_dir, 'chart_metrics_change.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

def create_funnel_spend_chart():
    """Pie chart showing spend distribution by funnel stage."""
    tof_spend = 2796.53 + 2243.01 + 1504.75 + 1748.94 + 1352.51 + 957.68  # All TOF
    mof_spend = 2417.96 + 1745.09 + 0.11  # All MOF (PMax + Demand Gen)
    bof_spend = 2244.93 + 2230.48 + 2001.19 + 389.86  # All BOF (Brand)

    labels = ['TOF (NonBrand +\nCompetitor)', 'MOF (PMax +\nDemand Gen)', 'BOF (Brand)']
    sizes = [tof_spend, mof_spend, bof_spend]
    colors = ['#3b82f6', '#f59e0b', '#22c55e']
    explode = (0.02, 0.02, 0.02)

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct=lambda pct: f'${pct/100*sum(sizes):,.0f}\n({pct:.1f}%)',
                                       shadow=False, startangle=90, textprops={'fontsize': 9})
    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')

    ax.set_title('Spend Distribution by Funnel Stage', fontsize=13, fontweight='bold')

    plt.tight_layout()
    path = os.path.join(output_dir, 'chart_funnel_spend.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

# Generate all charts
print("Generating charts...")
chart_spend = create_spend_comparison_chart()
chart_roas = create_roas_by_campaign_chart()
chart_metrics = create_key_metrics_comparison_chart()
chart_funnel = create_funnel_spend_chart()
print("Charts generated successfully.")

# ============================================================
# DOCUMENT GENERATION
# ============================================================

doc = Document()

# Page setup
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# Default font
style = doc.styles['Normal']
font = style.font
font.name = 'Lato'
font.size = Pt(11)

# Helper functions
def add_section_title(text):
    p = doc.add_paragraph()
    run = p.add_run(text.upper())
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(30, 58, 138)
    run.font.name = 'Lato'
    p.space_before = Pt(18)
    p.space_after = Pt(6)
    return p

def add_subsection_title(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(30, 64, 175)
    run.font.name = 'Lato'
    p.space_before = Pt(12)
    p.space_after = Pt(4)
    return p

def add_body(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.name = 'Lato'
    p.space_after = Pt(4)
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        run_bold = p.add_run(bold_prefix)
        run_bold.bold = True
        run_bold.font.size = Pt(11)
        run_bold.font.name = 'Lato'
        run = p.add_run(text)
    else:
        run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.name = 'Lato'
    p.space_after = Pt(2)
    return p

def add_priority_finding(priority, text):
    p = doc.add_paragraph()
    colors_map = {'HIGH': RGBColor(220, 38, 38), 'MEDIUM': RGBColor(217, 119, 6), 'LOW': RGBColor(22, 163, 74)}
    run_priority = p.add_run(f'[{priority}] ')
    run_priority.bold = True
    run_priority.font.size = Pt(11)
    run_priority.font.name = 'Lato'
    run_priority.font.color.rgb = colors_map.get(priority, RGBColor(0, 0, 0))
    run_text = p.add_run(text)
    run_text.font.size = Pt(11)
    run_text.font.name = 'Lato'
    p.space_after = Pt(4)
    return p

def pct_change(curr, prev):
    if prev == 0:
        return 'N/A'
    change = (curr - prev) / prev * 100
    return f'{change:+.1f}%'

# ============================================================
# TITLE PAGE
# ============================================================

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.space_before = Pt(120)
run = p.add_run('GOOGLE ADS COMPREHENSIVE AUDIT REPORT')
run.bold = True
run.font.size = Pt(24)
run.font.color.rgb = RGBColor(30, 58, 138)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('RoadGuard Interlock')
run.bold = True
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(55, 65, 81)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Account ID: 963-262-0331')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(107, 114, 128)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.space_before = Pt(24)
run = p.add_run('Reporting Period: January 16 - February 15, 2026')
run.font.size = Pt(12)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Comparison Period: December 16, 2025 - January 15, 2026')
run.font.size = Pt(12)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.space_before = Pt(48)
run = p.add_run('Prepared by SingleGrain')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(55, 65, 81)
run.font.name = 'Lato'

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('February 2026')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(107, 114, 128)
run.font.name = 'Lato'

doc.add_page_break()

# ============================================================
# TABLE OF CONTENTS
# ============================================================

add_section_title('TABLE OF CONTENTS')
toc_items = [
    '1. Executive Summary',
    '2. Key Performance Metrics',
    '3. Performance Visualizations',
    '4. Campaign Performance Analysis',
    '5. Search Terms & Keyword Analysis',
    '6. Systematic Audit',
    '   6.1 Budgets',
    '   6.2 Campaign Set-Up & Structure',
    '   6.3 Audiences',
    '   6.4 Ads',
    '   6.5 Conversions & Tracking',
    '   6.6 Settings',
    '   6.7 Notifications / Billing',
    '7. Priority Findings',
    '8. Strategic Recommendations',
    '9. Action Plan & Timeline',
]
for item in toc_items:
    p = doc.add_paragraph()
    run = p.add_run(item)
    run.font.size = Pt(11)
    run.font.name = 'Lato'
    p.space_after = Pt(2)

doc.add_page_break()

# ============================================================
# 1. EXECUTIVE SUMMARY
# ============================================================

add_section_title('1. EXECUTIVE SUMMARY')

add_body(
    'RoadGuard Interlock\'s Google Ads account spent $21,633 during the current reporting period '
    '(January 16 - February 15, 2026), representing a modest 4.7% increase over the prior period\'s '
    '$20,654. While total spend remained relatively stable, the account experienced a significant '
    'strategic shift in budget allocation, with competitor campaigns receiving a dramatic 658% increase '
    'in investment (from $410 to $3,101), indicating a deliberate push to capture market share from '
    'Smart Start, Intoxalock, LifeSafer, and other competitors.'
)

add_body(
    'The most notable performance change was a 44.6% decline in impressions (from 210,325 to 116,455), '
    'driven primarily by reduced PMax Remarketing reach. However, this reduction came with a substantial '
    'improvement in click-through rate, which rose from 4.18% to 6.21% (a 48.6% increase), suggesting '
    'the account is now reaching a more qualified, higher-intent audience. Conversion value increased by '
    '10.2% to $738,274, and overall ROAS improved from 32.45x to 34.13x, demonstrating stronger '
    'return efficiency despite fewer total conversions.'
)

add_body(
    'The account maintains a well-structured full-funnel approach with clear TOF (NonBrand + Competitor), '
    'MOF (PMax Remarketing), and BOF (Brand) campaigns. Brand campaigns continue to deliver exceptional '
    'ROAS, with the Brand Tier 1 campaign achieving 63.1x ROAS and the Brand Tier 2 delivering 45.2x. '
    'The newly scaled Competitor campaigns show strong early returns at 60.4x ROAS for Tier 1 and 49.0x '
    'for Tier 2, validating the strategic expansion into competitor conquesting.'
)

add_body(
    'Key areas requiring attention include the Military Bases campaign, which spent $957.68 for only '
    '1 conversion ($1,325 value), yielding the lowest ROAS at 1.4x. The Demand Gen Virginia campaign '
    'is effectively dormant with negligible spend and zero results. Additionally, the account carries '
    'significant technical debt with 80+ paused legacy campaigns that should be archived for cleanliness.'
)

doc.add_page_break()

# ============================================================
# 2. KEY PERFORMANCE METRICS
# ============================================================

add_section_title('2. KEY PERFORMANCE METRICS')

add_subsection_title('Account-Level Summary')

# Create metrics table
table = doc.add_table(rows=11, cols=4)
table.style = 'Light Shading Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['Metric', 'Current Period', 'Previous Period', 'Change']
for i, header in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = header
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(10)
            run.font.name = 'Lato'

metrics_data = [
    ('Total Spend', f'${current["spend"]:,.2f}', f'${previous["spend"]:,.2f}', pct_change(current['spend'], previous['spend'])),
    ('Total Clicks', f'{current["clicks"]:,}', f'{previous["clicks"]:,}', pct_change(current['clicks'], previous['clicks'])),
    ('Total Impressions', f'{current["impressions"]:,}', f'{previous["impressions"]:,}', pct_change(current['impressions'], previous['impressions'])),
    ('Total Conversions', f'{current["conversions"]:,.1f}', f'{previous["conversions"]:,.1f}', pct_change(current['conversions'], previous['conversions'])),
    ('Conversion Value', f'${current["conv_value"]:,.2f}', f'${previous["conv_value"]:,.2f}', pct_change(current['conv_value'], previous['conv_value'])),
    ('CTR', f'{current["ctr"]:.2f}%', f'{previous["ctr"]:.2f}%', pct_change(current['ctr'], previous['ctr'])),
    ('Avg CPC', f'${current["avg_cpc"]:.2f}', f'${previous["avg_cpc"]:.2f}', pct_change(current['avg_cpc'], previous['avg_cpc'])),
    ('CPA', f'${current["cpa"]:.2f}', f'${previous["cpa"]:.2f}', pct_change(current['cpa'], previous['cpa'])),
    ('ROAS', f'{current["roas"]:.2f}x', f'{previous["roas"]:.2f}x', pct_change(current['roas'], previous['roas'])),
    ('Conv Rate', f'{current["conv_rate"]:.1f}%', f'{previous["conv_rate"]:.1f}%', pct_change(current['conv_rate'], previous['conv_rate'])),
]

for row_idx, (metric, curr_val, prev_val, change) in enumerate(metrics_data, start=1):
    table.rows[row_idx].cells[0].text = metric
    table.rows[row_idx].cells[1].text = curr_val
    table.rows[row_idx].cells[2].text = prev_val
    table.rows[row_idx].cells[3].text = change
    for cell in table.rows[row_idx].cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(10)
                run.font.name = 'Lato'

add_body('')  # spacer

add_subsection_title('Key Takeaways')
add_bullet('Spend increased modestly by 4.7% ($978.88) while conversion value grew by 10.2% ($68,044), improving capital efficiency.', bold_prefix='Efficient Scaling: ')
add_bullet('Impressions dropped 44.6% but CTR surged 48.6%, indicating tighter targeting and higher-quality traffic.', bold_prefix='Quality over Quantity: ')
add_bullet('Overall ROAS improved from 32.45x to 34.13x, continuing the trend of strong return generation.', bold_prefix='Stronger Returns: ')
add_bullet('CPC rose 27.2% (from $2.35 to $2.99) and CPA increased 15.9% (from $6.60 to $7.65), reflecting the shift toward higher-CPC competitor campaigns.', bold_prefix='Rising Costs: ')

doc.add_page_break()

# ============================================================
# 3. PERFORMANCE VISUALIZATIONS
# ============================================================

add_section_title('3. PERFORMANCE VISUALIZATIONS')

add_subsection_title('Period-over-Period Metric Changes')
doc.add_picture(chart_metrics, width=Inches(6.0))

add_subsection_title('Spend Distribution by Campaign Category')
doc.add_picture(chart_spend, width=Inches(6.0))

doc.add_page_break()

add_subsection_title('ROAS by Campaign')
doc.add_picture(chart_roas, width=Inches(6.0))

add_subsection_title('Funnel Stage Budget Allocation')
doc.add_picture(chart_funnel, width=Inches(5.5))

doc.add_page_break()

# ============================================================
# 4. CAMPAIGN PERFORMANCE ANALYSIS
# ============================================================

add_section_title('4. CAMPAIGN PERFORMANCE ANALYSIS')

add_subsection_title('Active Campaign Performance (Current Period)')

# Campaign table
camp_table = doc.add_table(rows=len(campaigns_current) + 1, cols=7)
camp_table.style = 'Light Shading Accent 1'

camp_headers = ['Campaign', 'Spend', 'Clicks', 'Conv', 'CPA', 'ROAS', 'CTR']
for i, h in enumerate(camp_headers):
    cell = camp_table.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(8)
            run.font.name = 'Lato'

for idx, c in enumerate(campaigns_current, start=1):
    short_name = c['name'].replace('SG - ', '')
    cpa = c['cost'] / c['conv'] if c['conv'] > 0 else 0
    roas = c['value'] / c['cost'] if c['cost'] > 0 else 0
    ctr = c['clicks'] / c['imp'] * 100 if c['imp'] > 0 else 0

    camp_table.rows[idx].cells[0].text = short_name
    camp_table.rows[idx].cells[1].text = f'${c["cost"]:,.0f}'
    camp_table.rows[idx].cells[2].text = f'{c["clicks"]:,}'
    camp_table.rows[idx].cells[3].text = f'{c["conv"]:.1f}'
    camp_table.rows[idx].cells[4].text = f'${cpa:.2f}' if cpa > 0 else '-'
    camp_table.rows[idx].cells[5].text = f'{roas:.1f}x' if roas > 0 else '-'
    camp_table.rows[idx].cells[6].text = f'{ctr:.1f}%'

    for cell in camp_table.rows[idx].cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)
                run.font.name = 'Lato'

add_body('')

add_subsection_title('Campaign-Level Insights')

add_body(
    'Brand campaigns remain the account\'s highest-performing assets. The BOF - Brand - Tier 1 campaign '
    'generated $140,837 in conversion value on just $2,230 in spend (63.1x ROAS), while Brand Tier 2 '
    'delivered $90,513 at 45.2x ROAS. Brand Virginia maintained strong performance at 21.1x ROAS. These '
    'campaigns benefit from high brand recognition and intent, capturing users already familiar with '
    'RoadGuard Interlock.'
)

add_body(
    'The Competitor campaigns represent the most significant strategic shift this period. Competitor Tier 1 '
    'spend surged from $201 to $1,749 (+772%), while Tier 2 jumped from $209 to $1,353 (+547%). Despite '
    'the aggressive ramp, both campaigns delivered excellent ROAS: 60.4x for Tier 1 and 49.0x for Tier 2. '
    'Top competitor terms targeted include "smart start" (most impressions), "intoxalock," "lifesafer," '
    'and "guardian interlock." This validates the competitor conquesting strategy as a viable growth lever.'
)

add_body(
    'PMax Remarketing campaigns continue to drive high conversion volume but at lower ROAS. Tier 1 generated '
    '1,572 conversions (highest in account) but at only 7.7x ROAS, while Tier 2 produced 419 conversions '
    'at 35.4x ROAS. The Tier 1 PMax campaign\'s lower ROAS warrants investigation into asset group '
    'performance and audience signals to identify optimization opportunities.'
)

add_body(
    'The Military Bases campaign remains problematic, spending $958 for a single conversion. At $19.95 '
    'CPC and 1.87% CTR, this campaign is significantly underperforming. Either the targeting needs to be '
    'refined, the creative needs updating, or the budget should be reallocated to higher-performing campaigns.'
)

doc.add_page_break()

# ============================================================
# 5. SEARCH TERMS & KEYWORD ANALYSIS
# ============================================================

add_section_title('5. SEARCH TERMS & KEYWORD ANALYSIS')

add_subsection_title('Top Keywords by Spend (Current Period)')

add_body(
    'The top keywords by spend reveal the account\'s concentration points and several efficiency concerns. '
    'The following table highlights the ten highest-spend keywords and their performance:'
)

# Top keywords table
kw_table = doc.add_table(rows=11, cols=7)
kw_table.style = 'Light Shading Accent 1'
kw_headers = ['Keyword', 'Campaign', 'Spend', 'Clicks', 'Conv', 'CPA', 'CPC']
for i, h in enumerate(kw_headers):
    cell = kw_table.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(8)
            run.font.name = 'Lato'

top_keywords = [
    ('guardian interlock systems', 'Competitors T1', 1172.71, 320, 58.00, 20.22, 3.66),
    ('ignition interlock device cost', 'NonBrand VA', 1065.44, 153, 44.99, 23.68, 6.96),
    ('roadguard interlock', 'Brand T1', 1041.80, 271, 104.45, 9.97, 3.84),
    ('guardian interlock systems', 'Competitors T2', 900.09, 202, 55.98, 16.08, 4.46),
    ('interlock device', 'NonBrand T1', 837.18, 142, 37.50, 22.33, 5.90),
    ('interlock ignition device', 'Military Bases', 804.84, 11, 1.00, 804.84, 73.17),
    ('roadguard', 'Brand VA', 804.11, 118, 25.74, 31.24, 6.81),
    ('interlock device', 'NonBrand T2', 727.74, 107, 44.50, 16.35, 6.80),
    ('road guard interlock', 'Brand T2', 605.20, 65, 16.40, 36.91, 9.31),
    ('road guard interlock', 'Brand VA', 520.65, 118, 34.00, 15.31, 4.41),
]

for idx, (kw, camp, spend, clicks, conv, cpa, cpc) in enumerate(top_keywords, start=1):
    kw_table.rows[idx].cells[0].text = kw
    kw_table.rows[idx].cells[1].text = camp
    kw_table.rows[idx].cells[2].text = f'${spend:,.0f}'
    kw_table.rows[idx].cells[3].text = f'{clicks}'
    kw_table.rows[idx].cells[4].text = f'{conv:.1f}'
    kw_table.rows[idx].cells[5].text = f'${cpa:,.2f}'
    kw_table.rows[idx].cells[6].text = f'${cpc:.2f}'
    for cell in kw_table.rows[idx].cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)
                run.font.name = 'Lato'

add_body('')

add_body(
    'The standout anomaly is "interlock ignition device" in the Military Bases campaign, which consumed $805 '
    'at $73.17 per click for a single conversion, making it the most expensive keyword in the entire account. '
    'Meanwhile, "roadguard interlock" in Brand Tier 1 continues to be the workhorse keyword, delivering 104.5 '
    'conversions at an efficient $9.97 CPA. The two "guardian interlock systems" entries across Competitor tiers '
    'represent the scaled-up competitor conquesting strategy, combining for $2,073 in spend and 114 conversions.'
)

add_subsection_title('Keyword Waste: Zero-Conversion Keywords Over $50 Spend')

add_body(
    'Six keywords spent more than $50 each with zero conversions during the period, totaling $603.75 in wasted '
    'spend (3.6% of total). This is a 371% increase from the prior period, where only $128 was wasted on '
    'zero-conversion keywords:'
)

add_bullet('"Draeger" in July*Draeger Brand Manual -- $213.63, 7 clicks, 0 conversions (was $437 / 8 conversions prior period)', bold_prefix='')
add_bullet('"interlock device installation near me" in Military Bases -- $113.57, 2 clicks, 0 conversions', bold_prefix='')
add_bullet('"ignition interlock device" in NonBrand Virginia -- $102.78, 10 clicks, 0 conversions', bold_prefix='')
add_bullet('"ignition interlock device" in NonBrand Tier 2 -- $64.96, 6 clicks, 0 conversions', bold_prefix='')
add_bullet('"breath alcohol device" in NonBrand Tier 1 -- $55.19, 5 clicks, 0 conversions', bold_prefix='')
add_bullet('"blow and go installation near me" in NonBrand Tier 2 -- $53.62, 8 clicks, 0 conversions', bold_prefix='')

add_subsection_title('Draeger Campaign Collapse')

add_body(
    'The July*Draeger Brand Manual campaign experienced a dramatic decline that warrants investigation. '
    'Total spend fell from $1,970 to $390 (down 80.2%), while conversions plummeted from 60.2 to just 6.0 '
    '(down 90.1%). Key Draeger-related keywords saw significant volume loss: "Draeger Interlock" dropped from '
    '88 clicks / 37.7 conversions to just 25 clicks / 4 conversions, while "drager" (misspelling variant) '
    'fell from 34 clicks / 12 conversions to 5 clicks / 0 conversions. This campaign is now paused, but if '
    'it represented a meaningful brand partnership or targeting strategy, the reason for its decline should '
    'be understood before writing it off entirely.'
)

add_subsection_title('Period-over-Period Keyword Shifts')

add_body(
    'The most significant keyword-level shift was "interlock device," the account\'s highest-volume '
    'generic keyword. Across NonBrand Tier 2, spend on this term dropped 49% (from $1,427 to $728) while '
    'conversions fell 35%. In NonBrand Tier 1, spend declined 19% with conversions down 26%. Combined, this '
    'single keyword lost approximately 37 conversions period-over-period, partially offsetting gains from '
    'the Competitor campaign expansion. The decline may reflect seasonal factors, increased auction competition, '
    'or bid strategy adjustments that should be monitored.'
)

add_subsection_title('Top Converting Search Terms (Current Period)')

add_bullet('"roadguard interlock" -- 127 clicks, 76.3 conversions across Brand Tier 1 (40.3% CTR, exceptional intent)', bold_prefix='Brand Terms: ')
add_bullet('"road guard interlock" -- 59 clicks, 24.2 conversions in Brand Tier 1; 53 clicks, 15.4 conversions in Brand Tier 2', bold_prefix='')
add_bullet('"roadguard" -- 19 clicks, 5.0 conversions in Brand Tier 1; 36 clicks, 6.5 conversions in Brand Tier 2', bold_prefix='')
add_bullet('"roadguard interlock near me" -- 14 clicks, 4.0 conversions (high local intent)', bold_prefix='')

add_subsection_title('Competitor Search Term Performance')

add_bullet('"smart start" -- 168 clicks (Tier 1), 70 clicks (Tier 2), total 47.5 conversions. Highest-volume competitor term with strong conversion rates.', bold_prefix='Top Performer: ')
add_bullet('"intoxalock" -- 77 clicks (Tier 1), 62 clicks (Tier 2), total 25.5 conversions. Second-highest competitor term.', bold_prefix='Strong Runner-Up: ')
add_bullet('"lifesafer" / "lifesafer interlock" -- Moderate volume across multiple campaigns. Mixed conversion rates. "lifesafer" in NonBrand Virginia had 16 clicks, 5 conversions.', bold_prefix='Moderate Performer: ')
add_bullet('"guardian interlock" -- Lower volume (5 clicks in Tier 1, 3 clicks in Tier 2) but showing early traction.', bold_prefix='Emerging: ')

add_subsection_title('Search Term Quality Issues')

add_bullet('"smart start near me" -- Appearing in both Competitor AND NonBrand campaigns, creating internal competition. 22 clicks in NonBrand Tier 1 with only 0.5 conversions vs. 6 clicks in Competitor Tier 1 with 1 conversion.', bold_prefix='Cannibalization Risk: ')
add_bullet('"intoxalock phone number" -- Users searching for competitor customer service, unlikely to convert. 58 impressions, 1 click, 0 conversions. Add as negative keyword.', bold_prefix='Low-Intent Terms: ')
add_bullet('"smart start fort worth" / "smart start houston" / "smart start irving" -- Location-specific competitor searches consuming budget. These users may be looking for specific Smart Start locations rather than alternatives.', bold_prefix='Geographic Competitor Terms: ')
add_bullet('"breathalyzer" -- Broad, informational term appearing in NonBrand campaigns. 63 impressions, 5 clicks, 0 conversions in Tier 1. Consider as negative or separate educational campaign.', bold_prefix='Informational Queries: ')
add_bullet('"smart start cerca de mi" -- Spanish-language search appearing. 61 impressions, 9 clicks, 1 conversion. Consider whether Spanish-language ad copy would improve performance.', bold_prefix='Spanish Language Opportunity: ')

add_subsection_title('Best CPA Keywords (Current Period)')

add_body(
    'Several keywords stand out as efficiency leaders that could serve as models for expansion or '
    'increased bid investment:'
)

add_bullet('"modern ignition interlock" in NonBrand Tier 2 -- $4.89 CPA (12.7 conversions on $62 spend)', bold_prefix='')
add_bullet('"ignition interlock device" in NonBrand Tier 1 -- $5.56 CPA (14 conversions on $78 spend)', bold_prefix='')
add_bullet('"roadguard interlock" in Brand Virginia -- $5.96 CPA (32.1 conversions on $191 spend)', bold_prefix='')
add_bullet('"lifesafer ignition interlock" in Competitors Tier 2 -- $7.18 CPA (4 conversions on $29 spend)', bold_prefix='')
add_bullet('"roadguard interlock" in Brand Tier 1 -- $9.97 CPA (104.5 conversions on $1,042 spend, highest volume keyword)', bold_prefix='')

doc.add_page_break()

# ============================================================
# 6. SYSTEMATIC AUDIT
# ============================================================

add_section_title('6. SYSTEMATIC AUDIT')

# 6.1 BUDGETS
add_subsection_title('6.1 Budgets')

add_body(
    'The account is currently spending approximately $21,633 per month across all active campaigns, '
    'a 4.7% increase from the prior period. Budget allocation has shifted significantly, with competitor '
    'campaigns receiving 658% more investment while PMax remarketing spend has been trimmed slightly. '
    'Search campaigns collectively account for the majority of spend, with Brand search receiving '
    'approximately $6,477 (30%), NonBrand search receiving $6,544 (30%), Competitor search at $3,101 '
    '(14%), and PMax remarketing at $4,163 (19%). The remaining 7% covers Military Bases, Draeger Brand, '
    'and the nascent Demand Gen campaign.'
)

add_body(
    'No campaigns appear to be significantly budget-limited based on the daily spend patterns, though '
    'there are notable gaps in the data on certain days (Jan 17, Jan 24, Jan 31, Feb 7) where spend '
    'dropped to near-zero, suggesting possible campaign pauses, budget exhaustion, or system issues. '
    'These gaps should be investigated to ensure no serving interruptions are occurring. The overall '
    'daily spend averages approximately $700-$1,400 per active day, with some variability that may '
    'indicate budget pacing adjustments or competitive auction fluctuations.'
)

add_body(
    'Budget allocation largely aligns with a sound full-funnel strategy, though the Military Bases '
    'campaign at $958 (4.4% of total spend) for 1 conversion represents the most significant budget '
    'inefficiency. Reallocating this budget to the high-performing Competitor or NonBrand campaigns '
    'could yield substantially better returns. The Demand Gen Virginia campaign ($0.11 total spend) '
    'is effectively inactive and should either be properly funded or paused to avoid clutter.'
)

# 6.2 CAMPAIGN SET-UP & STRUCTURE
add_subsection_title('6.2 Campaign Set-Up & Structure')

add_body(
    'The current active campaign structure follows a clear and well-organized full-funnel framework '
    'using the "SG -" naming prefix for SingleGrain-managed campaigns. The structure employs a logical '
    'tiered geographic approach (Tier 1 for primary markets, Tier 2 for secondary markets, and Virginia '
    'as a standalone priority market) combined with funnel-stage segmentation (TOF for awareness, MOF '
    'for remarketing, BOF for brand capture). This is a strong structural foundation that enables '
    'granular budget control and performance optimization by both geography and intent level.'
)

add_body(
    'Campaign types are appropriately matched to funnel stages: Search campaigns handle TOF NonBrand '
    'and Competitor terms as well as BOF Brand capture, while Performance Max handles MOF remarketing. '
    'A newly launched Demand Gen campaign for Virginia represents a test of additional mid-funnel tactics. '
    'The account also maintains a legacy "July*Draeger - Brand Manual" campaign in paused status that '
    'appears to have been manually managed, suggesting a transition period in account management.'
)

add_body(
    'The primary structural concern is the significant number of legacy paused campaigns (80+) cluttering '
    'the account. These include old state-specific campaigns, various test campaigns, and deprecated '
    'structures that predate the current SG management framework. While paused campaigns do not affect '
    'performance, they complicate account navigation and could cause confusion during audits or handoffs. '
    'Archiving or removing these legacy campaigns would improve account hygiene.'
)

add_body(
    'The Competitor campaign structure is relatively simple, with a single ad group ("Core Terms") in '
    'each tier. As these campaigns scale, consider segmenting by competitor brand to enable more tailored '
    'ad copy and bid management. Additionally, the Military Bases campaign operates as a standalone effort '
    'targeting a niche audience, but its poor performance suggests the targeting or creative strategy needs '
    'fundamental revision.'
)

# 6.3 AUDIENCES
add_subsection_title('6.3 Audiences')

add_body(
    'Audience strategy is primarily expressed through the PMax Remarketing campaigns, which leverage '
    'Google\'s automated audience signals to reach users who have previously engaged with RoadGuard '
    'Interlock. The Tier 1 PMax campaign generated the highest conversion volume in the account (1,572 '
    'conversions), indicating strong remarketing list depth and engagement. The Tier 2 PMax campaign '
    'added another 419 conversions, demonstrating healthy remarketing performance across geographic tiers.'
)

add_body(
    'However, the PMax campaigns\' audience composition cannot be fully audited from the available data '
    'due to the black-box nature of Performance Max. It is recommended to review the audience signals '
    'configured within each PMax campaign to ensure they are optimized with first-party data lists '
    '(customer lists, website visitors, form submitters) and appropriate interest/behavior signals.'
)

add_body(
    'For Search campaigns, audience targeting relies primarily on keyword intent rather than layered '
    'audience targeting. Consider implementing observation-mode audiences on Search campaigns to gather '
    'data on audience performance segments (in-market audiences for legal services, DUI-related interests, '
    'automotive services) that could inform future bid adjustments or dedicated campaigns.'
)

add_body(
    'Geographic targeting follows the tiered approach with Tier 1 covering primary markets and Tier 2 '
    'covering secondary markets. Virginia receives dedicated campaigns across multiple funnel stages, '
    'suggesting it is a priority market. The Military Bases campaign targets a specific demographic but '
    'is not performing, suggesting the audience may be too narrow or the messaging is not resonating with '
    'military personnel who need interlock services.'
)

# 6.4 ADS
add_subsection_title('6.4 Ads')

add_body(
    'Ad performance can be partially assessed through the campaign-level metrics. Brand campaigns '
    'consistently achieve the highest CTRs in the account: Brand Tier 2 at 25.3%, Brand Virginia at '
    '19.9%, and Brand Tier 1 at 13.7%. These strong CTRs confirm that brand ad copy is relevant and '
    'compelling to users searching for RoadGuard Interlock specifically.'
)

add_body(
    'NonBrand Search campaigns show moderate CTRs ranging from 4.6% (Tier 2) to 5.7% (Virginia), which '
    'is reasonable for generic interlock-related searches in a competitive market. Competitor campaigns '
    'achieve 6.4% CTR (Tier 2) and 6.7% CTR (Tier 1), which is strong for competitor conquesting and '
    'suggests the ad copy effectively differentiates RoadGuard from competitors.'
)

add_body(
    'The Military Bases campaign\'s extremely low CTR of 1.9% indicates a significant creative or '
    'targeting mismatch. The ad copy may not be resonating with military audiences, or the keyword '
    'targeting may be too broad for this niche segment. A creative refresh with military-specific messaging '
    '(military discounts, on-base convenience, etc.) could improve engagement.'
)

add_body(
    'PMax campaigns show varying CTRs: Tier 1 at 6.3% and Tier 2 at 4.4%. Given that PMax serves across '
    'multiple placements (Search, Display, YouTube, Discover, Gmail, Maps), these blended CTRs are '
    'reasonable. However, reviewing the asset performance reports within PMax would reveal which creative '
    'assets are driving engagement and which should be replaced.'
)

# 6.5 CONVERSIONS & TRACKING
add_subsection_title('6.5 Conversions & Tracking')

add_body(
    'The account is tracking conversions with associated values, as evidenced by the conversion value '
    'data across all campaigns. The conversion values vary significantly, suggesting multiple conversion '
    'actions are tracked with different values assigned. For example, PMax Tier 1 generated 1,572 '
    'conversions worth $18,636 (approximately $11.85 per conversion), while Brand Tier 1 generated '
    '178 conversions worth $140,837 (approximately $789 per conversion). This variance suggests either '
    'different conversion actions are being attributed or data-driven attribution is distributing value '
    'differently across the funnel.'
)

add_body(
    'The high conversion volumes in PMax campaigns with relatively low per-conversion values suggest '
    'these may be tracking micro-conversions (page views, button clicks, form starts) in addition to '
    'primary conversions (completed form submissions, phone calls). It is critical to audit the conversion '
    'actions setup to ensure only meaningful business actions are included in the "Conversions" column '
    'used for bidding optimization. Over-counting conversions can cause Smart Bidding to optimize for '
    'low-value actions rather than actual leads.'
)

add_body(
    'Conversion tracking accuracy should be validated by cross-referencing Google Ads conversion data '
    'with CRM lead data. Given RoadGuard\'s service model (interlock device installation), the primary '
    'conversion events should likely be: (1) form submissions requesting installation, (2) phone calls '
    'of qualifying duration (60+ seconds), and (3) possibly online appointment bookings. Any additional '
    'tracked events should be marked as secondary conversions to prevent them from influencing bidding.'
)

# 6.6 SETTINGS
add_subsection_title('6.6 Settings')

add_body(
    'The naming convention for active SG-managed campaigns is well-standardized: "SG - [Funnel Stage] - '
    '[Campaign Type] - [Strategy] - [Geography]". This makes it easy to identify campaign purpose at a '
    'glance. However, the legacy campaigns use inconsistent naming with prefixes like "*", "**", '
    '"PRIORITY**", and "zzz_", creating confusion. All legacy campaigns should be archived.'
)

add_body(
    'The account is set to USD currency with the America/Chicago timezone, appropriate for a business '
    'serving multiple US markets. Campaign end dates are set to 2037-12-30 for active campaigns, which '
    'is standard practice for ongoing campaigns.'
)

add_body(
    'The paused "July*Draeger - Brand Manual" campaign name and its high CPCs ($17.72 avg CPC) suggest '
    'it may have been running with manual bidding. If this campaign is reactivated, it should be '
    'transitioned to automated bidding consistent with the rest of the account.'
)

# 6.7 NOTIFICATIONS / BILLING
add_subsection_title('6.7 Notifications / Billing')

add_body(
    'Billing verification should confirm that the account is owned by or properly authorized for '
    'SingleGrain management. Monthly spend of approximately $21,000-$22,000 should be verified against '
    'the client\'s approved media budget. Alert configurations should be set up for: (1) daily spend '
    'anomalies exceeding 150% of average, (2) significant CPC spikes, (3) conversion tracking disruptions, '
    'and (4) campaign disapprovals or policy violations.'
)

add_body(
    'The intermittent zero-spend days observed in the data (approximately 4 days in 31) should be '
    'investigated to determine if they represent intentional pauses, budget exhaustion, or technical '
    'issues. Setting up automated alerts for zero-spend days would help catch any unintended serving '
    'disruptions quickly.'
)

doc.add_page_break()

# ============================================================
# 7. PRIORITY FINDINGS
# ============================================================

add_section_title('7. PRIORITY FINDINGS')

add_subsection_title('HIGH PRIORITY (Immediate Action Required)')

add_priority_finding('HIGH',
    'Military Bases Campaign Hemorrhaging Budget: $957.68 spent for 1 conversion at $19.95 CPC '
    'and 1.87% CTR. ROAS of 1.4x is deeply unprofitable. Immediate options: pause campaign and '
    'reallocate budget, or fundamentally restructure with new keywords, ad copy, and tighter targeting. '
    'Estimated monthly savings if paused: ~$958/month.')

add_priority_finding('HIGH',
    'Conversion Tracking Audit Needed: Massive variance in per-conversion values ($11.85 for PMax Tier 1 '
    'vs. $789 for Brand Tier 1) suggests potential issues with conversion action setup. Over-counting '
    'conversions in PMax could be causing Smart Bidding to optimize for low-value actions. Verify that '
    'only primary conversion actions (form fills, qualified phone calls) are included in bidding columns.')

add_priority_finding('HIGH',
    'Intermittent Zero-Spend Days: Account showed near-zero spend on 4 of 31 days (Jan 17, 24, 31; Feb 7), '
    'potentially representing $2,800-$5,600 in lost serving opportunity. Investigate whether these are '
    'caused by budget exhaustion, manual pauses, or technical issues. Set up automated alerts.')

add_subsection_title('MEDIUM PRIORITY (Action Within 7-30 Days)')

add_priority_finding('MEDIUM',
    'Search Term Cannibalization: Terms like "smart start near me" are triggering ads in both Competitor '
    'and NonBrand campaigns simultaneously, leading to internal competition and inflated CPCs. Implement '
    'cross-campaign negative keywords to ensure each search term only triggers the most appropriate campaign.')

add_priority_finding('MEDIUM',
    'PMax Tier 1 Low ROAS: Despite generating the highest conversion volume (1,572), this campaign\'s '
    '7.7x ROAS is the second-lowest among active campaigns. Review audience signals, asset group '
    'performance, and placement reports. Consider tightening audience signals or reducing budget allocation '
    'in favor of higher-ROAS campaigns.')

add_priority_finding('MEDIUM',
    'Negative Keyword Gaps: Search terms like "intoxalock phone number," "smart start fort worth," and '
    '"breathalyzer" indicate opportunities to add negative keywords that filter out navigational competitor '
    'searches and broad informational queries. Estimated wasted spend on irrelevant terms: $200-400/month.')

add_priority_finding('MEDIUM',
    'Demand Gen Virginia Campaign Dormant: This campaign spent $0.11 total with 12 impressions and zero '
    'results. Either allocate meaningful budget to properly test this channel or pause it to avoid '
    'reporting noise.')

add_subsection_title('LOW PRIORITY (Strategic Improvements, 30-90 Days)')

add_priority_finding('LOW',
    'Legacy Campaign Cleanup: 80+ paused campaigns with inconsistent naming clutter the account. Archive '
    'or remove all "zzz_" prefixed campaigns and legacy state-specific campaigns to improve account hygiene '
    'and simplify navigation.')

add_priority_finding('LOW',
    'Spanish Language Opportunity: "Smart start cerca de mi" search terms show Spanish-speaking users '
    'searching for interlock services. Consider creating Spanish-language ad copy variations to improve '
    'relevance and CTR for this audience segment.')

add_priority_finding('LOW',
    'Observation-Mode Audiences: Add in-market and affinity audiences in observation mode to Search '
    'campaigns to gather performance data by audience segment. This data can inform future bid adjustments '
    'and audience-targeted campaigns.')

doc.add_page_break()

# ============================================================
# 8. STRATEGIC RECOMMENDATIONS
# ============================================================

add_section_title('8. STRATEGIC RECOMMENDATIONS')

add_subsection_title('Budget Allocation Optimization')

add_body(
    'The current budget distribution is largely effective, but several reallocations would improve overall '
    'account efficiency:'
)

add_bullet('Reallocate Military Bases budget ($958/month) to Competitor campaigns, which are delivering '
           '49-60x ROAS and have proven scalability.', bold_prefix='Immediate: ')
add_bullet('Reduce PMax Tier 1 budget by 15-20% ($360-480/month) and redirect to NonBrand Search Tier 1, '
           'which delivers 40.5x ROAS vs. PMax Tier 1\'s 7.7x.', bold_prefix='Test: ')
add_bullet('Fund Demand Gen Virginia with a minimum $500/month test budget or pause completely.', bold_prefix='Decision Required: ')

add_subsection_title('Audience Strategy Enhancement')

add_body(
    'Strengthen the remarketing funnel and expand audience targeting capabilities:'
)

add_bullet('Upload customer email lists to create Customer Match audiences for PMax campaigns.', bold_prefix='First-Party Data: ')
add_bullet('Implement CRM-based audience segmentation (installers, leads-in-progress, past customers) '
           'to create tailored messaging for each stage.', bold_prefix='Segmentation: ')
add_bullet('Add observation-mode audiences (in-market: legal services, automotive maintenance) to Search '
           'campaigns to identify high-performing audience segments.', bold_prefix='Data Collection: ')

add_subsection_title('Campaign Structure Improvements')

add_body(
    'Refine the campaign structure to capture emerging opportunities and improve management efficiency:'
)

add_bullet('Segment Competitor campaigns by individual competitor brand (Smart Start, Intoxalock, LifeSafer, '
           'Guardian) to enable tailored ad copy and granular bid management.', bold_prefix='Competitor Segmentation: ')
add_bullet('Create dedicated campaigns for high-intent local terms ("interlock installation near me," '
           '"interlock device near me") that consistently drive conversions.', bold_prefix='Local Intent Campaigns: ')
add_bullet('Archive all legacy campaigns with 0 impressions in the past 90 days.', bold_prefix='Account Cleanup: ')

add_subsection_title('Creative Strategy Development')

add_bullet('Develop Military-specific ad copy highlighting military discounts, on-base convenience, or VA benefits.', bold_prefix='Military Messaging: ')
add_bullet('Create Spanish-language ad variations for markets with significant Hispanic populations.', bold_prefix='Spanish Ads: ')
add_bullet('Test new RSA headlines and descriptions emphasizing cost comparisons vs. competitors in Competitor campaigns.', bold_prefix='Competitor Differentiation: ')
add_bullet('Refresh PMax creative assets, prioritizing video content for YouTube and Discovery placements.', bold_prefix='PMax Creative Refresh: ')

add_subsection_title('Tracking & Attribution Enhancements')

add_bullet('Audit all conversion actions and ensure only primary actions (form submissions, qualified calls) '
           'are included in the bidding column. Move secondary actions to "secondary conversions."', bold_prefix='Conversion Action Audit: ')
add_bullet('Implement offline conversion tracking to feed actual installation data back into Google Ads '
           'for improved Smart Bidding optimization.', bold_prefix='Offline Conversions: ')
add_bullet('Set up Enhanced Conversions to improve conversion measurement accuracy amid cookie deprecation.', bold_prefix='Enhanced Conversions: ')

doc.add_page_break()

# ============================================================
# 9. ACTION PLAN & TIMELINE
# ============================================================

add_section_title('9. ACTION PLAN & TIMELINE')

add_subsection_title('Week 1: Immediate Actions (February 16-22, 2026)')

add_bullet('Pause or restructure Military Bases campaign; reallocate budget to Competitor Tier 1')
add_bullet('Add negative keywords: "intoxalock phone number," "smart start fort worth," "smart start houston," "breathalyzer"')
add_bullet('Investigate zero-spend days and set up automated spend alerts')
add_bullet('Begin conversion action audit to identify potential over-counting')
add_bullet('Decision: Fund Demand Gen Virginia ($500+/month) or pause')

add_subsection_title('Week 2: Quick Optimizations (February 23 - March 1, 2026)')

add_bullet('Implement cross-campaign negative keywords to eliminate search term cannibalization')
add_bullet('Review PMax Tier 1 audience signals and asset group performance')
add_bullet('Add observation-mode audiences to all Search campaigns')
add_bullet('Complete conversion action audit and adjust primary vs. secondary classification')

add_subsection_title('Week 3-4: Structural Improvements (March 2-15, 2026)')

add_bullet('Segment Competitor campaigns by individual competitor brand')
add_bullet('Develop and launch Spanish-language ad copy variations')
add_bullet('Create dedicated local intent campaigns for "near me" searches')
add_bullet('Begin legacy campaign archival process')

add_subsection_title('Month 2: Strategic Initiatives (March 16 - April 15, 2026)')

add_bullet('Upload customer lists for Customer Match targeting')
add_bullet('Implement offline conversion tracking with CRM data')
add_bullet('Launch refreshed PMax creative assets including video')
add_bullet('Test military-specific messaging in a revised Military campaign')
add_bullet('Review and optimize bid strategies based on conversion action audit findings')

add_subsection_title('Month 3: Scaling & Refinement (April 16 - May 15, 2026)')

add_bullet('Evaluate Competitor campaign expansion to additional competitor terms')
add_bullet('Assess Demand Gen campaign performance and determine scaling potential')
add_bullet('Review observation-mode audience data and implement bid adjustments')
add_bullet('Consider expansion into new geographic markets based on performance data')
add_bullet('Comprehensive performance review and strategy refinement')

doc.add_page_break()

# ============================================================
# APPENDIX: SUCCESS METRICS
# ============================================================

add_section_title('SUCCESS METRICS')

add_body('The following KPIs should be tracked to measure the impact of recommended changes:')

add_bullet('Overall ROAS target: Maintain or exceed 34x while scaling spend')
add_bullet('Account CPA target: Reduce from $7.65 to below $7.00 within 60 days')
add_bullet('Military Bases: Either achieve 10x+ ROAS or maintain zero wasted spend (pause)')
add_bullet('Competitor campaigns: Scale to $5,000+/month while maintaining 40x+ ROAS')
add_bullet('PMax Tier 1: Improve ROAS from 7.7x to 15x+ through audience and conversion optimization')
add_bullet('Zero-spend days: Reduce to zero through proper budget management and alerts')
add_bullet('Search term waste: Reduce irrelevant spend by 50% through negative keyword management')

# ============================================================
# SAVE DOCUMENT
# ============================================================

output_path = os.path.join(output_dir, 'RoadGuard_Interlock_Google_Ads_Audit_Feb2026.docx')
doc.save(output_path)
print(f"\nAudit document saved to: {output_path}")
print("Report generation complete!")
