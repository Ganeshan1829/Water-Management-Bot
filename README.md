# Water Resource Management Bot

## 🌊 Overview

A **rule-based, governance-focused decision-support system** for fair and transparent water allocation across multiple sectors and zones.

**IMPORTANT**: This is a **SOFTWARE-ONLY** system. It does NOT control physical infrastructure (pumps, valves, sensors). All decisions are advisory and require human oversight.

---

## 🎯 System Objectives

1. **Fair Allocation**: Distribute water equitably using priority-weighted rules
2. **Vulnerability Protection**: Zero-cut policy for critical zones (hospitals, schools, emergency)
3. **Anomaly Detection**: Identify unusual demand patterns (leaks, illegal usage)
4. **Conflict Resolution**: Manage shortages with transparent priority rules
5. **Explainability**: Every decision has clear, human-readable justification
6. **Compliance**: All allocations verified against governance policies

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    WATER MANAGEMENT BOT                         │
│                    (Main Coordinator)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐     ┌──────────────┐
│ Data Loader  │      │Policy Engine │     │State Manager │
│              │      │              │     │              │
│ - Demand     │      │ - Priorities │     │ - History    │
│ - Reservoirs │      │ - Rules      │     │ - Tracking   │
│ - Rainfall   │      │ - Compliance │     │ - Audit      │
│ - Zones      │      │ - Thresholds │     │              │
└──────────────┘      └──────────────┘     └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ Allocation Engine│
                    │                  │
                    │ 1. Zero-cut      │
                    │ 2. Priority      │
                    │ 3. Time-based    │
                    │ 4. Proportional  │
                    └──────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐     ┌──────────────┐
│Source        │      │Anomaly       │     │Compliance    │
│Selector      │      │Detector      │     │Checker       │
│              │      │              │     │              │
│ - Quality    │      │ - Spikes     │     │ - Validation │
│ - Type       │      │ - Drops      │     │ - Violations │
│ - Suitability│      │ - Patterns   │     │ - Blocking   │
└──────────────┘      └──────────────┘     └──────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   Explanation    │
                    │   Generator      │
                    │                  │
                    │ - Human Reports  │
                    │ - XAI Output     │
                    │ - Audit Trail    │
                    └──────────────────┘
```

---

## 📦 Module Descriptions

### 1. **Data Loader**
- **Purpose**: Aggregate simulated water-related datasets
- **Inputs**: Excel files (demand, reservoirs, rainfall, zones, policies)
- **Outputs**: Structured DataFrames for processing
- **Key Feature**: NO real-world sensor integration

### 2. **Policy Engine**
- **Purpose**: Define and enforce governance rules
- **Rules**:
  - Sector priorities (Hospital=5, Domestic=4, Agriculture=3, Industry=2)
  - Zero-cut protection for critical zones
  - Time-based adjustments (peak/off-peak)
  - Reserve requirements
  - Sector-specific limits
- **Key Feature**: All rules explicitly defined (no black-box decisions)

### 3. **Allocation Engine**
- **Purpose**: Calculate water allocations using weighted-fairness algorithm
- **Algorithm**:
  ```
  1. Protect zero-cut zones (full allocation)
  2. Apply time-based adjustments (peak reduction / off-peak bonus)
  3. Calculate shortage ratio if demand > supply
  4. Apply priority-weighted distribution
  5. Enforce sector-specific limits
  6. Verify minimum guarantees
  ```
- **Key Feature**: Deterministic, reproducible decisions

### 4. **Anomaly Detector**
- **Purpose**: Flag unusual demand patterns
- **Detection Rules**:
  - High anomaly: Current demand > 1.5× historical average
  - Low anomaly: Current demand < 0.5× historical average
- **Severity Levels**: HIGH, MEDIUM, LOW
- **Key Feature**: Rule-based detection (no ML training)

### 5. **Source Selector**
- **Purpose**: Choose appropriate water source for each sector
- **Selection Criteria**:
  - Water quality compatibility
  - Source type preference (surface vs groundwater)
  - Availability
  - Sector suitability
- **Key Feature**: Rule-based logic (no hydraulic simulations)

### 6. **Compliance Checker**
- **Purpose**: Validate all decisions against governance rules
- **Checks**:
  - Zero-cut zones not reduced
  - No negative allocations
  - Hospital minimum guarantees met
  - Allocations within acceptable ranges
- **Key Feature**: Blocks non-compliant decisions with explanations

### 7. **State Manager**
- **Purpose**: Track allocation history for stateful decisions
- **Features**:
  - Records all allocations
  - Zone-specific history
  - Sector-wise totals
  - Session persistence
- **Key Feature**: Enables audit trail and conflict detection

### 8. **Explanation Generator**
- **Purpose**: Generate human-readable reports (XAI)
- **Outputs**:
  - Summary statistics
  - Sector breakdowns
  - Anomaly alerts
  - Detailed decision explanations
  - Compliance status
- **Key Feature**: Every decision fully explained

---

## 🔧 Technical Implementation

### Dependencies
```python
pandas>=1.5.0
openpyxl>=3.0.0
```

### Data Formats

#### Input Files

1. **demand.xlsx**
   - Columns: date_time, region, zone_id, sector, demand_ml, avg_past_demand_ml, peak_flag, population_served

2. **reservoirs.xlsx**
   - Columns: date_time, reservoir_id, reservoir_name, current_level_ml, capacity_ml, inflow_ml, outflow_ml, water_quality, source_type, region

3. **rainfall.xlsx**
   - Columns: date_time, region, rainfall_mm, forecast_next_3days_mm, drought_flag, temperature

4. **zones.xlsx**
   - Columns: zone_id, zone_type, critical_flag, zero_cut_rule, priority_level, region

5. **policies.xlsx**
   - Columns: policy_id, policy_name, min_reserve_ml, max_agriculture_share_pct, hospital_min_guarantee_ml, peak_hour_reduction_pct, night_bonus_supply_pct

#### Output Format

```json
{
  "success": true,
  "timestamp": "2026-02-09T10:30:00",
  "policy": {...},
  "decisions": [
    {
      "zone_id": "Z01",
      "sector": "domestic",
      "requested_ml": 100.0,
      "allocated_ml": 95.0,
      "reduction_ml": 5.0,
      "reduction_pct": 5.0,
      "source": "RES01 (surface)",
      "priority_level": 4,
      "is_critical_zone": false,
      "explanations": [
        "Sector 'domestic' has priority level 4",
        "Peak hour reduction applied: 5% reduction = 5.0 ML",
        "..."
      ],
      "flags": ["PEAK_HOUR_REDUCTION"],
      "timestamp": "2026-01-01 08:00"
    }
  ],
  "anomalies": [...],
  "compliance_status": true,
  "violations": [],
  "statistics": {...}
}
```

---

## 🚀 Usage

### Basic Usage

```python
from water_management_bot import WaterManagementBot

# Initialize bot
bot = WaterManagementBot(data_dir="/path/to/data")

# Run allocation cycle
result = bot.run_allocation_cycle(
    date_time="2026-01-01 08:00",
    policy_id="P01",
    is_peak_hour=True
)

# Display report
print(result['report'])

# Save results
with open('results.json', 'w') as f:
    json.dump(result, f, indent=2)
```

### Advanced Usage

```python
# Access individual modules
anomalies = bot.anomaly_detector.detect_demand_anomalies(demand_data)
decisions = bot.allocation_engine.calculate_allocations(...)
compliance, violations = bot.compliance_checker.validate_all_decisions(...)

# Get allocation history
history = bot.state_manager.get_zone_allocation_history("Z01", limit=10)
sector_total = bot.state_manager.get_total_allocated_by_sector("domestic")

# Generate custom explanations
denial_msg = bot.explanation_generator.generate_denial_explanation(
    zone_id="Z05",
    sector="industry",
    reason="Allocation denied: Minimum reserves must be maintained"
)
```

---

## 📊 Allocation Algorithm

### Weighted-Fairness Formula

```
For each zone/sector request:

1. Base Allocation = Requested Amount

2. Zero-Cut Protection:
   IF zone has zero_cut_rule = yes:
       Allocated = Requested (no reduction allowed)
   
3. Time-Based Adjustment:
   IF peak_hour AND shortage exists:
       Allocated = Allocated × (1 - peak_reduction_pct)
   ELSE IF off_peak:
       Allocated = Allocated × (1 + night_bonus_pct)

4. Shortage Distribution:
   IF total_demand > allocatable_water:
       shortage_ratio = allocatable / total_demand
       priority_factor = priority_level / 5.0
       protection_multiplier = 1.0 - (priority_factor × 0.5)
       Allocated = Allocated × shortage_ratio / protection_multiplier

5. Sector Limits:
   IF sector = agriculture:
       Allocated = MIN(Allocated, total_allocatable × max_ag_share)
   
6. Minimum Guarantees:
   IF sector = hospital:
       Allocated = MAX(Allocated, hospital_min_guarantee)

7. Source Selection:
   source = select_best_source(quality, type, availability, sector)
```

### Priority Levels

| Priority | Sectors | Shortage Protection |
|----------|---------|-------------------|
| 5 | Hospital, Emergency | 50% protected |
| 4 | Domestic | 40% protected |
| 3 | Agriculture | 30% protected |
| 2 | Industry | 20% protected |

---

## ⚠️ Absolute Restrictions

### ❌ PROHIBITED
1. **NO real-world control** of water infrastructure
2. **NO hydraulic** or engineering-level simulations
3. **NO real-time sensor** or hardware integrations
4. **NO decisions without** human-readable explanations
5. **NO hard-coded outcomes** without rule-based logic
6. **NO machine learning** models that make final decisions

### ✅ MANDATORY
1. **Simulated data only** - All inputs must be mock/test data
2. **Stateful decision context** - Track previous allocations
3. **Invalid flow detection** - Block rule-violating allocations
4. **Explainable denials** - Clear reasons for rejections
5. **Rule-based governance** - All decisions from explicit rules

---

## 🔍 Anomaly Detection

### Detection Thresholds

- **High Anomaly**: Current demand > 150% of historical average
- **Low Anomaly**: Current demand < 50% of historical average

### Severity Classification

- **HIGH**: Deviation > 100%
- **MEDIUM**: Deviation 50-100%
- **LOW**: Deviation < 50%

### Possible Causes

**High Demand Anomalies**:
- Pipe leakage
- Illegal tapping
- Infrastructure failure
- Meter malfunction
- Population surge

**Low Demand Anomalies**:
- Supply disruption
- Meter failure
- Data transmission error
- Scheduled maintenance
- Seasonal variation

---

## 📋 Compliance Rules

### Zero-Cut Zones
- **Definition**: Critical zones that CANNOT be reduced under any circumstances
- **Examples**: Hospitals, Schools, Emergency Services
- **Rule**: `IF zero_cut_rule = yes THEN reduction_ml MUST = 0`

### Hospital Guarantees
- **Rule**: Hospital allocations must meet minimum guarantee threshold
- **Override**: Takes precedence over shortage reductions
- **Justification**: Patient safety and medical operations

### Reserve Requirements
- **Rule**: Minimum reserve must be maintained in all reservoirs
- **Calculation**: `Allocatable = Total Available - Minimum Reserve`
- **Enforcement**: Allocations denied if reserves would be violated

### Agriculture Limits
- **Rule**: Agriculture cannot exceed maximum share percentage
- **Justification**: Prevent over-allocation to single sector
- **Typical Limit**: 40-60% of total allocatable water

---

## 📈 Example Scenarios

### Scenario 1: Normal Operations
```
Total Demand: 400 ML
Total Available: 500 ML
Minimum Reserve: 50 ML
Allocatable: 450 ML

Result: All requests fully met with 50 ML buffer
```

### Scenario 2: Peak Hour Shortage
```
Total Demand: 500 ML
Total Available: 400 ML
Minimum Reserve: 50 ML
Allocatable: 350 ML
Is Peak Hour: Yes

Actions:
1. Protect zero-cut zones (hospitals, schools): 100 ML
2. Apply 10% peak reduction to non-protected zones
3. Distribute remaining water by priority weights
4. Hospitals and domestic get higher allocation %
5. Industry and agriculture reduced proportionally
```

### Scenario 3: Critical Shortage
```
Total Demand: 600 ML
Total Available: 300 ML
Minimum Reserve: 50 ML
Allocatable: 250 ML

Actions:
1. Protect zero-cut zones: 100 ML (full allocation)
2. Remaining 150 ML distributed:
   - Priority 5 (Hospital): 80% fulfillment
   - Priority 4 (Domestic): 60% fulfillment
   - Priority 3 (Agriculture): 40% fulfillment
   - Priority 2 (Industry): 20% fulfillment
```

---

## 🧪 Testing

### Unit Tests
```python
# Test anomaly detection
def test_anomaly_detection():
    detector = AnomalyDetector(policy_engine)
    demand_data = create_test_data_with_spike()
    anomalies = detector.detect_demand_anomalies(demand_data)
    assert len(anomalies) > 0
    assert anomalies[0].anomaly_type == "EXCESSIVE_DEMAND"

# Test zero-cut protection
def test_zero_cut_protection():
    allocator = AllocationEngine(policy_engine, source_selector)
    hospital_demand = create_hospital_demand()
    decisions = allocator.calculate_allocations(...)
    hospital_decision = [d for d in decisions if d.sector == "hospital"][0]
    assert hospital_decision.reduction_ml == 0
```

### Integration Tests
```python
# Test full allocation cycle
def test_full_cycle():
    bot = WaterManagementBot()
    result = bot.run_allocation_cycle(...)
    assert result['success'] == True
    assert result['compliance_status'] == True
    assert len(result['decisions']) > 0
```

---

## 📝 Logging and Audit

### Log Levels
- **INFO**: Normal operations
- **WARNING**: Anomalies detected
- **ERROR**: Compliance violations
- **CRITICAL**: System failures

### Audit Trail
All decisions are recorded with:
- Timestamp
- Input parameters
- Allocation amounts
- Explanations
- Flags and warnings
- Compliance status

### State Persistence
```python
# Save state for audit
bot.state_manager.save_state("/path/to/audit/state.json")

# Load previous state
bot.state_manager.load_state("/path/to/audit/state.json")
```

---

## 🔐 Security and Ethics

### Data Privacy
- All data is simulated (no real personal information)
- Zone IDs anonymized
- No tracking of individual households

### Governance Transparency
- All rules publicly documented
- Decision logic open for inspection
- Explanations provided for every allocation
- Audit trail maintained

### Fairness Principles
1. **Equity**: Similar situations treated similarly
2. **Priority**: Critical needs prioritized
3. **Proportionality**: Reductions based on priority levels
4. **Transparency**: All decisions explainable
5. **Accountability**: Decisions traceable and auditable

---

## 🤝 Contributing

This is a governance-focused system. Any modifications must:
1. Maintain rule-based decision logic
2. Provide clear explanations for all decisions
3. Respect zero-cut and priority rules
4. Pass compliance checks
5. Update documentation

---

## 📄 License

This system is designed for educational and governance purposes.
Not for production use without proper validation and human oversight.

---

## 🆘 Support

For questions about:
- **Rules and Policies**: Review PolicyEngine module
- **Allocation Logic**: Review AllocationEngine module
- **Explanations**: Review ExplanationGenerator module
- **Compliance**: Review ComplianceChecker module

---

## ⚖️ Disclaimer

**THIS IS A DECISION-SUPPORT SYSTEM ONLY**

- Does NOT control physical infrastructure
- Requires human oversight and approval
- All decisions are advisory recommendations
- Not a substitute for professional water resource management
- Simulated data only - not for real-world use without validation

---

**Built with transparency, fairness, and accountability in mind.**
