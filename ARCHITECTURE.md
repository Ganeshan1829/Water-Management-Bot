# WATER RESOURCE MANAGEMENT BOT - SYSTEM ARCHITECTURE

## 🏛️ High-Level Architecture

```
┌────────────────────────────────────────────────────────────────────────────┐
│                                                                            │
│                        WATER MANAGEMENT BOT SYSTEM                         │
│                     (Governance-Focused Decision Support)                  │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │
                    ┌─────────────────┴─────────────────┐
                    │                                   │
                    ▼                                   ▼
        ┌───────────────────────┐         ┌───────────────────────┐
        │   DATA AGGREGATION    │         │   GOVERNANCE LAYER    │
        │       LAYER           │         │                       │
        ├───────────────────────┤         ├───────────────────────┤
        │ • Demand Data         │         │ • Policy Engine       │
        │ • Reservoir Levels    │         │ • Priority Rules      │
        │ • Rainfall Forecast   │         │ • Compliance Rules    │
        │ • Zone Information    │         │ • Time-based Rules    │
        │ • Policy Definitions  │         │ • Sector Limits       │
        └───────────┬───────────┘         └──────────┬────────────┘
                    │                                │
                    └────────────┬───────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │  DECISION PROCESSING   │
                    │        ENGINE          │
                    ├────────────────────────┤
                    │ • Anomaly Detection    │
                    │ • Source Selection     │
                    │ • Allocation Calc      │
                    │ • Conflict Resolution  │
                    └────────────┬───────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
        ┌───────────────────┐     ┌──────────────────────┐
        │ COMPLIANCE CHECK  │     │   STATE MANAGEMENT   │
        ├───────────────────┤     ├──────────────────────┤
        │ • Rule Validation │     │ • History Tracking   │
        │ • Violation Block │     │ • Audit Trail        │
        │ • Safety Checks   │     │ • Session State      │
        └─────────┬─────────┘     └──────────┬───────────┘
                  │                          │
                  └──────────┬───────────────┘
                             │
                             ▼
                ┌────────────────────────┐
                │  EXPLANATION GENERATOR │
                │        (XAI)           │
                ├────────────────────────┤
                │ • Human Reports        │
                │ • Decision Rationale   │
                │ • Transparency Docs    │
                └────────────────────────┘
```

---

## 🔧 Module-Level Architecture

### 1. DATA LOADER MODULE
```
Input: Excel/CSV Files
│
├─ demand.xlsx ────────┐
├─ reservoirs.xlsx ────┤
├─ rainfall.xlsx ──────┼──→ Data Validation
├─ zones.xlsx ─────────┤      │
└─ policies.xlsx ──────┘      │
                              ▼
                        Structured DataFrames
                              │
                              ▼
                        Ready for Processing
```

**Responsibilities:**
- Load mock datasets
- Validate data formats
- Filter by timestamp
- Aggregate related data

**Key Methods:**
- `load_all_data()` - Load all datasets
- `get_current_demand(date_time)` - Get demand for specific time
- `get_reservoir_status(date_time)` - Get reservoir levels
- `get_zone_info(zone_id)` - Get zone details

---

### 2. POLICY ENGINE MODULE
```
Policy Definition
      │
      ├─ Sector Priorities ──→ Hospital: 5, Domestic: 4, Ag: 3, Industry: 2
      ├─ Zero-Cut Rules ─────→ Hospitals, Schools, Emergency: No reduction
      ├─ Time-based Rules ───→ Peak reduction, Off-peak bonus
      ├─ Reserve Rules ──────→ Minimum water must be maintained
      └─ Sector Limits ──────→ Agriculture max %, Hospital min guarantee
                │
                ▼
          Policy Enforcement
```

**Responsibilities:**
- Define governance rules
- Enforce policy compliance
- Provide rule parameters
- Validate decisions

**Key Rules:**
```python
SECTOR_PRIORITIES = {
    'hospital': 5,    # Highest
    'domestic': 4,    # High
    'agriculture': 3, # Medium
    'industry': 2     # Lower
}

ANOMALY_THRESHOLD_HIGH = 1.5  # 150% of average
ANOMALY_THRESHOLD_LOW = 0.5   # 50% of average
```

---

### 3. ALLOCATION ENGINE MODULE
```
Input: Demand Requests + Reservoir Status + Zones Info
                    │
                    ▼
        ┌───────────────────────┐
        │  STEP 1: Zero-Cut     │
        │  Protection Check     │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  STEP 2: Time-Based   │
        │  Adjustments          │
        │  (Peak/Off-Peak)      │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  STEP 3: Shortage     │
        │  Detection &          │
        │  Priority Weighting   │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  STEP 4: Sector       │
        │  Limits & Guarantees  │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  STEP 5: Source       │
        │  Selection            │
        └───────────┬───────────┘
                    │
                    ▼
            Allocation Decisions
```

**Weighted-Fairness Algorithm:**
```
For each allocation request:

1. IF zero_cut_zone:
     allocated = requested (FULL)
   ELSE:
     continue to step 2

2. IF peak_hour AND shortage:
     allocated *= (1 - peak_reduction%)
   ELIF off_peak:
     allocated *= (1 + night_bonus%)

3. IF total_demand > available:
     shortage_ratio = available / total_demand
     priority_protection = priority_level / 5.0
     allocated *= shortage_ratio / (1 - priority_protection * 0.5)

4. IF sector == agriculture:
     allocated = MIN(allocated, total * max_ag_share%)
   IF sector == hospital:
     allocated = MAX(allocated, hospital_min_guarantee)

5. source = select_best_source(quality, type, sector_needs)
```

---

### 4. ANOMALY DETECTOR MODULE
```
Historical Average Demand
          │
          ▼
    ┌──────────┐
    │ Current  │
    │ Demand   │
    └────┬─────┘
         │
         ▼
    Calculate Deviation
         │
         ├─→ >150% of avg ──→ HIGH ANOMALY ──→ Possible leak/theft
         │
         ├─→ 100-150% ─────→ MEDIUM ANOMALY ─→ Investigate
         │
         ├─→ 50-100% ──────→ NORMAL ─────────→ No action
         │
         └─→ <50% of avg ──→ LOW ANOMALY ────→ Possible meter failure
```

**Detection Logic:**
```python
deviation_pct = (current - historical_avg) / historical_avg * 100

if current > historical_avg * 1.5:
    # HIGH ANOMALY
    flag_as_excessive_demand()
    severity = "HIGH" if deviation_pct > 100 else "MEDIUM"
    
elif current < historical_avg * 0.5:
    # LOW ANOMALY
    flag_as_unusually_low()
    severity = "MEDIUM"
```

---

### 5. SOURCE SELECTOR MODULE
```
Sector Request
      │
      ▼
┌──────────────────┐
│ Check Sector     │
│ Preferences      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Filter by Water  │
│ Quality Match    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Check Source     │
│ Type Preference  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Verify           │
│ Availability     │
└────────┬─────────┘
         │
         ▼
   Selected Source
```

**Selection Rules:**
```python
SECTOR_SOURCE_PREFERENCE = {
    'hospital': ['surface'],              # Only treated surface water
    'domestic': ['surface', 'groundwater'], # Prefer surface
    'agriculture': ['surface', 'groundwater'],
    'industry': ['groundwater', 'surface']  # Prefer groundwater
}

QUALITY_SECTOR_COMPATIBILITY = {
    'good': ['hospital', 'domestic', 'agriculture', 'industry'],
    'moderate': ['agriculture', 'industry'],
    'poor': ['industry']
}
```

---

### 6. COMPLIANCE CHECKER MODULE
```
Allocation Decision
        │
        ▼
┌────────────────────┐
│ CHECK 1:           │
│ Zero-cut zones     │
│ not reduced?       │
└─────────┬──────────┘
          │ Pass
          ▼
┌────────────────────┐
│ CHECK 2:           │
│ No negative        │
│ allocations?       │
└─────────┬──────────┘
          │ Pass
          ▼
┌────────────────────┐
│ CHECK 3:           │
│ Hospital minimum   │
│ guarantee met?     │
└─────────┬──────────┘
          │ Pass
          ▼
┌────────────────────┐
│ CHECK 4:           │
│ Allocation within  │
│ acceptable range?  │
└─────────┬──────────┘
          │ Pass
          ▼
   ✓ COMPLIANT
   
   If any check fails:
   ✗ BLOCKED + Explanation
```

---

### 7. STATE MANAGER MODULE
```
Allocation Decision Made
          │
          ▼
    ┌──────────┐
    │  Record  │
    │ Decision │
    └────┬─────┘
         │
         ▼
┌─────────────────────┐
│  Allocation History │
│                     │
│ • Timestamp         │
│ • Zone/Sector       │
│ • Amounts           │
│ • Explanations      │
│ • Flags             │
└─────────┬───────────┘
          │
          ├──→ Query by Zone
          ├──→ Query by Sector
          ├──→ Get Total Allocated
          └──→ Export for Audit
```

**State Structure:**
```json
{
  "session_start": "2026-02-09T10:00:00",
  "total_decisions": 12,
  "allocation_history": [
    {
      "zone_id": "Z01",
      "sector": "domestic",
      "timestamp": "2026-01-01 08:00",
      "requested_ml": 220.0,
      "allocated_ml": 209.0,
      "explanations": [...],
      "flags": [...]
    }
  ]
}
```

---

### 8. EXPLANATION GENERATOR MODULE
```
Allocation Decisions + Anomalies + Compliance Status
                    │
                    ▼
        ┌───────────────────────┐
        │  Generate Summary     │
        │  Statistics           │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Sector Breakdown     │
        │  Analysis             │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Anomaly Alerts       │
        │  (if any)             │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Compliance Status    │
        │  Report               │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Detailed Decision    │
        │  Explanations         │
        └───────────┬───────────┘
                    │
                    ▼
          Human-Readable Report
```

**Report Components:**
1. **Summary Statistics** - Total requested/allocated/reduced
2. **Sector Breakdown** - Distribution by sector
3. **Anomaly Alerts** - Flagged unusual patterns
4. **Compliance Status** - Pass/fail with violations
5. **Detailed Decisions** - Step-by-step explanations

---

## 🔄 Complete Workflow

```
START
  │
  ├─→ [1] Load Data ──────────→ DataLoader
  │
  ├─→ [2] Set Policy ─────────→ PolicyEngine
  │
  ├─→ [3] Detect Anomalies ───→ AnomalyDetector
  │
  ├─→ [4] Calculate Allocations ──→ AllocationEngine
  │                                      │
  │                                      ├─→ SourceSelector
  │                                      └─→ PolicyEngine
  │
  ├─→ [5] Validate Compliance ─→ ComplianceChecker
  │                                      │
  │                                      ├─→ Pass: Continue
  │                                      └─→ Fail: Block + Explain
  │
  ├─→ [6] Record State ───────→ StateManager
  │
  ├─→ [7] Generate Report ────→ ExplanationGenerator
  │
  ▼
OUTPUT:
  • Allocation decisions (JSON)
  • Human-readable report
  • Audit trail
  • State history
```

---

## 📦 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        INPUT DATA                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  demand.xlsx │  │reservoirs.xlsx│  │rainfall.xlsx │         │
│  └──────┬───────┘  └──────┬────────┘  └──────┬───────┘         │
│         │                 │                  │                  │
│         └─────────────────┴──────────────────┘                  │
│                           │                                     │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            ▼
                  ┌──────────────────┐
                  │   Data Loader    │
                  └────────┬─────────┘
                           │
                ┌──────────┴──────────┐
                │                     │
                ▼                     ▼
      ┌──────────────────┐  ┌──────────────────┐
      │ Anomaly Detector │  │ Policy Engine    │
      └────────┬─────────┘  └────────┬─────────┘
               │                     │
               └──────────┬──────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │  Allocation Engine    │
              │  + Source Selector    │
              └───────────┬───────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │  Compliance Checker   │
              └───────────┬───────────┘
                          │
                ┌─────────┴─────────┐
                │                   │
                ▼                   ▼
      ┌──────────────────┐  ┌──────────────────┐
      │  State Manager   │  │ Explanation Gen  │
      └────────┬─────────┘  └────────┬─────────┘
               │                     │
               └──────────┬──────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                        OUTPUT                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │ allocation_      │  │ allocation_      │  │  Human       │ │
│  │ results.json     │  │ state.json       │  │  Report      │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
│                                                                 │
│  • Decisions with explanations                                 │
│  • Anomaly alerts                                              │
│  • Compliance status                                           │
│  • Audit trail                                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Decision Rules Hierarchy

```
                    ALLOCATION REQUEST
                           │
                           ▼
        ┌──────────────────────────────────┐
        │ RULE LAYER 1: Safety & Critical  │
        │ • Zero-cut protection            │
        │ • Hospital minimum guarantee     │
        │ Priority: ABSOLUTE               │
        └──────────────┬───────────────────┘
                       │ If not blocked
                       ▼
        ┌──────────────────────────────────┐
        │ RULE LAYER 2: Time-Based         │
        │ • Peak hour reductions           │
        │ • Off-peak bonuses               │
        │ Priority: HIGH                   │
        └──────────────┬───────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │ RULE LAYER 3: Shortage Handling  │
        │ • Priority-weighted distribution │
        │ • Proportional reductions        │
        │ Priority: MEDIUM                 │
        └──────────────┬───────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │ RULE LAYER 4: Sector Limits      │
        │ • Agriculture max share          │
        │ • Industry constraints           │
        │ Priority: NORMAL                 │
        └──────────────┬───────────────────┘
                       │
                       ▼
                FINAL ALLOCATION
```

**Rule Precedence:**
1. Zero-cut protection (Cannot be overridden)
2. Hospital minimum guarantee (Cannot be overridden)
3. Time-based adjustments (Can be modified by shortage)
4. Shortage distribution (Applied after time adjustments)
5. Sector limits (Applied last)

---

## 🔐 Security & Governance

```
┌─────────────────────────────────────────────────────────────┐
│                   GOVERNANCE CONTROLS                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  LAYER 1: Policy Definition                                │
│  └─→ All rules explicitly defined in PolicyEngine          │
│  └─→ No black-box decisions                                │
│                                                             │
│  LAYER 2: Decision Validation                              │
│  └─→ ComplianceChecker validates every decision            │
│  └─→ Violations blocked with explanations                  │
│                                                             │
│  LAYER 3: Audit Trail                                      │
│  └─→ StateManager records all decisions                    │
│  └─→ Full history maintained                               │
│                                                             │
│  LAYER 4: Transparency                                     │
│  └─→ ExplanationGenerator provides full rationale          │
│  └─→ Human-readable reports                                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚫 What This System Does NOT Do

```
❌ PROHIBITED:
├─ Real-world control of water infrastructure
├─ Hydraulic simulations
├─ Real-time sensor integration
├─ Black-box AI decisions
├─ Hard-coded outcomes
└─ Decisions without explanations

✓ PERMITTED:
├─ Rule-based decision support
├─ Simulated data processing
├─ Transparent allocation calculations
├─ Anomaly detection and flagging
├─ Compliance validation
└─ Audit trail generation
```

---

**This architecture ensures transparency, accountability, and fairness in every decision.**
