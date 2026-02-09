"""
WATER MANAGEMENT BOT - EXAMPLE USAGE SCENARIOS
===============================================

This script demonstrates various usage scenarios of the Water Management Bot.
"""

import sys
sys.path.append('/home/claude')

from water_management_bot import WaterManagementBot
import json


def scenario_1_normal_operations():
    """
    Scenario 1: Normal Operations
    - Sufficient water available
    - No major anomalies
    - All requests can be fulfilled
    """
    print("\n" + "="*80)
    print("SCENARIO 1: NORMAL OPERATIONS")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-07 08:00",  # Non-drought day
        policy_id="P01",
        is_peak_hour=False  # Off-peak for bonus
    )
    
    # Display key statistics
    print("\n📊 KEY STATISTICS:")
    print(f"  Total Requested: {result['statistics']['total_requested_ml']:.1f} ML")
    print(f"  Total Allocated: {result['statistics']['total_allocated_ml']:.1f} ML")
    print(f"  Total Reduced: {result['statistics']['total_reduced_ml']:.1f} ML")
    print(f"  Anomalies: {result['statistics']['anomalies_detected']}")
    print(f"  Compliance: {'✓ PASS' if result['compliance_status'] else '✗ FAIL'}")
    
    return result


def scenario_2_peak_hour_shortage():
    """
    Scenario 2: Peak Hour with Water Shortage
    - High demand during peak hours
    - Limited water availability
    - Requires priority-based reduction
    """
    print("\n" + "="*80)
    print("SCENARIO 2: PEAK HOUR SHORTAGE")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",  # Drought day, peak hour
        policy_id="P02",  # Policy with higher peak reduction
        is_peak_hour=True
    )
    
    # Analyze reductions by sector
    print("\n📉 REDUCTION ANALYSIS BY SECTOR:")
    sectors = {}
    for decision in result['decisions']:
        sector = decision['sector']
        if sector not in sectors:
            sectors[sector] = {
                'total_requested': 0,
                'total_allocated': 0,
                'total_reduced': 0,
                'count': 0
            }
        sectors[sector]['total_requested'] += decision['requested_ml']
        sectors[sector]['total_allocated'] += decision['allocated_ml']
        sectors[sector]['total_reduced'] += decision['reduction_ml']
        sectors[sector]['count'] += 1
    
    for sector, data in sorted(sectors.items()):
        reduction_pct = (data['total_reduced'] / data['total_requested'] * 100) if data['total_requested'] > 0 else 0
        print(f"  {sector.upper():<12} Reduced: {reduction_pct:>5.1f}%  "
              f"({data['total_reduced']:.1f} ML from {data['total_requested']:.1f} ML)")
    
    return result


def scenario_3_anomaly_detection():
    """
    Scenario 3: Anomaly Detection
    - Unusual demand patterns
    - Potential leaks or illegal usage
    """
    print("\n" + "="*80)
    print("SCENARIO 3: ANOMALY DETECTION")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",
        policy_id="P01",
        is_peak_hour=True
    )
    
    # Display anomalies
    print(f"\n🚨 DETECTED ANOMALIES: {len(result['anomalies'])}")
    for i, anomaly in enumerate(result['anomalies'], 1):
        print(f"\n  Anomaly #{i}")
        print(f"    Zone: {anomaly['zone_id']}")
        print(f"    Sector: {anomaly['sector']}")
        print(f"    Type: {anomaly['anomaly_type']}")
        print(f"    Severity: {anomaly['severity']}")
        print(f"    Current: {anomaly['current_demand']:.1f} ML")
        print(f"    Historical Avg: {anomaly['historical_avg']:.1f} ML")
        print(f"    Deviation: {anomaly['deviation_pct']:.1f}%")
        print(f"    Explanation: {anomaly['explanation'][:100]}...")
    
    return result


def scenario_4_zero_cut_protection():
    """
    Scenario 4: Zero-Cut Zone Protection
    - Critical zones (hospitals, schools) protected
    - Even during severe shortage
    """
    print("\n" + "="*80)
    print("SCENARIO 4: ZERO-CUT ZONE PROTECTION")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",
        policy_id="P03",  # Severe shortage policy
        is_peak_hour=True
    )
    
    # Check zero-cut zones
    print("\n🛡️  ZERO-CUT ZONE VERIFICATION:")
    zero_cut_zones = [d for d in result['decisions'] if 'ZERO_CUT_PROTECTED' in d['flags']]
    
    for decision in zero_cut_zones:
        status = "✓ PROTECTED" if decision['reduction_ml'] == 0 else "✗ VIOLATION"
        print(f"  Zone {decision['zone_id']} ({decision['sector']}): {status}")
        print(f"    Requested: {decision['requested_ml']:.1f} ML")
        print(f"    Allocated: {decision['allocated_ml']:.1f} ML")
        print(f"    Reduction: {decision['reduction_ml']:.1f} ML")
    
    return result


def scenario_5_policy_comparison():
    """
    Scenario 5: Compare Different Policies
    - Run same scenario with different policies
    - Analyze impact of policy parameters
    """
    print("\n" + "="*80)
    print("SCENARIO 5: POLICY COMPARISON")
    print("="*80)
    
    bot = WaterManagementBot()
    
    policies_to_test = ["P01", "P02", "P03"]
    results = {}
    
    for policy_id in policies_to_test:
        print(f"\n  Testing Policy {policy_id}...")
        result = bot.run_allocation_cycle(
            date_time="2026-01-01 08:00",
            policy_id=policy_id,
            is_peak_hour=True
        )
        results[policy_id] = result
    
    # Compare results
    print("\n📊 POLICY COMPARISON:")
    print(f"{'Policy':<10} {'Total Allocated':<18} {'Total Reduced':<18} {'Anomalies':<12}")
    print("-" * 70)
    
    for policy_id, result in results.items():
        print(f"{policy_id:<10} "
              f"{result['statistics']['total_allocated_ml']:>12.1f} ML    "
              f"{result['statistics']['total_reduced_ml']:>12.1f} ML    "
              f"{result['statistics']['anomalies_detected']:>8}")
    
    return results


def scenario_6_multi_day_tracking():
    """
    Scenario 6: Multi-Day Allocation Tracking
    - Track allocations across multiple days
    - Demonstrate state management
    """
    print("\n" + "="*80)
    print("SCENARIO 6: MULTI-DAY ALLOCATION TRACKING")
    print("="*80)
    
    bot = WaterManagementBot()
    
    dates = [
        "2026-01-01 08:00",
        "2026-01-02 08:00",
        "2026-01-03 08:00"
    ]
    
    daily_totals = []
    
    for date in dates:
        print(f"\n  Processing {date}...")
        result = bot.run_allocation_cycle(
            date_time=date,
            policy_id="P01",
            is_peak_hour=True
        )
        daily_totals.append({
            'date': date,
            'allocated': result['statistics']['total_allocated_ml'],
            'reduced': result['statistics']['total_reduced_ml'],
            'anomalies': result['statistics']['anomalies_detected']
        })
    
    # Display trend
    print("\n📈 ALLOCATION TREND:")
    print(f"{'Date':<20} {'Allocated':<15} {'Reduced':<15} {'Anomalies':<12}")
    print("-" * 70)
    
    for day in daily_totals:
        print(f"{day['date']:<20} {day['allocated']:>10.1f} ML   "
              f"{day['reduced']:>10.1f} ML   {day['anomalies']:>8}")
    
    # Check state history
    print(f"\n📚 Total decisions in history: {len(bot.state_manager.allocation_history)}")
    
    return daily_totals


def scenario_7_source_selection_analysis():
    """
    Scenario 7: Water Source Selection Analysis
    - Analyze which sources are selected for different sectors
    - Verify quality-based selection
    """
    print("\n" + "="*80)
    print("SCENARIO 7: SOURCE SELECTION ANALYSIS")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",
        policy_id="P01",
        is_peak_hour=False
    )
    
    # Analyze source selection by sector
    print("\n💧 SOURCE SELECTION BY SECTOR:")
    source_analysis = {}
    
    for decision in result['decisions']:
        sector = decision['sector']
        source = decision['source']
        
        if sector not in source_analysis:
            source_analysis[sector] = {}
        
        if source not in source_analysis[sector]:
            source_analysis[sector][source] = 0
        
        source_analysis[sector][source] += 1
    
    for sector, sources in sorted(source_analysis.items()):
        print(f"\n  {sector.upper()}:")
        for source, count in sources.items():
            print(f"    {source}: {count} allocations")
    
    return result


def scenario_8_compliance_violations():
    """
    Scenario 8: Compliance Checking
    - Demonstrate compliance validation
    - Show how violations are detected
    """
    print("\n" + "="*80)
    print("SCENARIO 8: COMPLIANCE VALIDATION")
    print("="*80)
    
    bot = WaterManagementBot()
    
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",
        policy_id="P01",
        is_peak_hour=True
    )
    
    print(f"\n✅ COMPLIANCE STATUS: {result['compliance_status']}")
    
    if result['violations']:
        print(f"\n❌ VIOLATIONS DETECTED: {len(result['violations'])}")
        for i, violation in enumerate(result['violations'], 1):
            print(f"  {i}. {violation}")
    else:
        print("\n✓ No compliance violations detected")
        print("  All allocations comply with governance rules")
    
    return result


def generate_all_scenarios_report():
    """
    Generate comprehensive report for all scenarios
    """
    print("\n" + "="*80)
    print("GENERATING COMPREHENSIVE SCENARIO REPORT")
    print("="*80)
    
    all_results = {
        'scenario_1': scenario_1_normal_operations(),
        'scenario_2': scenario_2_peak_hour_shortage(),
        'scenario_3': scenario_3_anomaly_detection(),
        'scenario_4': scenario_4_zero_cut_protection(),
        'scenario_5': scenario_5_policy_comparison(),
        'scenario_6': scenario_6_multi_day_tracking(),
        'scenario_7': scenario_7_source_selection_analysis(),
        'scenario_8': scenario_8_compliance_violations()
    }
    
    # Save comprehensive report
    output_file = "/home/claude/scenario_reports.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print(f"\n✓ Comprehensive scenario report saved to: {output_file}")
    
    return all_results


if __name__ == "__main__":
    # Run all scenarios
    print("\n" + "="*80)
    print("WATER MANAGEMENT BOT - SCENARIO TESTING")
    print("="*80)
    print("\nThis will run 8 different scenarios to demonstrate system capabilities.")
    print("Each scenario tests specific features and decision-making logic.\n")
    
    input("Press Enter to begin scenario testing...")
    
    # Run scenarios individually
    scenario_1_normal_operations()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_2_peak_hour_shortage()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_3_anomaly_detection()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_4_zero_cut_protection()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_5_policy_comparison()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_6_multi_day_tracking()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_7_source_selection_analysis()
    input("\nPress Enter to continue to next scenario...")
    
    scenario_8_compliance_violations()
    
    print("\n" + "="*80)
    print("ALL SCENARIOS COMPLETED")
    print("="*80)
