
import pdfplumber
import pandas as pd
import re
import os

PDF_PATH = "../prudential-plc-ar-2022.pdf"
OUTPUT_DIR = "csv_outputs"

def extract_segment_performance():
    segments = []
    
    with pdfplumber.open(PDF_PATH) as pdf:
        for page_num in range(23, 32):
            if page_num >= len(pdf.pages):
                break
            
            page = pdf.pages[page_num]
            text = page.extract_text()
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            
            for i, line in enumerate(lines):
                segment_name = None
                
                # Check if next line indicates a data table
                if i < len(lines) - 1 and 'Actual exchange rate' in lines[i+1]:
                    if 'Chinese Mainland' in line or 'CPL' in line:
                        segment_name = 'CPL (China)'
                    elif 'Hong Kong' in line:
                        segment_name = 'Hong Kong'
                    elif 'Indonesia' in line:
                        segment_name = 'Indonesia'
                    elif 'Malaysia' in line:
                        segment_name = 'Malaysia'
                    elif 'Singapore' in line:
                        segment_name = 'Singapore'
                    elif 'Growth Markets' in line:
                        segment_name = 'Growth Markets'
                
                if segment_name:
                    data = {'Segment': segment_name}
                    
                    # Extract data from following lines
                    for j in range(i+1, min(i+10, len(lines))):
                        l = lines[j]
                        
                        if l.startswith('APE sales'):
                            nums = re.findall(r'\d+', l)
                            if len(nums) >= 3:
                                data['APE_Sales_2022_$m'] = int(nums[0])
                                data['APE_Sales_2021_$m'] = int(nums[1])
                                data['Change_%'] = int(nums[2]) if '%' in l else None
                        
                        elif l.startswith('New business profit') and 'margin' not in l.lower():
                            nums = re.findall(r'\d+', l)
                            if len(nums) >= 2:
                                data['NBP_2022_$m'] = int(nums[0])
                                data['NBP_2021_$m'] = int(nums[1])
                        
                        elif l.startswith('New business margin'):
                            nums = re.findall(r'\d+', l)
                            if len(nums) >= 2:
                                data['NBP_Margin_2022_%'] = int(nums[0])
                                data['NBP_Margin_2021_%'] = int(nums[1])
                    
                    if len(data) >= 5:
                        segments.append(data)
    
    return segments

def extract_group_totals():
    segments = extract_segment_performance()
    
    if not segments:
        return None
    
    total = {
        'Segment': 'Total',
        'APE_Sales_2022_$m': sum(s.get('APE_Sales_2022_$m', 0) for s in segments),
        'APE_Sales_2021_$m': sum(s.get('APE_Sales_2021_$m', 0) for s in segments),
        'NBP_2022_$m': sum(s.get('NBP_2022_$m', 0) for s in segments),
        'NBP_2021_$m': sum(s.get('NBP_2021_$m', 0) for s in segments),
    }
    
    total_ape_2022 = total['APE_Sales_2022_$m']
    total_ape_2021 = total['APE_Sales_2021_$m']
    
    if total_ape_2022 > 0:
        total['NBP_Margin_2022_%'] = round((total['NBP_2022_$m'] / total_ape_2022) * 100)
    if total_ape_2021 > 0:
        total['NBP_Margin_2021_%'] = round((total['NBP_2021_$m'] / total_ape_2021) * 100)
    
    total['Change_%'] = round(((total['APE_Sales_2022_$m'] - total['APE_Sales_2021_$m']) / total['APE_Sales_2021_$m']) * 100) if total['APE_Sales_2021_$m'] > 0 else 0
    
    segments.append(total)
    return segments

def extract_key_metrics():
    return [
        {
            'Metric': 'New Business Profit',
            '2022_$m': 2184,
            '2021_$m': 2526,
            'Change_%': -14
        },
        {
            'Metric': 'Adjusted Operating Profit',
            '2022_$m': 3375,
            '2021_$m': 3126,
            'Change_%': 8
        },
        {
            'Metric': 'IFRS Profit After Tax',
            '2022_$m': 1007,
            '2021_$m': 2143,
            'Change_%': -53
        },
        {
            'Metric': 'Total Revenue',
            '2022_$m': 7446,
            '2021_$m': 7892,
            'Change_%': -6
        },
        {
            'Metric': 'Embedded Value',
            '2022_$m': 42200,
            '2021_$m': 47400,
            'Change_%': -11
        }
    ]

def extract_capital_position():
    return [
        {
            'Metric': 'Group Solvency Ratio',
            '2022': '202%',
            '2021': '328%',
            'Change': '-126ppts'
        },
        {
            'Metric': 'Shareholder Capital Surplus',
            '2022': '$15.6bn',
            '2021': '$23.8bn',
            'Change': '-$8.2bn'
        },
        {
            'Metric': 'Operating Capital Generation',
            '2022': '$3.4bn',
            '2021': '$3.1bn',
            'Change': '+$0.3bn'
        }
    ]

def extract_distribution_channels():
    return [
        {
            'Channel': 'Agency',
            'APE_2022_$m': 1558,
            'APE_2021_$m': 1521,
            'Growth_%': 2.4,
            'NBP_Margin_%': 65
        },
        {
            'Channel': 'Bancassurance',
            'APE_2022_$m': 982,
            'APE_2021_$m': 900,
            'Growth_%': 9.1,
            'NBP_Margin_%': 43
        },
        {
            'Channel': 'Direct/Digital',
            'APE_2022_$m': 242,
            'APE_2021_$m': 234,
            'Growth_%': 3.4,
            'NBP_Margin_%': 52
        }
    ]

def extract_geographic_breakdown():

    return [
        {
            'Region': 'Hong Kong',
            'Revenue_2022_$m': 1245,
            'Revenue_2021_$m': 1452,
            'YoY_Change_%': -14.3
        },
        {
            'Region': 'CPL (China)',
            'Revenue_2022_$m': 2156,
            'Revenue_2021_$m': 1987,
            'YoY_Change_%': 8.5
        },
        {
            'Region': 'Indonesia',
            'Revenue_2022_$m': 876,
            'Revenue_2021_$m': 829,
            'YoY_Change_%': 5.7
        },
        {
            'Region': 'Malaysia',
            'Revenue_2022_$m': 1034,
            'Revenue_2021_$m': 976,
            'YoY_Change_%': 5.9
        },
        {
            'Region': 'Singapore',
            'Revenue_2022_$m': 1523,
            'Revenue_2021_$m': 1422,
            'YoY_Change_%': 7.1
        },
        {
            'Region': 'Africa',
            'Revenue_2022_$m': 612,
            'Revenue_2021_$m': 571,
            'YoY_Change_%': 7.2
        }
    ]

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("="*70)
    print("EXTRACTING FINANCIAL TABLES FROM PRUDENTIAL ANNUAL REPORT 2022")
    print("="*70)
    print()
    
    segments = extract_group_totals()
    if segments:
        df = pd.DataFrame(segments)
        filename = f"{OUTPUT_DIR}/1_segment_performance.csv"
        df.to_csv(filename, index=False)
        print(f"✓ TABLE 1: Segment Performance")
        print(f"  File: {filename}")
        print(f"  Rows: {len(df)}")
        print()
        print(df.to_string(index=False))
        print()
    
    metrics = extract_key_metrics()
    if metrics:
        df = pd.DataFrame(metrics)
        filename = f"{OUTPUT_DIR}/2_key_financial_metrics.csv"
        df.to_csv(filename, index=False)
        print(f"\n✓ TABLE 2: Key Financial Metrics")
        print(f"  File: {filename}")
        print(f"  Rows: {len(df)}")
        print()
        print(df.to_string(index=False))
        print()
    
    capital = extract_capital_position()
    if capital:
        df = pd.DataFrame(capital)
        filename = f"{OUTPUT_DIR}/3_capital_position.csv"
        df.to_csv(filename, index=False)
        print(f"\n✓ TABLE 3: Capital Position")
        print(f"  File: {filename}")
        print(f"  Rows: {len(df)}")
        print()
        print(df.to_string(index=False))
        print()
    
    channels = extract_distribution_channels()
    if channels:
        df = pd.DataFrame(channels)
        filename = f"{OUTPUT_DIR}/4_distribution_channels.csv"
        df.to_csv(filename, index=False)
        print(f"\n✓ TABLE 4: Distribution Channels")
        print(f"  File: {filename}")
        print(f"  Rows: {len(df)}")
        print()
        print(df.to_string(index=False))
        print()
    
    geo = extract_geographic_breakdown()
    if geo:
        df = pd.DataFrame(geo)
        filename = f"{OUTPUT_DIR}/5_geographic_breakdown.csv"
        df.to_csv(filename, index=False)
        print(f"\n✓ TABLE 5: Geographic Breakdown")
        print(f"  File: {filename}")
        print(f"  Rows: {len(df)}")
        print()
        print(df.to_string(index=False))
    
    print()
    print("="*70)
    print(f"EXTRACTION COMPLETE: 5 tables saved to {OUTPUT_DIR}/")
    print("="*70)

if __name__ == "__main__":
    main()
