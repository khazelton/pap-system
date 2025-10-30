from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import datetime
from typing import List, Dict, Any
from models import SessionLocal, PolicyModel, init_db
from core import validate_policy, check_conflicts, version_policy, map_to_internal, compute_deployment_plan
from opa_client.opa import OpaClient
import os

DATABASE_URL = os.getenv("DATABASE_URL")
OPA_ADDR = os.getenv("OPA_ADDR", "http://localhost:8181")

init_db()
app = FastAPI()

class PolicyRequest(BaseModel):
    id: str
    version: int
    rules: List[Dict[str, Any]]
    effective_date: datetime.date
    metadata: Dict[str, Any] = {}

def get_current_user_roles():
    return ["PolicyAdmin"]

@app.post("/policies")
def create_policy(req: PolicyRequest, roles: list = Depends(get_current_user_roles)):
    if "PolicyAdmin" not in roles:
        raise HTTPException(status_code=403, detail="Not authorized")

    policy = {
        "id": req.id,
        "version": req.version,
        "rules": req.rules,
        "effective_date": req.effective_date,
        "metadata": req.metadata
    }

    vr = validate_policy(policy)
    if not vr["is_valid"]:
        raise HTTPException(status_code=400, detail=vr["errors"])

    session = SessionLocal()
    old_model = session.query(PolicyModel) \
                       .filter(PolicyModel.id == policy["id"]) \
                       .order_by(PolicyModel.version.desc()) \
                       .first()
    existing = []
    if old_model:
        existing = [{
            "id": old_model.id,
            "version": old_model.version,
            "rules": old_model.rules,
            "effective_date": old_model.effective_date,
            "metadata": old_model.metadata
        }]

    cr = check_conflicts(existing, policy)
    if cr["has_conflict"]:
        raise HTTPException(status_code=409, detail=cr["conflicts"])

    vm = version_policy({"id": old_model.id, "version": old_model.version,
                         "rules": old_model.rules, "effective_date": old_model.effective_date,
                         "metadata": old_model.metadata} if old_model else None, policy)
    internal = map_to_internal(policy)

    new_model = PolicyModel(
        id = policy["id"],
        version = policy["version"],
        effective_date = policy["effective_date"],
        metadata = policy["metadata"],
        rules = policy["rules"]
    )
    session.add(new_model)
    session.commit()

    target_engines = ["PDP1", "PDP2"]
    plan = compute_deployment_plan(vm, target_engines)

    opa = OpaClient(host=os.getenv("OPA_ADDR", "localhost"), port=8181)
    with open("../opa/policy/pap_policy.rego", "r") as f:
        rego_code = f.read()
    ok = opa.update_opa_policy_fromstring(rego_code, "pap_policy")
    if not ok:
        raise HTTPException(status_code=500, detail="Failed to upload policy to OPA")

    input_json = {
        "old_version": old_model.version if old_model else 0,
        "new_policy": {"id": policy["id"], "version": policy["version"], "metadata": policy["metadata"]}
    }
    decision = opa.check_permission(input_data=input_json, policy_name="pap_policy", rule_name="allow")
    if not decision.get("result", False):
        reason = opa.check_permission(input_data=input_json, policy_name="pap_policy", rule_name="deny_reason")
        raise HTTPException(status_code=400, detail={"deny_reason": reason.get("result")})

    return {"policy_id": policy["id"], "new_version": vm["new_version"], "deployment_plan": plan}
