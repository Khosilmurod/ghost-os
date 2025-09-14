.PHONY: setup run lint format dev demo

setup:
	uv venv && uv pip install -r requirements.txt

run:
	ALLOW_AGENT=1 python -m agent.main run "$(CMD)" --apply

plan:
	python -m agent.main plan "$(CMD)"

undo:
	python -m agent.main undo

lint:
	ruff check .

format:
	black .

demo:
	python -m agent.main plan "rename newest pdf in downloads to hackmit.pdf and move it to documents/agent-demo"

demo-file:
	@echo "Demo: File automation"
	python -m agent.main plan "rename newest pdf in downloads to hackmit-schedule.pdf and move it to documents/agent-demo"
	@echo "\nTo apply: ALLOW_AGENT=1 make run CMD='rename newest pdf in downloads to hackmit-schedule.pdf and move it to documents/agent-demo'"

demo-browser:
	@echo "Demo: Browser workflow"
	python -m agent.main plan "open google chrome, new tab, open_url https://hackmit.org, wait 2s, key CMD+L, type_text schedule, key ENTER"
	@echo "\nTo apply: ALLOW_AGENT=1 make run CMD='open google chrome, new tab, open_url https://hackmit.org, wait 2s, key CMD+L, type_text schedule, key ENTER'"

demo-undo:
	python -m agent.main undo

install:
	pip install -e .

install-dev:
	pip install -e .[dev]
