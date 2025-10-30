using HTTP, JSON, Dates
import PAPCore

const DB_CONNSTRING = ENV["DATABASE_URL"]

function main()
    router = HTTP.Router()
    HTTP.@register(router, "POST", "/policies") do req::HTTP.Request
        body = String(req.body)
        data = JSON.parse(body)

        roles_header = HTTP.header(req, "X-User-Roles")
        roles = roles_header === nothing ? String[] : split(roles_header[1], ",")

        if !("PolicyAdmin" in roles)
            return HTTP.Response(403, JSON.json(Dict("error"=>"Forbidden","code"=>403)))
        end

        try
            p = PAPCore.PolicyDefinition(
                data["id"],
                data["version"],
                data["rules"],
                Date(data["effective_date"], "yyyy-mm-dd"),
                get(data, "metadata", Dict{String,Any}())
            )
        catch e
            return HTTP.Response(400, JSON.json(Dict("error"=>"Bad request: $(e)","code"=>400)))
        end

        vr = PAPCore.validate_policy(p)
        if !vr.is_valid
            return HTTP.Response(400, JSON.json(Dict("errors"=>vr.errors,"code"=>400)))
        end

        vm = PAPCore.version_policy(nothing, p)
        internal = PAPCore.map_to_internal(p)
        plan = PAPCore.compute_deployment_plan(vm, ["PDP1","PDP2"])
        println("[Deployment] scheduling plan: ", plan)

        return HTTP.Response(200, JSON.json(Dict(
            "policy_id" => p.id,
            "new_version" => vm.new_version,
            "deployment_plan" => plan
        )))
    end

    HTTP.serve(router, "0.0.0.0", 8080)
end

main()
