.DEFAULT_GOAL := help

.PHONY: help
help: ## Dislay this help
	@grep -hE '(^[\.a-zA-Z_-]+:.*?##.*$$)|(^##)' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[32m%-40s\033[0m %s\n", $$1, $$2}' | sed -e 's/\[32m##/[33m/'

UID := $(shell id -u)
GID := $(shell id -g)

stress_test: ## Run interactive Locust-based stress test
	@bash stress-test
