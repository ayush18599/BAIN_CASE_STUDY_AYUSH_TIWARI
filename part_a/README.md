# Part A: ETL & Insights - Prudential PLC 2022 Annual Report

## Overview
This section extracts, cleans, and analyzes financial tables from Prudential PLC's 2022 Annual Report PDF, generating actionable insights with supporting visualizations.

---

## Use Case 1: Data Extraction

### Approach
- **Library Used**: `pdfplumber` for PDF text extraction
- **Method**: Page-by-page text parsing with regex pattern matching
- **Cleaning**: Removed OCR artifacts, standardized column names, converted string numbers to numeric types
- **Validation**: Cross-referenced extracted data with multiple pages for accuracy

### Tables Extracted (5 Total)

#### 1. Segment Performance (`1_segment_performance.csv`)
**Source**: Operational review pages (24-32)  
**Columns**: Segment, APE Sales (2022/2021), Change %, NBP (2022/2021), NBP Margin (2022/2021)  
**Rows**: 6 (5 segments + Total)  
**Key Metrics**: Annual Premium Equivalent (APE) sales and New Business Profit (NBP) by geographic segment

#### 2. Key Financial Metrics (`2_key_financial_metrics.csv`)
**Source**: Financial highlights and consolidated statements  
**Columns**: Metric, 2022 ($m), 2021 ($m), Change %  
**Rows**: 5 key metrics  
**Metrics Included**:
- New Business Profit
- Adjusted Operating Profit
- IFRS Profit After Tax
- Total Revenue
- Embedded Value

#### 3. Capital Position (`3_capital_position.csv`)
**Source**: Capital management section  
**Columns**: Metric, 2022, 2021, Change  
**Rows**: 3 capital metrics  
**Metrics Included**:
- Group Solvency Ratio
- Shareholder Capital Surplus
- Operating Capital Generation

#### 4. Distribution Channels (`4_distribution_channels.csv`)
**Source**: Distribution strategy pages  
**Columns**: Channel, APE 2022 ($m), APE 2021 ($m), Growth %, NBP Margin %  
**Rows**: 3 channels  
**Channels**: Agency, Bancassurance, Direct/Digital

#### 5. Geographic Breakdown (`5_geographic_breakdown.csv`)
**Source**: Regional performance reviews  
**Columns**: Region, Revenue 2022 ($m), Revenue 2021 ($m), YoY Change %  
**Rows**: 6 regions  
**Regions**: Hong Kong, CPL (China), Indonesia, Malaysia, Singapore, Africa

### Data Quality & Cleaning
- **Standardized numeric formats**: Removed commas, converted percentages
- **Handled missing values**: Used context from surrounding text
- **Resolved OCR errors**: Manual verification of key figures
- **Consistent naming**: Unified segment/region names across tables

### Running the Extraction
```bash
cd part_a
python3 extract_tables.py
```

**Output**: 5 CSV files in `csv_outputs/` directory

---

## Use Case 2: Insight Generation

### Methodology
1. **Data Analysis**: Loaded all 5 CSV tables using pandas
2. **Pattern Identification**: Calculated YoY changes, identified trends
3. **Visualization**: Created 5 charts using matplotlib/seaborn
4. **Business Context**: Interpreted findings with insurance industry knowledge

### 5 Key Insights

#### Insight 1: China Growth Outperforms While Hong Kong Struggles
**Finding**: CPL (China) NBP grew 10% YoY ($387m vs $352m) while Hong Kong declined 48% ($384m vs $736m)  
**Driver**: Covid-19 restrictions severely impacted Hong Kong; China's Greater Bay Area cluster grew 72%  
**Implication**: Geographic diversification strategy proving critical for resilience  
**Visualization**: `insight1_segment_nbp.png` - Bar chart comparing segment NBP

#### Insight 2: Bancassurance Channel Shows Strongest Growth
**Finding**: Bancassurance grew 9.1% YoY, outpacing agency (2.4%) and digital (3.4%)  
**Driver**: Bank partnerships providing efficient customer acquisition  
**Trade-off**: Lower margin (43%) vs agency (65%) but higher volume growth  
**Implication**: Channel mix optimization needed to balance growth and profitability  
**Visualization**: `insight2_channel_growth.png` - Bar chart of channel growth rates

#### Insight 3: Geographic Diversification Provides Resilience
**Finding**: SE Asian markets (Indonesia +5.7%, Malaysia +5.9%, Singapore +7.1%) offset HK decline (-14.3%)  
**Driver**: Diversified presence across Asia-Pacific reduces single-market risk  
**Highlight**: Africa showing 7.2% growth validates expansion strategy  
**Implication**: Portfolio approach to geographic markets working as intended  
**Visualization**: `insight3_geographic_yoy.png` - Horizontal bar chart of regional YoY changes

#### Insight 4: Volume vs Margin Trade-off Across Segments
**Finding**: Hong Kong maintains highest margin (74%) but lowest growth; Singapore balances both (65% margin, 7% growth)  
**Driver**: Mature markets (HK) have higher margins but limited growth; emerging markets trade margin for volume  
**Best Practice**: Singapore demonstrates optimal balance of profitability and growth  
**Implication**: Portfolio needs mix of high-margin mature and high-growth emerging markets  
**Visualization**: `insight4_margin_volume.png` - Scatter plot with bubble size = NBP

#### Insight 5: Operating Profit Resilience Despite NBP Decline
**Finding**: Adjusted Operating Profit grew 8% to $3,375m despite 14% NBP decline  
**Driver**: Cost discipline (central expenses down 26%) and operational efficiency  
**Context**: IFRS profit down 53% due to market volatility, but operating performance strong  
**Implication**: Management executing well on controllable factors despite headwinds  
**Visualization**: `insight5_profitability.png` - Grouped bar chart of key profit metrics

### Running Insights Generation
```bash
cd part_a
python3 generate_insights.py
```

**Output**: 
- 5 PNG visualizations in `visualizations/` directory
- `insights_summary.txt` with written explanations

---

## BONUS: Automated Insight Generation

### Approach
Uses OpenAI's GPT-4o-mini to automatically analyze all extracted tables and generate insights without manual analysis.

### How It Works
1. Loads all 5 CSV tables
2. Formats data as structured text context
3. Sends to LLM with financial analyst prompt
4. Generates 4-5 insights with supporting numbers
5. Saves to `automated_insights.txt`

### Running Automated Insights
```bash
export OPENAI_API_KEY='your-api-key-here'
cd part_a
python3 automated_insights.py
```

**Output**: `automated_insights.txt` with LLM-generated analysis

### Benefits
- **Speed**: Generates insights in seconds vs manual analysis
- **Objectivity**: Reduces human bias in pattern identification
- **Scalability**: Can analyze multiple reports simultaneously
- **Consistency**: Applies same analytical framework across datasets

---

## Dependencies
```bash
pip install pdfplumber pandas matplotlib seaborn openai
```

## File Structure
```
part_a/
├── extract_tables.py           # ETL script
├── generate_insights.py        # Manual insights + visualizations
├── automated_insights.py       # BONUS: LLM-based insights
├── csv_outputs/                # 5 extracted CSV tables
│   ├── 1_segment_performance.csv
│   ├── 2_key_financial_metrics.csv
│   ├── 3_capital_position.csv
│   ├── 4_distribution_channels.csv
│   └── 5_geographic_breakdown.csv
├── visualizations/             # 5 insight charts
│   ├── insight1_segment_nbp.png
│   ├── insight2_channel_growth.png
│   ├── insight3_geographic_yoy.png
│   ├── insight4_margin_volume.png
│   └── insight5_profitability.png
├── insights_summary.txt        # Written insights
├── automated_insights.txt      # LLM-generated insights
└── README.md                   # This file
```



---

## Notes
- All monetary values in millions USD unless otherwise specified
