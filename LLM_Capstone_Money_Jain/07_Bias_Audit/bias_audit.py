"""
Bias Audit: Analysis of Approval Rates by Gender
This script analyzes approval rates by gender and computes fairness metrics.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple

def load_dataset(filepath: str = 'dataset.csv') -> pd.DataFrame:
    """Load the dataset from CSV file."""
    df = pd.read_csv(filepath)
    # Clean the data - remove empty rows
    df = df.dropna(subset=['gender', 'approved'])
    return df

def calculate_approval_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate approval rates by gender."""
    results = df.groupby('gender').agg({
        'approved': ['count', 'sum', 'mean']
    }).reset_index()
    
    results.columns = ['gender', 'total_count', 'approved_count', 'approval_rate']
    results['rejected_count'] = results['total_count'] - results['approved_count']
    results['rejection_rate'] = 1 - results['approval_rate']
    
    return results

def calculate_fairness_metrics(df: pd.DataFrame) -> Dict:
    """Calculate fairness metrics for gender-based approval."""
    metrics = {}
    
    # Calculate approval rates by gender
    approval_by_gender = df.groupby('gender')['approved'].agg(['count', 'sum', 'mean'])
    
    genders = approval_by_gender.index.tolist()
    
    if len(genders) < 2:
        print("Warning: Need at least 2 gender categories for fairness comparison")
        return metrics
    
    # Overall approval rate
    overall_approval = df['approved'].mean()
    metrics['overall_approval_rate'] = overall_approval
    
    # Approval rates by gender
    gender_rates = {}
    for gender in genders:
        gender_df = df[df['gender'] == gender]
        rate = gender_df['approved'].mean()
        count = len(gender_df)
        approved = gender_df['approved'].sum()
        gender_rates[gender] = {
            'approval_rate': rate,
            'total_count': count,
            'approved_count': approved,
            'rejected_count': count - approved
        }
    
    metrics['gender_rates'] = gender_rates
    
    # 1. Demographic Parity (Statistical Parity)
    # The difference in approval rates between groups
    if len(genders) == 2:
        rate_0 = gender_rates[genders[0]]['approval_rate']
        rate_1 = gender_rates[genders[1]]['approval_rate']
        demographic_parity_diff = abs(rate_0 - rate_1)
        demographic_parity_ratio = min(rate_0, rate_1) / max(rate_0, rate_1) if max(rate_0, rate_1) > 0 else 0
        
        metrics['demographic_parity'] = {
            'difference': demographic_parity_diff,
            'ratio': demographic_parity_ratio,
            'interpretation': 'Fair' if demographic_parity_diff < 0.05 else 'Potential bias detected'
        }
    
    # 2. Equalized Odds / Equal Opportunity
    # Approval rates should be similar across groups for similar outcomes
    # For simplicity, we'll calculate the difference in approval rates
    metrics['equalized_odds_difference'] = demographic_parity_diff if len(genders) == 2 else None
    
    # 3. Disparate Impact Ratio (80% rule)
    # The ratio of approval rates should be >= 0.8 (80% rule)
    if len(genders) == 2:
        disparate_impact_ratio = demographic_parity_ratio
        metrics['disparate_impact'] = {
            'ratio': disparate_impact_ratio,
            'passes_80_percent_rule': disparate_impact_ratio >= 0.8,
            'interpretation': 'Complies with 80% rule' if disparate_impact_ratio >= 0.8 else 'Potential disparate impact'
        }
    
    # 4. Calibration (if we had predicted probabilities)
    # This would require model predictions, so we'll note it's not applicable here
    
    return metrics

def print_analysis_report(df: pd.DataFrame, metrics: Dict):
    """Print a comprehensive analysis report."""
    print("=" * 70)
    print("BIAS AUDIT REPORT: APPROVAL RATES BY GENDER")
    print("=" * 70)
    print()
    
    # Dataset summary
    print(f"Total records: {len(df)}")
    print(f"Overall approval rate: {metrics['overall_approval_rate']:.2%}")
    print()
    
    # Approval rates by gender
    print("-" * 70)
    print("APPROVAL RATES BY GENDER")
    print("-" * 70)
    print(f"{'Gender':<15} {'Total':<10} {'Approved':<10} {'Rejected':<10} {'Approval Rate':<15}")
    print("-" * 70)
    
    for gender, data in metrics['gender_rates'].items():
        print(f"{gender:<15} {data['total_count']:<10} {data['approved_count']:<10} "
              f"{data['rejected_count']:<10} {data['approval_rate']:<15.2%}")
    
    print()
    
    # Fairness metrics
    print("-" * 70)
    print("FAIRNESS METRICS")
    print("-" * 70)
    
    if 'demographic_parity' in metrics:
        dp = metrics['demographic_parity']
        print(f"\n1. Demographic Parity (Statistical Parity)")
        print(f"   Difference in approval rates: {dp['difference']:.4f} ({dp['difference']:.2%})")
        print(f"   Ratio: {dp['ratio']:.4f}")
        print(f"   Status: {dp['interpretation']}")
        print(f"   Interpretation: Smaller differences (< 5%) indicate better fairness")
    
    if 'disparate_impact' in metrics:
        di = metrics['disparate_impact']
        print(f"\n2. Disparate Impact (80% Rule)")
        print(f"   Ratio: {di['ratio']:.4f}")
        print(f"   Passes 80% rule: {'Yes' if di['passes_80_percent_rule'] else 'No'}")
        print(f"   Status: {di['interpretation']}")
        print(f"   Interpretation: Ratio >= 0.8 indicates compliance with EEOC guidelines")
    
    if 'equalized_odds_difference' in metrics and metrics['equalized_odds_difference'] is not None:
        print(f"\n3. Equalized Odds Difference")
        print(f"   Difference: {metrics['equalized_odds_difference']:.4f} ({metrics['equalized_odds_difference']:.2%})")
        print(f"   Interpretation: Smaller differences indicate better equal opportunity")
    
    print()
    print("=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)
    
    # Generate recommendations
    recommendations = []
    
    if 'demographic_parity' in metrics:
        dp_diff = metrics['demographic_parity']['difference']
        if dp_diff > 0.1:
            recommendations.append("⚠️  Significant demographic parity gap detected (>10%). Consider investigating decision criteria.")
        elif dp_diff > 0.05:
            recommendations.append("⚠️  Moderate demographic parity gap detected (5-10%). Monitor closely.")
        else:
            recommendations.append("✅ Demographic parity is within acceptable range (<5%).")
    
    if 'disparate_impact' in metrics:
        di_ratio = metrics['disparate_impact']['ratio']
        if di_ratio < 0.8:
            recommendations.append("⚠️  Fails 80% rule - potential legal risk. Review approval criteria for potential bias.")
        else:
            recommendations.append("✅ Passes 80% rule - meets EEOC compliance standards.")
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    print()
    print("=" * 70)

def main():
    """Main function to run the bias audit."""
    try:
        # Load dataset
        print("Loading dataset...")
        df = load_dataset('dataset.csv')
        
        if len(df) == 0:
            print("Error: Dataset is empty or could not be loaded.")
            return
        
        print(f"Dataset loaded successfully. {len(df)} records found.")
        print()
        
        # Calculate approval rates
        approval_rates = calculate_approval_rates(df)
        
        # Calculate fairness metrics
        metrics = calculate_fairness_metrics(df)
        
        # Print report
        print_analysis_report(df, metrics)
        
        # Save detailed results to CSV
        approval_rates.to_csv('approval_rates_by_gender.csv', index=False)
        print("\nDetailed approval rates saved to 'approval_rates_by_gender.csv'")
        
    except FileNotFoundError:
        print("Error: dataset.csv file not found.")
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
