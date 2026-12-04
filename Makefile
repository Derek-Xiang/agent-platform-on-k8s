# One flag selects the environment. Rules: docs/environments.md and ADR 0008.
# Application code never reads these variables.

TARGET ?= local
TTL    ?=
WITH   ?=

CLUSTER    := agent-platform
TARGETS    := local aws
COMPONENTS := database ingress

# Reject typos before any command runs.
ifneq ($(words $(TARGET)),1)
$(error TARGET must be exactly one of: $(TARGETS))
endif
ifeq ($(filter $(TARGET),$(TARGETS)),)
$(error TARGET must be one of: $(TARGETS). Got '$(TARGET)')
endif
ifneq ($(filter-out $(COMPONENTS),$(WITH)),)
$(error WITH accepts only: $(COMPONENTS). Got '$(WITH)')
endif

.DEFAULT_GOAL := help
.PHONY: help up down up-local up-aws down-local down-aws

help:
	@echo 'make up                              local profile on kind'
	@echo 'make down                            delete the local cluster'
	@echo 'make up TARGET=aws TTL=4h [WITH=..]  AWS session (not built yet)'

up: up-$(TARGET)

down: down-$(TARGET)

# Creates the cluster only if it does not exist yet. The node image is not
# pinned until the EKS version is chosen (module 1), so the two can match.
up-local:
	@kind get clusters 2>/dev/null | grep -qx '$(CLUSTER)' || kind create cluster --name '$(CLUSTER)' --wait 120s

down-local:
	kind delete cluster --name '$(CLUSTER)'

# The expiry check comes first and stays first when the apply is added.
up-aws:
	@echo '$(TTL)' | grep -Eq '^[1-9][0-9]*h$$' || { echo 'Refusing: TARGET=aws needs an expiry in hours, for example TTL=4h' >&2; exit 1; }
	@echo 'The AWS profile is not built yet. Nothing was created.' >&2; exit 1

down-aws:
	@echo 'The AWS profile is not built yet. Nothing to destroy.' >&2; exit 1
