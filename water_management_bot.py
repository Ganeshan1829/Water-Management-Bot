import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum


# ============================================================================
# DATA STRUCTURES
# ============================================================================

class Sector(Enum):
    """Water consumption sectors"""
    DOMESTIC = "domestic"
    AGRICULTURE = "agriculture"
    INDUSTRY = "industry"
    HOSPITAL = "hospital"


class WaterQuality(Enum):
    """Water quality levels"""
    GOOD = "good"
    MODERATE = "moderate"
    POOR = "poor"


@dataclass
class AllocationDecision:
    """Represents a water allocation decision"""
    zone_id: str
    sector: str
    requested_ml: float
    allocated_ml: float
    reduction_ml: float
    reduction_pct: float
    source: str
    priority_level: int
    is_critical_zone: bool
    explanations: List[str]
    flags: List[str]
    timestamp: str
    
    def to_dict(self):
        return asdict(self)


@dataclass
class AnomalyDetection:
    """Represents a demand anomaly"""
    zone_id: str
    sector: str
    current_demand: float
    historical_avg: float
    deviation_pct: float
    anomaly_type: str
    severity: str
    explanation: str
    timestamp: str


# ============================================================================
# MODULE 1: DATA LOADER
# ============================================================================

class DataLoader:
    """
    Loads and aggregates simulated water-related datasets.
    NO real-world sensor integration.
    """
    
    def __init__(self, data_dir: str = "./data"):
        r"""
        Initialize DataLoader with data directory.
        
        Args:
            data_dir: Path to directory containing Excel files.
                     Default is "./data" (relative path, works on all OS)
                     
        Examples:
            Windows: "./data" or r"C:\Users\YourName\Documents\water_data"
            Linux/Mac: "./data" or "/home/user/water_data"
        """
        self.data_dir = data_dir
        self.demand_data = None
        self.reservoir_data = None
        self.rainfall_data = None
        self.zones_data = None
        self.policies_data = None
        
        # Verify directory exists
        if not os.path.exists(data_dir):
            print(f"[DataLoader WARNING] Directory '{data_dir}' does not exist!")
            print(f"[DataLoader INFO] Please create the directory and add Excel files:")
            print(f"  - demand.xlsx")
            print(f"  - reservoirs.xlsx")
            print(f"  - rainfall.xlsx")
            print(f"  - zones.xlsx")
            print(f"  - policies.xlsx")
        
    def load_all_data(self):
        """Load all mock datasets"""
        print("[DataLoader] Loading simulated datasets...")
        print(f"[DataLoader] Data directory: {os.path.abspath(self.data_dir)}")
        
        try:
            demand_path = os.path.join(self.data_dir, "demand.xlsx")
            reservoir_path = os.path.join(self.data_dir, "reservoirs.xlsx")
            rainfall_path = os.path.join(self.data_dir, "rainfall.xlsx")
            zones_path = os.path.join(self.data_dir, "zones.xlsx")
            policies_path = os.path.join(self.data_dir, "policies.xlsx")
            
            # Check if files exist
            for file_path, file_name in [
                (demand_path, "demand.xlsx"),
                (reservoir_path, "reservoirs.xlsx"),
                (rainfall_path, "rainfall.xlsx"),
                (zones_path, "zones.xlsx"),
                (policies_path, "policies.xlsx")
            ]:
                if not os.path.exists(file_path):
                    print(f"[DataLoader ERROR] File not found: {file_path}")
                    return False
            
            # Load all files
            self.demand_data = pd.read_excel(demand_path)
            self.reservoir_data = pd.read_excel(reservoir_path)
            self.rainfall_data = pd.read_excel(rainfall_path)
            self.zones_data = pd.read_excel(zones_path)
            self.policies_data = pd.read_excel(policies_path)
            
            print(f"  ✓ Demand data: {len(self.demand_data)} records")
            print(f"  ✓ Reservoir data: {len(self.reservoir_data)} records")
            print(f"  ✓ Rainfall data: {len(self.rainfall_data)} records")
            print(f"  ✓ Zones data: {len(self.zones_data)} records")
            print(f"  ✓ Policies data: {len(self.policies_data)} records")
            
            return True
            
        except Exception as e:
            print(f"[DataLoader ERROR] Failed to load data: {e}")
            print(f"[DataLoader INFO] Make sure all Excel files are in: {os.path.abspath(self.data_dir)}")
            return False
    
    def get_current_demand(self, date_time: str = None) -> pd.DataFrame:
        """Get demand data for specific time or latest"""
        if date_time:
            # Convert to string for comparison
            filtered = self.demand_data[self.demand_data['date_time'].astype(str) == str(date_time)]
            return filtered if not filtered.empty else self.demand_data[self.demand_data['date_time'].astype(str).str.contains(date_time.split()[0])]
        return self.demand_data
    
    def get_reservoir_status(self, date_time: str = None) -> pd.DataFrame:
        """Get reservoir levels for specific time or latest"""
        if date_time:
            # Convert to string for comparison
            filtered = self.reservoir_data[self.reservoir_data['date_time'].astype(str) == str(date_time)]
            return filtered if not filtered.empty else self.reservoir_data[self.reservoir_data['date_time'].astype(str).str.contains(date_time.split()[0])]
        return self.reservoir_data
    
    def get_zone_info(self, zone_id: str = None) -> pd.DataFrame:
        """Get zone information"""
        if zone_id:
            return self.zones_data[self.zones_data['zone_id'] == zone_id]
        return self.zones_data
    
    def get_policy(self, policy_id: str) -> Dict:
        """Get specific policy"""
        policy = self.policies_data[self.policies_data['policy_id'] == policy_id]
        if not policy.empty:
            return policy.iloc[0].to_dict()
        return {}


# ============================================================================
# MODULE 2: POLICY ENGINE
# ============================================================================

class PolicyEngine:
    """
    Defines and enforces governance rules for water allocation.
    All decisions must comply with these policies.
    """
    
    # Sector priority weights (higher = more important)
    SECTOR_PRIORITIES = {
        Sector.HOSPITAL.value: 5,
        Sector.DOMESTIC.value: 4,
        Sector.AGRICULTURE.value: 3,
        Sector.INDUSTRY.value: 2
    }
    
    # Anomaly detection thresholds
    ANOMALY_THRESHOLD_HIGH = 1.5  # 150% of average
    ANOMALY_THRESHOLD_LOW = 0.5   # 50% of average
    
    def __init__(self):
        self.active_policy = None
        
    def set_active_policy(self, policy: Dict):
        """Set the currently active governance policy"""
        self.active_policy = policy
        print(f"[PolicyEngine] Active policy: {policy.get('policy_name', 'Unknown')}")
    
    def get_sector_priority(self, sector: str) -> int:
        """Get priority level for a sector"""
        return self.SECTOR_PRIORITIES.get(sector, 1)
    
    def is_zero_cut_zone(self, zone_info: pd.Series) -> bool:
        """Check if zone has zero-cut protection"""
        return zone_info.get('zero_cut_rule', 'no') == 'yes'
    
    def is_critical_zone(self, zone_info: pd.Series) -> bool:
        """Check if zone is marked as critical"""
        return zone_info.get('critical_flag', 'no') == 'yes'
    
    def get_peak_hour_reduction(self) -> float:
        """Get peak hour reduction percentage from policy"""
        if self.active_policy:
            return self.active_policy.get('peak_hour_reduction_pct', 0) / 100.0
        return 0.0
    
    def get_night_bonus(self) -> float:
        """Get off-peak hour bonus percentage from policy"""
        if self.active_policy:
            return self.active_policy.get('night_bonus_supply_pct', 0) / 100.0
        return 0.0
    
    def get_min_reserve_requirement(self) -> float:
        """Get minimum reserve requirement from policy"""
        if self.active_policy:
            return self.active_policy.get('min_reserve_ml', 0)
        return 0.0
    
    def get_max_agriculture_share(self) -> float:
        """Get maximum agriculture allocation share"""
        if self.active_policy:
            return self.active_policy.get('max_agriculture_share_pct', 100) / 100.0
        return 1.0
    
    def get_hospital_min_guarantee(self) -> float:
        """Get minimum guaranteed allocation for hospitals"""
        if self.active_policy:
            return self.active_policy.get('hospital_min_guarantee_ml', 0)
        return 0.0


# ============================================================================
# MODULE 3: ANOMALY DETECTOR
# ============================================================================

class AnomalyDetector:
    """
    Detects abnormal demand patterns that may indicate:
    - Leakage
    - Illegal consumption
    - Infrastructure failure
    - Data errors
    """
    
    def __init__(self, policy_engine: PolicyEngine):
        self.policy_engine = policy_engine
        self.anomalies = []
    
    def detect_demand_anomalies(self, demand_data: pd.DataFrame) -> List[AnomalyDetection]:
        """
        Detect unusual demand patterns.
        Rule: Flag if current demand > 1.5x historical average OR < 0.5x average
        """
        self.anomalies = []
        
        for idx, row in demand_data.iterrows():
            current = row['demand_ml']
            historical_avg = row['avg_past_demand_ml']
            
            if historical_avg == 0:
                continue
            
            deviation_pct = ((current - historical_avg) / historical_avg) * 100
            
            # High anomaly
            if current > historical_avg * self.policy_engine.ANOMALY_THRESHOLD_HIGH:
                anomaly = AnomalyDetection(
                    zone_id=row['zone_id'],
                    sector=row['sector'],
                    current_demand=current,
                    historical_avg=historical_avg,
                    deviation_pct=deviation_pct,
                    anomaly_type="EXCESSIVE_DEMAND",
                    severity="HIGH" if deviation_pct > 100 else "MEDIUM",
                    explanation=f"Current demand ({current:.1f} ML) is {deviation_pct:.1f}% above historical average ({historical_avg:.1f} ML). Possible causes: leakage, illegal tapping, or infrastructure failure.",
                    timestamp=str(row['date_time'])
                )
                self.anomalies.append(anomaly)
            
            # Low anomaly
            elif current < historical_avg * self.policy_engine.ANOMALY_THRESHOLD_LOW:
                anomaly = AnomalyDetection(
                    zone_id=row['zone_id'],
                    sector=row['sector'],
                    current_demand=current,
                    historical_avg=historical_avg,
                    deviation_pct=deviation_pct,
                    anomaly_type="UNUSUALLY_LOW_DEMAND",
                    severity="MEDIUM",
                    explanation=f"Current demand ({current:.1f} ML) is {abs(deviation_pct):.1f}% below historical average ({historical_avg:.1f} ML). Possible causes: supply disruption, meter failure, or data error.",
                    timestamp=str(row['date_time'])
                )
                self.anomalies.append(anomaly)
        
        if self.anomalies:
            print(f"[AnomalyDetector] ⚠️  Detected {len(self.anomalies)} demand anomalies")
        else:
            print(f"[AnomalyDetector] ✓ No anomalies detected")
        
        return self.anomalies


# ============================================================================
# MODULE 4: SOURCE SELECTOR
# ============================================================================

class SourceSelector:
    """
    Selects appropriate water source based on:
    - Water quality
    - Source type (surface vs groundwater)
    - Availability
    - Sector suitability
    
    Rule-based selection - NO simulations.
    """
    
    # Source suitability rules
    SECTOR_SOURCE_PREFERENCE = {
        Sector.HOSPITAL.value: ['surface'],  # Prefer treated surface water
        Sector.DOMESTIC.value: ['surface', 'groundwater'],
        Sector.AGRICULTURE.value: ['surface', 'groundwater'],
        Sector.INDUSTRY.value: ['groundwater', 'surface']
    }
    
    QUALITY_SECTOR_COMPATIBILITY = {
        WaterQuality.GOOD.value: [Sector.HOSPITAL.value, Sector.DOMESTIC.value, 
                                   Sector.AGRICULTURE.value, Sector.INDUSTRY.value],
        WaterQuality.MODERATE.value: [Sector.AGRICULTURE.value, Sector.INDUSTRY.value],
        WaterQuality.POOR.value: [Sector.INDUSTRY.value]
    }
    
    def select_best_source(self, reservoir_data: pd.DataFrame, sector: str, 
                          required_ml: float) -> Tuple[str, str, List[str]]:
        """
        Select best water source using rule-based logic.
        
        Returns: (reservoir_id, source_type, explanation_list)
        """
        explanations = []
        
        # Get preferred sources for sector
        preferred_sources = self.SECTOR_SOURCE_PREFERENCE.get(sector, ['surface', 'groundwater'])
        explanations.append(f"Sector '{sector}' prefers sources: {', '.join(preferred_sources)}")
        
        # Filter by availability
        available = reservoir_data[reservoir_data['current_level_ml'] >= required_ml].copy()
        
        if available.empty:
            explanations.append("⚠️  No single reservoir has sufficient water. Selection based on maximum available.")
            available = reservoir_data.copy()
        
        # Filter by quality and sector compatibility
        compatible = []
        for idx, res in available.iterrows():
            quality = res['water_quality']
            compatible_sectors = self.QUALITY_SECTOR_COMPATIBILITY.get(quality, [])
            if sector in compatible_sectors:
                compatible.append(res)
        
        if compatible:
            available = pd.DataFrame(compatible)
            explanations.append(f"Filtered to quality-compatible sources: {len(available)} reservoirs")
        else:
            explanations.append("⚠️  No quality-compatible sources found. Using best available.")
        
        # Prefer source type
        for preferred_type in preferred_sources:
            matching = available[available['source_type'] == preferred_type]
            if not matching.empty:
                # Select reservoir with highest level
                best = matching.loc[matching['current_level_ml'].idxmax()]
                explanations.append(f"Selected '{best['reservoir_name']}' ({preferred_type}, {best['water_quality']} quality, {best['current_level_ml']:.1f} ML available)")
                return best['reservoir_id'], preferred_type, explanations
        
        # Fallback to any available
        if not available.empty:
            best = available.loc[available['current_level_ml'].idxmax()]
            explanations.append(f"Fallback selection: '{best['reservoir_name']}' ({best['source_type']}, {best['current_level_ml']:.1f} ML available)")
            return best['reservoir_id'], best['source_type'], explanations
        
        explanations.append("❌ No suitable source found")
        return "NONE", "NONE", explanations


# ============================================================================
# MODULE 5: ALLOCATION ENGINE
# ============================================================================

class AllocationEngine:
    """
    Core allocation logic using weighted-fairness algorithm.
    
    Allocation Principles:
    1. Protect zero-cut zones (hospitals, schools, emergency)
    2. Allocate by priority weights
    3. Apply time-based adjustments (peak/off-peak)
    4. Resolve conflicts when demand > supply
    5. Maintain minimum reserves
    """
    
    def __init__(self, policy_engine: PolicyEngine, source_selector: SourceSelector):
        self.policy_engine = policy_engine
        self.source_selector = source_selector
    
    def calculate_allocations(self, demand_data: pd.DataFrame, 
                            reservoir_data: pd.DataFrame,
                            zones_data: pd.DataFrame,
                            is_peak_hour: bool = True) -> List[AllocationDecision]:
        """
        Main allocation calculation using weighted-fairness algorithm.
        """
        print("\n[AllocationEngine] Starting allocation calculation...")
        print(f"  Peak hour: {is_peak_hour}")
        
        decisions = []
        total_demand = demand_data['demand_ml'].sum()
        total_available = reservoir_data['current_level_ml'].sum()
        min_reserve = self.policy_engine.get_min_reserve_requirement()
        allocatable = total_available - min_reserve
        
        print(f"  Total demand: {total_demand:.1f} ML")
        print(f"  Total available: {total_available:.1f} ML")
        print(f"  Minimum reserve: {min_reserve:.1f} ML")
        print(f"  Allocatable water: {allocatable:.1f} ML")
        
        # Check if we have a shortage
        shortage = total_demand > allocatable
        
        if shortage:
            print(f"  ⚠️  SHORTAGE DETECTED: Demand exceeds supply by {total_demand - allocatable:.1f} ML")
        
        # Process each demand request
        for idx, demand_row in demand_data.iterrows():
            zone_id = demand_row['zone_id']
            sector = demand_row['sector']
            requested_ml = demand_row['demand_ml']
            is_peak = demand_row['peak_flag'] == 'yes'
            
            # Get zone information
            zone_info = zones_data[zones_data['zone_id'] == zone_id]
            if zone_info.empty:
                continue
            zone_info = zone_info.iloc[0]
            
            # Initialize decision variables
            allocated_ml = requested_ml
            explanations = []
            flags = []
            
            # RULE 1: Zero-cut protection
            is_zero_cut = self.policy_engine.is_zero_cut_zone(zone_info)
            is_critical = self.policy_engine.is_critical_zone(zone_info)
            priority = zone_info['priority_level']
            
            if is_zero_cut:
                explanations.append(f"✓ ZERO-CUT PROTECTION: Zone {zone_id} ({zone_info['zone_type']}) is protected from any reduction")
                flags.append("ZERO_CUT_PROTECTED")
            
            # RULE 2: Time-based adjustments
            if not is_zero_cut:  # Don't reduce protected zones
                if is_peak and shortage:
                    reduction_factor = self.policy_engine.get_peak_hour_reduction()
                    reduction_ml = requested_ml * reduction_factor
                    allocated_ml = requested_ml - reduction_ml
                    explanations.append(f"Peak hour reduction applied: {reduction_factor*100:.0f}% reduction = {reduction_ml:.1f} ML")
                    flags.append("PEAK_HOUR_REDUCTION")
                
                elif not is_peak:
                    bonus_factor = self.policy_engine.get_night_bonus()
                    bonus_ml = requested_ml * bonus_factor
                    allocated_ml = requested_ml + bonus_ml
                    explanations.append(f"Off-peak bonus applied: +{bonus_factor*100:.0f}% = +{bonus_ml:.1f} ML")
                    flags.append("OFF_PEAK_BONUS")
            
            # RULE 3: Shortage-based proportional reduction
            if shortage and not is_zero_cut:
                # Calculate shortage ratio
                shortage_ratio = allocatable / total_demand if total_demand > 0 else 1.0
                
                # Priority-weighted reduction
                # Higher priority = less reduction
                priority_factor = priority / 5.0  # Normalize to 0-1
                reduction_multiplier = 1.0 - (priority_factor * 0.5)  # High priority gets up to 50% protection
                
                adjusted_allocation = allocated_ml * shortage_ratio * (1.0 / reduction_multiplier)
                reduction_ml = allocated_ml - adjusted_allocation
                
                if reduction_ml > 0:
                    allocated_ml = adjusted_allocation
                    explanations.append(f"Shortage allocation: {shortage_ratio*100:.1f}% of demand with priority adjustment")
                    explanations.append(f"Priority level {priority} provides {(1.0-reduction_multiplier)*100:.1f}% protection")
                    flags.append("SHORTAGE_REDUCTION")
            
            # RULE 4: Agriculture share limit
            if sector == Sector.AGRICULTURE.value:
                max_ag_share = self.policy_engine.get_max_agriculture_share()
                max_ag_ml = allocatable * max_ag_share
                if allocated_ml > max_ag_ml:
                    old_allocation = allocated_ml
                    allocated_ml = max_ag_ml
                    explanations.append(f"Agriculture share limited to {max_ag_share*100:.0f}% of total: {allocated_ml:.1f} ML (reduced from {old_allocation:.1f} ML)")
                    flags.append("AGRICULTURE_SHARE_LIMIT")
            
            # RULE 5: Hospital minimum guarantee
            if sector == Sector.HOSPITAL.value:
                min_guarantee = self.policy_engine.get_hospital_min_guarantee()
                if allocated_ml < min_guarantee:
                    allocated_ml = min_guarantee
                    explanations.append(f"Hospital minimum guarantee applied: {min_guarantee:.1f} ML")
                    flags.append("HOSPITAL_MIN_GUARANTEE")
            
            # RULE 6: Source selection
            source_id, source_type, source_explanations = self.source_selector.select_best_source(
                reservoir_data, sector, allocated_ml
            )
            explanations.extend(source_explanations)
            
            # RULE 7: Cannot allocate more than available
            if allocatable <= 0:
                allocated_ml = 0
                explanations.append("❌ ALLOCATION DENIED: No allocatable water remaining after minimum reserves")
                flags.append("DENIED_NO_WATER")
            
            # Calculate reduction
            reduction_ml = requested_ml - allocated_ml
            reduction_pct = (reduction_ml / requested_ml * 100) if requested_ml > 0 else 0
            
            # Add priority explanation
            explanations.insert(0, f"Sector '{sector}' has priority level {priority} (zone priority: {zone_info['priority_level']})")
            
            # Create decision
            decision = AllocationDecision(
                zone_id=zone_id,
                sector=sector,
                requested_ml=requested_ml,
                allocated_ml=max(0, allocated_ml),  # Never negative
                reduction_ml=reduction_ml,
                reduction_pct=reduction_pct,
                source=f"{source_id} ({source_type})",
                priority_level=priority,
                is_critical_zone=is_critical,
                explanations=explanations,
                flags=flags,
                timestamp=str(demand_row['date_time'])
            )
            
            decisions.append(decision)
        
        print(f"[AllocationEngine] ✓ Completed {len(decisions)} allocation decisions")
        return decisions


# ============================================================================
# MODULE 6: COMPLIANCE CHECKER
# ============================================================================

class ComplianceChecker:
    """
    Validates all allocation decisions against governance rules.
    Blocks non-compliant allocations with clear explanations.
    """
    
    def __init__(self, policy_engine: PolicyEngine):
        self.policy_engine = policy_engine
        self.violations = []
    
    def check_decision_compliance(self, decision: AllocationDecision, 
                                  zone_info: pd.Series) -> Tuple[bool, List[str]]:
        """
        Check if a single allocation decision complies with all rules.
        
        Returns: (is_compliant, violation_explanations)
        """
        violations = []
        
        # CHECK 1: Zero-cut zones must not be reduced
        if self.policy_engine.is_zero_cut_zone(zone_info):
            if decision.reduction_ml > 0:
                violations.append(
                    f"VIOLATION: Zero-cut zone {decision.zone_id} was reduced by {decision.reduction_ml:.1f} ML. "
                    "Zero-cut zones (hospitals, schools, emergency) cannot be reduced under any circumstances."
                )
        
        # CHECK 2: Negative allocations are invalid
        if decision.allocated_ml < 0:
            violations.append(
                f"VIOLATION: Negative allocation ({decision.allocated_ml:.1f} ML) is invalid. "
                "Allocations must be >= 0."
            )
        
        # CHECK 3: Hospital minimum guarantee
        if decision.sector == Sector.HOSPITAL.value:
            min_guarantee = self.policy_engine.get_hospital_min_guarantee()
            if decision.allocated_ml < min_guarantee and decision.requested_ml >= min_guarantee:
                violations.append(
                    f"VIOLATION: Hospital allocation ({decision.allocated_ml:.1f} ML) is below "
                    f"minimum guarantee ({min_guarantee:.1f} ML)."
                )
        
        # CHECK 4: Allocation cannot exceed request (except off-peak bonus)
        if decision.allocated_ml > decision.requested_ml * 1.3:  # Allow up to 30% bonus
            violations.append(
                f"VIOLATION: Allocation ({decision.allocated_ml:.1f} ML) significantly exceeds "
                f"request ({decision.requested_ml:.1f} ML) beyond acceptable bonus range."
            )
        
        is_compliant = len(violations) == 0
        return is_compliant, violations
    
    def validate_all_decisions(self, decisions: List[AllocationDecision], 
                              zones_data: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate all allocation decisions for compliance.
        """
        print("\n[ComplianceChecker] Validating allocation decisions...")
        
        all_violations = []
        
        for decision in decisions:
            zone_info = zones_data[zones_data['zone_id'] == decision.zone_id]
            if zone_info.empty:
                continue
            zone_info = zone_info.iloc[0]
            
            is_compliant, violations = self.check_decision_compliance(decision, zone_info)
            
            if not is_compliant:
                all_violations.extend(violations)
                print(f"  ❌ Zone {decision.zone_id}: {len(violations)} violations")
        
        if all_violations:
            print(f"[ComplianceChecker] ❌ COMPLIANCE FAILED: {len(all_violations)} total violations")
            return False, all_violations
        else:
            print(f"[ComplianceChecker] ✓ All decisions comply with governance rules")
            return True, []


# ============================================================================
# MODULE 7: STATE MANAGER
# ============================================================================

class StateManager:
    """
    Maintains state of previous allocations to avoid conflicts.
    Tracks allocation history and enables stateful decision-making.
    """
    
    def __init__(self):
        self.allocation_history = []
        self.session_start = datetime.now().isoformat()
    
    def record_allocations(self, decisions: List[AllocationDecision]):
        """Record allocation decisions to history"""
        for decision in decisions:
            self.allocation_history.append(decision.to_dict())
        
        print(f"[StateManager] Recorded {len(decisions)} allocations. Total history: {len(self.allocation_history)}")
    
    def get_zone_allocation_history(self, zone_id: str, limit: int = 10) -> List[Dict]:
        """Get recent allocation history for a specific zone"""
        zone_history = [a for a in self.allocation_history if a['zone_id'] == zone_id]
        return zone_history[-limit:]
    
    def get_total_allocated_by_sector(self, sector: str) -> float:
        """Get total water allocated to a sector in current session"""
        total = sum(a['allocated_ml'] for a in self.allocation_history 
                   if a['sector'] == sector)
        return total
    
    def save_state(self, filepath: str):
        """Save state to file"""
        import numpy as np
        
        def convert_to_serializable(obj):
            """Convert numpy types to Python native types"""
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_serializable(item) for item in obj]
            return obj
        
        state = {
            'session_start': self.session_start,
            'total_decisions': len(self.allocation_history),
            'allocation_history': convert_to_serializable(self.allocation_history)
        }
        
        # Ensure directory exists
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)
        print(f"[StateManager] State saved to {filepath}")
    
    def load_state(self, filepath: str):
        """Load state from file"""
        try:
            with open(filepath, 'r') as f:
                state = json.load(f)
            self.session_start = state['session_start']
            self.allocation_history = state['allocation_history']
            print(f"[StateManager] State loaded: {len(self.allocation_history)} historical decisions")
        except Exception as e:
            print(f"[StateManager] Could not load state: {e}")


# ============================================================================
# MODULE 8: EXPLANATION GENERATOR
# ============================================================================

class ExplanationGenerator:
    """
    Generates human-readable explanations for all decisions.
    Implements Explainable AI (XAI) requirements.
    """
    
    def generate_allocation_report(self, decisions: List[AllocationDecision],
                                   anomalies: List[AnomalyDetection],
                                   compliance_status: bool,
                                   violations: List[str]) -> str:
        """
        Generate comprehensive human-readable report.
        """
        report = []
        report.append("=" * 80)
        report.append("WATER RESOURCE MANAGEMENT BOT - ALLOCATION REPORT")
        report.append("=" * 80)
        report.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Allocation Decisions: {len(decisions)}")
        report.append("")
        
        # Summary statistics
        total_requested = sum(d.requested_ml for d in decisions)
        total_allocated = sum(d.allocated_ml for d in decisions)
        total_reduced = sum(d.reduction_ml for d in decisions)
        
        report.append("SUMMARY STATISTICS")
        report.append("-" * 80)
        report.append(f"Total Water Requested:  {total_requested:>10.1f} ML")
        report.append(f"Total Water Allocated:  {total_allocated:>10.1f} ML")
        report.append(f"Total Reduction:        {total_reduced:>10.1f} ML ({total_reduced/total_requested*100:.1f}%)")
        report.append("")
        
        # Sector breakdown
        report.append("ALLOCATION BY SECTOR")
        report.append("-" * 80)
        sectors = {}
        for d in decisions:
            if d.sector not in sectors:
                sectors[d.sector] = {'requested': 0, 'allocated': 0, 'count': 0}
            sectors[d.sector]['requested'] += d.requested_ml
            sectors[d.sector]['allocated'] += d.allocated_ml
            sectors[d.sector]['count'] += 1
        
        for sector, data in sorted(sectors.items()):
            report.append(f"{sector.upper():<15} Zones: {data['count']:<3} "
                        f"Requested: {data['requested']:>8.1f} ML  "
                        f"Allocated: {data['allocated']:>8.1f} ML  "
                        f"({data['allocated']/data['requested']*100:.1f}%)")
        report.append("")
        
        # Anomaly alerts
        if anomalies:
            report.append("⚠️  DEMAND ANOMALY ALERTS")
            report.append("-" * 80)
            for anomaly in anomalies:
                report.append(f"Zone: {anomaly.zone_id} | Sector: {anomaly.sector} | "
                            f"Severity: {anomaly.severity}")
                report.append(f"  {anomaly.explanation}")
                report.append("")
        
        # Compliance status
        report.append("COMPLIANCE STATUS")
        report.append("-" * 80)
        if compliance_status:
            report.append("✓ ALL ALLOCATIONS COMPLY WITH GOVERNANCE RULES")
        else:
            report.append("❌ COMPLIANCE VIOLATIONS DETECTED")
            for violation in violations:
                report.append(f"  • {violation}")
        report.append("")
        
        # Detailed allocation decisions
        report.append("DETAILED ALLOCATION DECISIONS")
        report.append("=" * 80)
        
        for i, decision in enumerate(decisions, 1):
            report.append(f"\nDECISION #{i}")
            report.append("-" * 80)
            report.append(f"Zone:           {decision.zone_id}")
            report.append(f"Sector:         {decision.sector}")
            report.append(f"Priority Level: {decision.priority_level}/5")
            report.append(f"Critical Zone:  {'YES' if decision.is_critical_zone else 'NO'}")
            report.append(f"Timestamp:      {decision.timestamp}")
            report.append(f"")
            report.append(f"Requested:      {decision.requested_ml:>10.1f} ML")
            report.append(f"Allocated:      {decision.allocated_ml:>10.1f} ML")
            report.append(f"Reduction:      {decision.reduction_ml:>10.1f} ML ({decision.reduction_pct:.1f}%)")
            report.append(f"Water Source:   {decision.source}")
            
            if decision.flags:
                report.append(f"\nFlags: {', '.join(decision.flags)}")
            
            report.append(f"\nEXPLANATION:")
            for j, explanation in enumerate(decision.explanations, 1):
                report.append(f"  {j}. {explanation}")
            
            report.append("")
        
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_denial_explanation(self, zone_id: str, sector: str, 
                                   reason: str) -> str:
        """Generate explanation for denied allocation"""
        explanation = f"""
ALLOCATION DENIAL NOTICE
========================
Zone:     {zone_id}
Sector:   {sector}
Status:   DENIED

REASON:
{reason}

This decision was made in accordance with established governance rules 
and policies to ensure fair and sustainable water distribution.

For questions or appeals, please contact the Water Resource Management Authority.
"""
        return explanation


# ============================================================================
# MODULE 9: MAIN WATER MANAGEMENT BOT
# ============================================================================

class WaterManagementBot:
    """
    Main Water Resource Management Bot.
    Coordinates all modules to make fair, transparent, rule-based allocation decisions.
    """
    
    def __init__(self, data_dir: str = "./data"):
        r"""
        Initialize Water Management Bot.
        
        Args:
            data_dir: Directory containing Excel data files.
                     Default is "./data" (works on all operating systems)
                     
        Examples:
            bot = WaterManagementBot()                              # Use ./data
            bot = WaterManagementBot(data_dir="./my_data")          # Use ./my_data
            bot = WaterManagementBot(data_dir=r"C:\Water\Data")     # Windows absolute path
        """
        print("\n" + "=" * 80)
        print("WATER RESOURCE MANAGEMENT BOT")
        print("=" * 80)
        print("A rule-based decision-support system for fair water allocation")
        print("Version 1.0 | Software-Only System | No Physical Control")
        print("=" * 80 + "\n")
        
        # Initialize all modules
        self.data_loader = DataLoader(data_dir)
        self.policy_engine = PolicyEngine()
        self.source_selector = SourceSelector()
        self.allocation_engine = AllocationEngine(self.policy_engine, self.source_selector)
        self.anomaly_detector = AnomalyDetector(self.policy_engine)
        self.compliance_checker = ComplianceChecker(self.policy_engine)
        self.state_manager = StateManager()
        self.explanation_generator = ExplanationGenerator()
        
        print("✓ All modules initialized successfully\n")
    
    def run_allocation_cycle(self, date_time: str = None, policy_id: str = "P01",
                           is_peak_hour: bool = True) -> Dict[str, Any]:
        """
        Run a complete allocation cycle.
        
        Returns: Dictionary with all results and explanations
        """
        print("\n" + "=" * 80)
        print("STARTING ALLOCATION CYCLE")
        print("=" * 80)
        
        # Step 1: Load data
        if not self.data_loader.load_all_data():
            return {"error": "Failed to load data"}
        
        # Step 2: Set active policy
        policy = self.data_loader.get_policy(policy_id)
        if not policy:
            print(f"[WARNING] Policy {policy_id} not found, using defaults")
            policy = {'policy_id': policy_id, 'policy_name': 'Default Policy'}
        self.policy_engine.set_active_policy(policy)
        
        # Step 3: Get current data
        demand_data = self.data_loader.get_current_demand(date_time)
        reservoir_data = self.data_loader.get_reservoir_status(date_time)
        zones_data = self.data_loader.zones_data
        
        if demand_data.empty or reservoir_data.empty:
            return {"error": "No data available for specified time"}
        
        print(f"\nProcessing {len(demand_data)} demand requests")
        print(f"Using {len(reservoir_data)} reservoir sources")
        
        # Step 4: Detect anomalies
        print("\n" + "-" * 80)
        anomalies = self.anomaly_detector.detect_demand_anomalies(demand_data)
        
        # Step 5: Calculate allocations
        print("-" * 80)
        decisions = self.allocation_engine.calculate_allocations(
            demand_data, reservoir_data, zones_data, is_peak_hour
        )
        
        # Step 6: Compliance check
        compliance_status, violations = self.compliance_checker.validate_all_decisions(
            decisions, zones_data
        )
        
        # Step 7: Record state
        self.state_manager.record_allocations(decisions)
        
        # Step 8: Generate explanations
        print("\n" + "-" * 80)
        print("[ExplanationGenerator] Generating human-readable report...")
        report = self.explanation_generator.generate_allocation_report(
            decisions, anomalies, compliance_status, violations
        )
        
        print("\n" + "=" * 80)
        print("ALLOCATION CYCLE COMPLETE")
        print("=" * 80 + "\n")
        
        # Return comprehensive results
        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'policy': policy,
            'decisions': [d.to_dict() for d in decisions],
            'anomalies': [asdict(a) for a in anomalies],
            'compliance_status': compliance_status,
            'violations': violations,
            'report': report,
            'statistics': {
                'total_requests': len(decisions),
                'total_requested_ml': sum(d.requested_ml for d in decisions),
                'total_allocated_ml': sum(d.allocated_ml for d in decisions),
                'total_reduced_ml': sum(d.reduction_ml for d in decisions),
                'anomalies_detected': len(anomalies)
            }
        }


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function"""
    
    # Initialize bot with data directory using a raw string (r"path")
    # This prevents the unicodeescape error on Windows paths.
    bot = WaterManagementBot(data_dir=r"./hackerz1/data")  # <-- Raw string prefix 'r' added here
    
    # Run allocation cycle for first timestamp in data
    result = bot.run_allocation_cycle(
        date_time="2026-01-01 08:00",
        policy_id="P01",
        is_peak_hour=True
    )
    
    if result.get('error'):
        print(f"ERROR: {result['error']}")
        return
    
    # Display report
    print("\n" + result['report'])
    
    # Save detailed results to JSON
    output_dir = "./output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    output_file = os.path.join(output_dir, "allocation_results.json")
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2, default=str)
    print(f"\n✓ Detailed results saved to: {os.path.abspath(output_file)}")
    
    # Save state
    state_file = os.path.join(output_dir, "allocation_state.json")
    bot.state_manager.save_state(state_file)
    
    print("\n" + "=" * 80)
    print("WATER RESOURCE MANAGEMENT BOT - EXECUTION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()