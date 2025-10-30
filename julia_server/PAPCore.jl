module PAPCore

export PolicyDefinition, ValidationResult, ConflictReport, VersionMeta,
       validate_policy, check_conflicts, version_policy,
       map_to_internal, compute_deployment_plan

using Dates

struct PolicyDefinition
    id::String
    version::Int
    rules::Vector{Dict{String,Any}}
    effective_date::Date
    metadata::Dict{String,Any}
end

struct ValidationResult
    is_valid::Bool
    errors::Vector{String}
end

struct ConflictReport
    has_conflict::Bool
    conflicts::Vector{String}
end

struct VersionMeta
    old_version::Int
    new_version::Int
    effective_date::Date
end

function validate_policy(p::PolicyDefinition)::ValidationResult
    errs = String[]
    if isempty(p.rules)
        push!(errs, "Policy must contain at least one rule")
    end
    if p.version < 1
        push!(errs, "Version must be >= 1")
    end
    return ValidationResult(length(errs)==0, errs)
end

function check_conflicts(existing::Vector{PolicyDefinition}, new::PolicyDefinition)::ConflictReport
    confs = String[]
    for p in existing
        if p.id == new.id && p.version == new.version
            push!(confs, "Duplicate version $(new.version) for policy id $(new.id)")
        end
    end
    return ConflictReport(!isempty(confs), confs)
end

function version_policy(old::Union{PolicyDefinition,Nothing}, new::PolicyDefinition)::VersionMeta
    old_v = old === nothing ? 0 : old.version
    new_v = old_v + 1
    return VersionMeta(old_v, new_v, new.effective_date)
end

function map_to_internal(p::PolicyDefinition)::Dict{String,Any}
    return Dict(
        "policy_id" => p.id,
        "ver"       => p.version,
        "rules"     => p.rules,
        "effective" => Dates.format(p.effective_date, "yyyy-mm-dd"),
        "meta"      => p.metadata
    )
end

function compute_deployment_plan(vm::VersionMeta, target_engines::Vector{String})::Dict{String,Any}
    return Dict("targets" => target_engines,
                "version" => vm.new_version,
                "effective" => Dates.format(vm.effective_date, "yyyy-mm-dd"))
end

end
