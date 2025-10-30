from typing import List, Dict, Any, Optional, TypedDict
import datetime

class PolicyDefinition(TypedDict):
    id: str
    version: int
    rules: List[Dict[str, Any]]
    effective_date: datetime.date
    metadata: Dict[str, Any]

class ValidationResult(TypedDict):
    is_valid: bool
    errors: List[str]

class ConflictReport(TypedDict):
    has_conflict: bool
    conflicts: List[str]

class VersionMeta(TypedDict):
    old_version: int
    new_version: int
    effective_date: datetime.date

def validate_policy(policy: PolicyDefinition) -> ValidationResult:
    errors: List[str] = []
    if not policy["rules"]:
        errors.append("Policy must contain at least one rule")
    if policy["version"] < 1:
        errors.append("Version must be >= 1")
    return {"is_valid": (len(errors) == 0), "errors": errors}

def check_conflicts(existing: List[PolicyDefinition], new_policy: PolicyDefinition) -> ConflictReport:
    conflicts: List[str] = []
    for p in existing:
        if p["id"] == new_policy["id"] and p["version"] == new_policy["version"]:
            conflicts.append(f"Duplicate version {new_policy['version']} for policy id {new_policy['id']}")
    return {"has_conflict": bool(conflicts), "conflicts": conflicts}

def version_policy(old: Optional[PolicyDefinition], new_policy: PolicyDefinition) -> VersionMeta:
    old_version = old["version"] if old else 0
    new_version = old_version + 1
    effective_date = new_policy["effective_date"]
    return {"old_version": old_version, "new_version": new_version, "effective_date": effective_date}

def map_to_internal(policy: PolicyDefinition) -> Dict[str, Any]:
    return {
        "policy_id": policy["id"],
        "ver": policy["version"],
        "rules": policy["rules"],
        "effective": policy["effective_date"].isoformat(),
        "meta": policy["metadata"]
    }

def compute_deployment_plan(vm: VersionMeta, target_engines: List[str]) -> Dict[str, Any]:
    return {"targets": target_engines, "version": vm["new_version"], "effective": vm["effective_date"].isoformat()}
