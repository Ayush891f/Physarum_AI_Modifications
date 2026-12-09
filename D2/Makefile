# D2 quality-gate additions for the Agentic Platform
# TARGET REPOSITORY: sample-agentic-platform
# TARGET FILE: Makefile
# INSERTION: Setup & Testing section and .PHONY list

.PHONY: typecheck sast deps ci security

typecheck:
	uv run mypy src/agentic_platform

sast:
	semgrep --config p/python --config p/owasp-top-ten --error src/

deps:
	osv-scanner --lockfile uv.lock

security:
	gitleaks git . --config .gitleaks.toml --redact --verbose

ci: lint typecheck test security sast deps
