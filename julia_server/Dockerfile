FROM julia:1.12.1
WORKDIR /app
COPY Project.toml Manifest.toml* /app/
RUN julia -e 'import Pkg; Pkg.instantiate(); Pkg.precompile()'
COPY . /app
EXPOSE 8080
ENV OPA_ADDR=http://opa:8181
ENV DATABASE_URL=postgresql://pap_admin:securepassword@postgres:5432/papdb
CMD ["julia", "--project=/app", "wrapper.jl"]
