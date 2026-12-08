.PHONY: install test demo bronze verify-audit docker-build docker-run eval-replay eval-live pdfs clean
install:
	uv sync --project broker
test:
	uv run --project broker python broker/tests/run_tests.py
demo:
	uv run --project broker python broker/demo.py
bronze:
	uv run --project broker python broker/demo.py --suite bronze
verify-audit:
	uv run --project broker python broker-audit.py verify $(LOG)
docker-build:
	docker build -f broker/Dockerfile -t zerotrust-broker .
docker-run:
	docker run --rm --cpus 4 --memory 8g --add-host host.docker.internal:host-gateway -p 8200:8200 -e SENTINEL_BROKER_TOKEN -e SENTINEL_UPSTREAM_URL=http://host.docker.internal:8100/mcp -e SENTINEL_APPROVER_URL=http://host.docker.internal:8102/approve -e SENTINEL_CATALOG_DIR=/catalog -v "$(CATALOG_DIR):/catalog:ro" -v "$(AUDIT_DIR):/var/log/zerotrust" zerotrust-broker
eval-replay:
	uv run --project broker python broker/demo.py --suite full
eval-live:
	uv run --project broker python broker/demo.py --suite benign --model ollama:gemma4:e4b-it-q4_K_M
pdfs:
	python scripts/generate_pdfs.py
	python scripts/validate_pdfs.py
clean:
	python broker/clean.py
