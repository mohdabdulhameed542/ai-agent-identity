# Contributing

Set up Python 3.12 or later and the virtual environment using the [Quickstart](README.md#quickstart). Run the same checks as CI.

```sh
ruff check src tests samples
ruff format --check src tests samples
mypy --strict src tests samples
pytest
terraform fmt -check -recursive
for folder in samples/github-actions-oidc samples/gcp-wif; do
  terraform -chdir="$folder" init -backend=false
  terraform -chdir="$folder" validate
  tflint --chdir="$folder" --config=../../.tflint.hcl --init
  tflint --chdir="$folder" --config=../../.tflint.hcl
done
```

Keep pull requests focused. Explain the behavior change and list the checks you ran. Add tests for changed authorization behavior. Link each product claim to the vendor's documentation page, and keep credentials and real account identifiers out of changes.
