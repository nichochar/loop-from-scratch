PY ?= python3

.PHONY: install setup-all setup-00 setup-01 setup-02 setup-03 setup-04 setup-05 setup-06 clean

install:
	$(PY) -m pip install --break-system-packages -e ./notes_cli anthropic pytest

# Each level operates on a fresh copy of notes_cli so demos are repeatable.
define COPY_WORKSPACE
	rm -rf $(1)/workspace
	cp -R notes_cli $(1)/workspace
	cp notes_cli/TODO.md $(1)/workspace/TODO.md
endef

define COPY_WORKSPACE_WITH_SKILLS
	rm -rf $(1)/workspace
	cp -R notes_cli $(1)/workspace
	cp notes_cli/TODO.md $(1)/workspace/TODO.md
	cp -R skills $(1)/workspace/SKILLS
endef

setup-01: ; $(call COPY_WORKSPACE,01-the-loop)
setup-02: ; $(call COPY_WORKSPACE,02-memory)
setup-03: ; $(call COPY_WORKSPACE_WITH_SKILLS,03-skills)
setup-04: ; $(call COPY_WORKSPACE_WITH_SKILLS,04-subagents)
setup-06: ; $(call COPY_WORKSPACE_WITH_SKILLS,06-the-full-loop)

setup-all: setup-01 setup-02 setup-03 setup-04 setup-06

clean:
	rm -rf */workspace
