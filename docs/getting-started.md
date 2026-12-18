# Getting started

Install the Python package:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -e ./python
buck-agent --help
```

Start a backend and configure a compatible model API:

```sh
cd backend/js
npm install
MODEL_API_URL=http://localhost:11434/api/generate npm start
```

Check it:

```sh
curl http://localhost:8080/health
buck-agent health
```

Use `TERMS.md` and review [capabilities](capabilities.md) before enabling antlers (plugins or tools).

