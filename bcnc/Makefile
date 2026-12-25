default: help

install: ## Install dependencies
	mise exec -- python -m pip install --upgrade bCNC

run: ## Run bCNC
	mise exec -- python -m bCNC &

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
