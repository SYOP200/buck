.PHONY: check python gateway go node scripts

check: python gateway go node scripts

python:
	python3 -m compileall -q python/buck antlers/tools/python/buck_antlers python/tests
	python3 -m unittest discover -s python/tests

gateway:
	cd backend/python && python3 -m pytest test_model_gateway.py

go:
	cd cli/go && go test ./...
	cd backend/go && go test ./...

node:
	node --check backend/js/server.js

scripts:
	sh -n scripts/*.sh

