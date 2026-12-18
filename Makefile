# This makefile encapsulates various scripts and tools used during development,
# making them accessible through a single entrypoint : make <action>

SHELL := /bin/bash
CONFIG_PATH := ./config
ENVIRONMENT = LOCAL
ENV_FILE = .env.local
PY_SRC := src tests run.py


#===============================================================#
#                              HELP                             #
#===============================================================#

.PHONY: help
help:
	@echo The make command encapsulates various scripts and tools to facilitate development.

	@echo -e \\n\\tmake \<action\>

	@echo -e \\nAvailable grouped actions:
	@grep "^[a-z-]*: " Makefile | sed 's/^/\t/'

	@echo -e \\nAvailable actions:
	@grep "^[a-z-]*:$$" Makefile | sed -e 's/^/\t/' -e 's/:$$//'


#===============================================================#
#                             RUN                               #
#===============================================================#

.PHONY: run
run:
	@CONFIG_PATH=$(CONFIG_PATH) ENVIRONMENT=$(ENVIRONMENT) ENV_FILE=$(ENV_FILE) pdm run start

.PHONY: run-kafka
run-kafka:
	@podman start kafka-kraft


#===============================================================#
#                             SETUP                             #
#===============================================================#

.PHONY: setup-init
setup-init:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                            SETTING UP PDM                                    ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	bash ./scripts/setup_init.sh --group :all

.PHONY: setup-mssqlimage
setup-mssqlimage:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                            Pulling MSSQL Docker Image                        ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@pdm run ./scripts/mssql_podman-pull-image.py

.PHONY: setup-mssqldb
setup-mssqldb:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                            Setting up Local MSSQL Database                   ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@pdm run ./scripts/mssql_deploy-db.py

.PHONY: setup-mssqlalembic
setup-mssqlalembic:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                        Running Alembic migrations                            ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@pdm run ./scripts/alembic_run-migrations.py

.PHONY: setup-kafka
setup-kafka:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                        Setting up Kafka                                      ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@pdm run ./scripts/kafka_setup.py


#===============================================================#
#                        SETUP MSSQL                            #
#===============================================================#

.PHONY: setup-mssql
setup-mssql: setup-mssqlimage setup-mssqldb setup-mssqlalembic
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                  Full setup of MSSQL (image, db, migrations)                 ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@echo ""


#===============================================================#
#                        SETUP ALL                              #
#===============================================================#

.PHONY: setup
setup: setup-init setup-mssql
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                        ALL SETUP STEPS COMPLETED                             ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@echo ""


#===============================================================#
#                           ALEMBIC                             #
#===============================================================#

.PHONY: alembicchain
alembicchain:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════════════════════════╗"
	@echo "║                     Affichage de la chaîne de migrations                     ║"
	@echo "╚══════════════════════════════════════════════════════════════════════════════╝"
	@pdm run ./scripts/alembic_show-chain.py


#===============================================================#
#                           ALL CHECKS                          #
#===============================================================#

.PHONY: check
check: format test lint typecheck


#===============================================================#
#                          FORMATTING                           #
#===============================================================#

.PHONY: format
format:
	# Sort imports (I), remove unused imports (F401), modernize annotations (UP), sort __all__ (RUF022), misc auto fixes
	pdm run ruff check --config config/ruff.toml --select I,D202,F401,UP006,UP007,UP015,UP017,UP035,UP045,RUF022,RUF039,D403,D412,F541,FURB110,FURB188,PLC0207,SIM114 --fix $(PY_SRC)
	# Format with ruff
	pdm run ruff format --config config/ruff.toml $(PY_SRC)


#===============================================================#
#                            TESTING                            #
#===============================================================#

.PHONY: test
test:
	@pdm run test


#===============================================================#
#                            LINTING                            #
#===============================================================#

.PHONY: lint
lint: ruff-lint darglint

.PHONY: ruff-lint
ruff-lint:
	pdm run ruff check --config config/ruff.toml $(MAKE_ARGS)

.PHONY: ruff-fix
ruff-fix:
	pdm run ruff check --config config/ruff.toml --fix $(MAKE_ARGS)

# darglint rules are not yet implemented in ruff, so we keep it
# See https://github.com/astral-sh/ruff/issues/458
.PHONY: darglint
darglint:
	pdm run darglint --verbosity 2 --message-template "{path}:{line}: {msg_id}: {msg}" src


#===============================================================#
#                         TYPE CHECKING                         #
#===============================================================#

.PHONY: typecheck
typecheck:
	pdm run mypy --config-file config/mypy.ini src $(MAKE_ARGS)


#===============================================================#
#                            CLEANING                           #
#===============================================================#

.PHONY: clean
clean:
	find . -type d -name __pycache__ -exec rm --recursive --verbose '{}' +
	find . -type d -name .pytest_cache -exec rm --recursive --verbose '{}' +
	find . -type d -name .ruff_cache -exec rm --recursive --verbose '{}' +
	find . -type d -name .mypy_cache -exec rm --recursive --verbose '{}' +
	find . -name *.egg-info -exec rm --recursive --verbose '{}' +
	rm --force --recursive .coverage tests/report