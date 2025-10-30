# PAP System with OPA, Python & Julia

This repository contains a minimal setup for a Policy Administration Point (PAP) system built using the functional-core / imperative-wrapper pattern, integrated with Open Policy Agent (OPA) and using both Python (FastAPI) and Julia (HTTP.jl) servers.

## Directory structure
\`\`\`
pap-system/
├─ docker-compose.yml
├─ opa/
│   ├─ policy/
│   │   └─ pap_policy.rego
│   └─ data/
│       └─ initial_data.json
├─ python_server/
│   ├─ Dockerfile
│   ├─ core.py
│   ├─ wrapper.py
│   ├─ models.py
│   └─ requirements.txt
├─ julia_server/
│   ├─ Dockerfile
│   ├─ Project.toml
│   ├─ Manifest.toml
│   ├─ PAPCore.jl
│   └─ wrapper.jl
└─ .github/
    └─ workflows/
        └─ ci_cd.yml
\`\`\`

## Prerequisites
- Docker & Docker Compose installed  
- GitHub CLI (`gh`) if you plan to auto-create remote  

## How to run
1. From the root directory run:  
   \`\`\`
   docker-compose up --build
   \`\`\`
   This will build and start services: `postgres`, `opa`, `python_server`, `julia_server`.  
2. Wait for containers to start.

## Test endpoints
### Python server  
\`\`\`
curl -X POST http://localhost:8000/policies \
     -H "Content-Type: application/json" \
     -d '{
        "id": "policy-123",
        "version": 1,
        "rules": [{"if":"role==manager","then":"permit"}],
        "effective_date": "2025-11-01",
        "metadata": {"owner":"security-team"}
     }'
\`\`\`

### Julia server  
\`\`\`
curl -X POST http://localhost:8080/policies \
     -H "Content-Type: application/json" \
     -H "X-User-Roles: PolicyAdmin" \
     -d '{
        "id": "policy-456",
        "version": 1,
        "rules": [{"if":"role==employee","then":"deny"}],
        "effective_date": "2025-11-02",
        "metadata": {"owner":"security-team"}
     }'
\`\`\`

## CI/CD with GitHub Actions  
On push to \`main\`, the workflow builds the Python & Julia servers, runs tests, builds Docker images, and optionally pushes them to a container registry.
