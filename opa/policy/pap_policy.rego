package pap.policies

default allow := false

allow {
    input.new_policy.metadata.owner == "security-team"
    input.new_policy.version > input.old_version
}

duplicate_version {
    input.new_policy.id == policy.id
    policy.version == input.new_policy.version
}

deny_reason[msg] {
    duplicate_version
    msg = sprintf("Duplicate version %v for policy id %v", [input.new_policy.version, input.new_policy.id])
}
