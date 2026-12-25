default: help

# uv runs bCNC in its own cached environment, nothing to install first
BCNC := mise exec -- uvx --from bCNC==1.0.4 bCNC

run: ## Run bCNC
	$(BCNC) &

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
