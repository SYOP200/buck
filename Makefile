.PHONY: check python go node

check: python go node

python:
	python3 -m compileall -q python/buck antlers/tools/python/buck_antlers python/tests
	python3 -m unittest discover -s python/tests

go:
	cd cli/go && go test ./...
	cd backend/go && go test ./...

node:
	node --check backend/js/server.js

