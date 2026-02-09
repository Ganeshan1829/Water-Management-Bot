# WATER RESOURCE MANAGEMENT BOT - QUICK START GUIDE

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install pandas openpyxl
```

### Step 2: Run the Bot
```bash
python water_management_bot.py
```

This will:
- Load simulated water data
- Calculate fair allocations
- Detect anomalies
- Generate detailed report
- Save results to JSON

### Step 3: View Results

Check these output files:
- `allocation_results.json` - Complete allocation decisions with explanations
- `allocation_state.json` - State history for audit trail
- Console output - Human-readable report

---

## 📊 Understanding the Output

### Summary Statistics
```
Total Water Requested:  1170.0 ML
Total Water Allocated:  1170.0 ML  
Total Reduction:           0.0 ML (0.0%)
```

### Allocation by Sector
Shows how water was distributed across:
- **Hospital** (Priority 5) - Critical, zero-cut protected
- **Domestic** (Priority 4) - High priority
- **Agriculture** (Priority 3) - Medium priority
- **Industry** (Priority 2) - Lower priority

### Anomaly Alerts
Flags unusual patterns like:
- Excessive demand (>150% of average) → Possible leak
- Unusually low demand (<50% of average) → Possible meter failure

### Detailed Decisions
For each zone/sector:
- **Requested** - Amount requested
- **Allocated** - Amount approved
- **Reduction** - Any cuts applied
- **Source** - Which reservoir used
- **Explanations** - WHY this decision was made
- **Flags** - Special conditions applied

---

## 🎯 Key Features Demonstrated

### ✅ Sector-Based Allocation
Water distributed by priority:
- Hospitals get highest priority (level 5)
- Domestic needs (level 4)
- Agriculture (level 3)
- Industry (level 2)

### ✅ Zero-Cut Protection
Critical zones NEVER reduced:
```
Zone: Z04 (hospital)
Requested: 120.0 ML
Allocated: 120.0 ML ✓ ZERO-CUT PROTECTED
Reduction: 0.0 ML
```

### ✅ Anomaly Detection
Automatic flagging of unusual patterns:
```
Zone: Z03 | Sector: industry | Severity: HIGH
Current demand: 310.0 ML (106.7% above average)
Possible causes: leakage, illegal tapping, infrastructure failure
```

### ✅ Explainable Decisions
Every allocation includes clear reasoning:
```
EXPLANATION:
1. Sector 'hospital' has priority level 5
2. ZERO-CUT PROTECTION applied
3. Source selected: Lake Alpha (surface, potable)
4. Full allocation approved: 120.0 ML
```

### ✅ Compliance Checking
Validates all decisions against rules:
```
✓ ALL ALLOCATIONS COMPLY WITH GOVERNANCE RULES
```

---

## 🔧 Customizing the Bot

### Change Active Policy
```python
result = bot.run_allocation_cycle(
    date_time="2026-01-01 08:00",
    policy_id="P02",  # Try different policies: P01, P02, P03...
    is_peak_hour=True
)
```

### Run Multiple Scenarios
```python
# Test different time periods
dates = ["2026-01-01 08:00", "2026-01-02 08:00", "2026-01-03 08:00"]

for date in dates:
    result = bot.run_allocation_cycle(date_time=date)
    print(f"Date {date}: Allocated {result['statistics']['total_allocated_ml']} ML")
```

### Access Individual Modules
```python
# Detect anomalies only
anomalies = bot.anomaly_detector.detect_demand_anomalies(demand_data)

# Check compliance only
compliance, violations = bot.compliance_checker.validate_all_decisions(decisions, zones)

# Get allocation history
history = bot.state_manager.get_zone_allocation_history("Z01", limit=10)
```

---

## 📝 Running Example Scenarios

The `example_scenarios.py` file includes 8 pre-built scenarios:

```bash
python example_scenarios.py
```

**Scenarios:**
1. **Normal Operations** - Sufficient water, no issues
2. **Peak Hour Shortage** - High demand, priority-based cuts
3. **Anomaly Detection** - Identifying unusual patterns
4. **Zero-Cut Protection** - Critical zone safeguards
5. **Policy Comparison** - Testing different governance rules
6. **Multi-Day Tracking** - State management over time
7. **Source Selection** - Quality-based water source choices
8. **Compliance Validation** - Rule enforcement

---

## 🎓 Understanding the Algorithm

### Weighted-Fairness Allocation

```
Step 1: Check if zone is zero-cut protected
  → If YES: Allocate full request (no reduction)
  
Step 2: Apply time-based adjustments
  → Peak hour: Reduce by policy percentage
  → Off-peak: Add bonus allocation
  
Step 3: Handle shortages
  → Calculate shortage ratio = available / total_demand
  → Apply priority weighting
  → Higher priority = less reduction
  
Step 4: Enforce sector limits
  → Agriculture capped at max % of total
  → Hospitals get minimum guarantee
  
Step 5: Select water source
  → Match quality to sector needs
  → Prefer suitable source types
  → Check availability
```

---

## 🔍 Interpreting Results

### Green Flags (Good) ✅
- `ZERO_CUT_PROTECTED` - Critical zone protected
- `OFF_PEAK_BONUS` - Extra allocation during low demand
- `Compliance: PASS` - All rules followed

### Yellow Flags (Warning) ⚠️
- `PEAK_HOUR_REDUCTION` - Allocation reduced due to high demand
- `SHORTAGE_REDUCTION` - Cut due to insufficient water
- `Anomaly: MEDIUM` - Unusual pattern detected

### Red Flags (Alert) 🚨
- `Anomaly: HIGH` - Severe deviation from normal
- `DENIED_NO_WATER` - Request rejected, no water available
- `Compliance: FAIL` - Rule violation detected

---

## 🛠️ Troubleshooting

### Issue: "No data available for specified time"
**Solution:** Check available timestamps in your data files
```python
demand = pd.read_excel('demand.xlsx')
print(demand['date_time'].unique())
```

### Issue: "Compliance violations detected"
**Solution:** Review the violations list in output
- May indicate zero-cut zone was improperly reduced
- Could be allocation exceeding limits
- Check policy parameters

### Issue: No anomalies detected when expected
**Solution:** Check anomaly thresholds
- Default: >150% or <50% of historical average
- Adjust in PolicyEngine if needed

---

## 📊 Sample Output Interpretation

```
DECISION #1
Zone: Z01 | Sector: domestic
Requested: 220.0 ML
Allocated: 209.0 ML
Reduction: 11.0 ML (5.0%)
Source: RES01 (surface)
Priority Level: 4/5

EXPLANATION:
1. Sector 'domestic' has priority level 4
2. Peak hour reduction applied: 5% = 11.0 ML
3. Selected 'Lake Alpha' (surface, potable quality)
```

**What this means:**
- Zone Z01 (residential) requested 220 ML
- Got 209 ML (95% of request)
- 11 ML reduction due to peak hour policy
- Water from Lake Alpha reservoir
- High priority (4/5) minimized reduction
- Would have been reduced more if lower priority

---

## 💡 Best Practices

1. **Always review anomaly alerts** - May indicate real infrastructure problems
2. **Check compliance status** - Ensure all decisions follow rules
3. **Monitor zero-cut zones** - Critical services must never be reduced
4. **Track state history** - Audit trail for accountability
5. **Compare policies** - Test different governance approaches
6. **Validate with multiple scenarios** - Ensure robust decisions

---

## 🎯 Next Steps

1. **Customize policies** - Edit `policies.xlsx` to test new rules
2. **Add zones** - Expand `zones.xlsx` with more regions
3. **Simulate scenarios** - Modify demand data to test edge cases
4. **Integrate with reports** - Use JSON output in dashboards
5. **Extend modules** - Add new decision rules as needed

---

## 📞 Support

For detailed information:
- See `README.md` for full architecture
- Check `water_management_bot.py` for code documentation
- Run `example_scenarios.py` for demonstrations

**Remember:** This is a DECISION-SUPPORT system only. All decisions require human oversight before implementation.

---

**Built for transparency, fairness, and accountability in water resource management.**
