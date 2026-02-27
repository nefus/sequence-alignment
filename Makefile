SHELL := /bin/bash
.PHONY: ipython venv shell
.ONESHELL:

VENV_NAME := $(shell basename $(shell pwd))
VENV=~/work/python/venvs/${VENV_NAME}

venv:
	test -d "${VENV}" || python3 -m venv ${VENV}

shell: venv
	. ${VENV}/bin/activate || exit 1
	${SHELL}

ipython: venv
	. ${VENV}/bin/activate || exit 1
	pip freeze | grep -q ipython || pip install ipython
	ipython3
