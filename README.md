# CV Parser

[Try text matching in your browser](https://siva-jega.github.io/portfolio/demos/skills.html) · [Reproduce the benchmark](#reproduce-the-benchmark)

[![ci](https://github.com/siva-jega/cv_parser/actions/workflows/ci.yml/badge.svg)](https://github.com/siva-jega/cv_parser/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

**Extract contact details and skills from PDF, DOCX, TXT and RTF resumes.** The parser looks for skills in a taxonomy of 18,141 categorized entries and returns the parent and category for each match. Use the Python library, CLI or JWT-secured REST API for single files, bulk parsing and ZIP uploads.

```text
$ cv-parser examples/sample_resume.txt
sample_resume.txt  (28 skills, 166 ms)
  email: priya.natarajan@example.com
  phone: +1 (617) 555-0199
  Information Technology Related Skills Categories: Python, JavaScript, TypeScript, SQL, C++, Django, Flask,
    Node.js, Pandas, NumPy, Scikit-Learn, MySql, MongoDB, Apache Kafka, Redis Database, AWS Lambda, AWS,
    Amazon S3, Docker, Kubernetes, Linux, Git, Jenkins, Tableau, Microsoft Power BI
  Education Related Skills Categories: Languages, Science
  Civil Engineering Related Skills Categories: Pipelines
```

(The 166 ms includes loading the taxonomy once. Later files parse in milliseconds.)

The full snapshot contains 36,151 rows. By default, the parser skips the uncategorized bucket to reduce false positives.

## How it works

```mermaid
flowchart LR
    F[PDF / DOCX / TXT / RTF / ZIP] --> E[Text extraction<br/>pdfplumber · python-docx · striprtf · chardet]
    E --> T[Tokenizer<br/>keeps C++, C#, Node.js, .NET]
    T --> M[n-gram lookup<br/>in a hash index of 18k skill names + aliases]
    M --> R[Skills with parent & category,<br/>email, phone]
    R --> CLI & API[Flask API · JWT] & LIB[Python library]
```

- **Fast matching.** The first version compared every line against every skill, which costs lines × 36,000 checks. Now skill names are tokenized into a hash index and the parser slides an n-gram window (up to 8 words) over the resume. The cost depends on resume length, not taxonomy size.
- **Precision safeguards.** Only whole words match ("Java" maps to "Java Programming", while "JavaScript" matches only "JavaScript"). Names of 1–2 characters ("R", "C") match only with exact case. A small [curated alias list](cv_parser/data/aliases.json) maps the short forms people actually write ("Kafka" → Apache Kafka, "React" → React.js). Aliases that are also English words ("react", "excel at") are case-sensitive.
- **Taxonomy.** 36,151 skills from a 2020 snapshot, each with its category path. About half sit in an "Uncategorised Skills Dump" full of generic words, so that bucket is off by default (`load_taxonomy(include_uncategorised=True)` turns it on).

## Reproduce the benchmark

With the development dependencies installed, run `python scripts/benchmark.py`. It builds TXT, DOCX and PDF inputs from [one synthetic resume](examples/sample_resume.txt) and checks that repeated parses produce the same skills. These measurements include text extraction and matching with the taxonomy already loaded. They exclude file I/O and API latency.

| Format | Median | 95th percentile | Matches |
| --- | ---: | ---: | ---: |
| TXT | 0.21 ms | 0.27 ms | 28 |
| DOCX | 6.55 ms | 16.03 ms | 28 |
| PDF | 11.85 ms | 22.54 ms | 28 |

One local run on Windows with Python 3.12.16, 50 iterations per format. Timings vary by hardware and document complexity.

## Quick start

```bash
git clone https://github.com/siva-jega/cv_parser && cd cv_parser
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[api]"

cv-parser examples/sample_resume.txt          # human-readable
cv-parser examples/sample_resume.txt --json   # machine-readable
```

As a library:

```python
from cv_parser import parse_file

result = parse_file("resume.pdf")
print(result.emails, [m.skill.name for m in result.skills])
```

## REST API

```bash
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
cv-parser-api                                   # http://127.0.0.1:5000 (SQLite by default)
```

```bash
curl -X POST localhost:5000/auth/register -H 'content-type: application/json' \
     -d '{"email": "me@example.com", "password": "change-me-please"}'
TOKEN=$(curl -s -X POST localhost:5000/auth/login -H 'content-type: application/json' \
     -d '{"email": "me@example.com", "password": "change-me-please"}' | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

curl -H "Authorization: Bearer $TOKEN" -F file=@examples/sample_resume.txt localhost:5000/parse
curl -H "Authorization: Bearer $TOKEN" -F files=@a.pdf -F files=@batch.zip localhost:5000/parse/bulk
```

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/health` | | Status, version, number of skills loaded |
| POST | `/auth/register` | | JSON or form: `email`, `password` (at least 8 characters). Passwords are stored hashed. |
| POST | `/auth/login` | | Returns `access_token` (30 min) and `refresh_token` |
| POST | `/auth/refresh` | refresh token | New access token |
| POST | `/parse` | access token | Multipart `file`. Returns emails, phones, skills, category counts and timing. |
| POST | `/parse/bulk` | access token | Multipart `files` (resumes and/or `.zip`). Parsed concurrently. A failing file is reported, not fatal. |

Errors come back as JSON: `400` bad input, `401` auth, `409` duplicate user, `413` too large or more than 200 files, `415` unsupported type, `422` unreadable file.

### Docker

```bash
docker build -t cv-parser .
docker run -p 5000:5000 -e JWT_SECRET_KEY=change-me -v cvdata:/data cv-parser
```

It runs under gunicorn as a non-root user with a health check. User accounts live in SQLite on the `/data` volume.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///cv_parser.db` | Any SQLAlchemy URL, e.g. `mysql+pymysql://user:pass@host/db` (install `.[mysql]`) |
| `JWT_SECRET_KEY` | random per process | Set it, or tokens become invalid on restart |
| `JWT_ACCESS_MINUTES` | `30` | Access-token lifetime |
| `MAX_UPLOAD_MB` | `25` | Request size limit |
| `BULK_WORKERS` | `4` | Thread-pool size for `/parse/bulk` |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | For `cv-parser-api` |

## Tests

```bash
pip install -e ".[dev]"
ruff check . && pytest -q
```

There are 28 tests:
- tokenizer and matching rules: whole words, case-sensitive short names, aliases, dedupe
- extraction from generated DOCX and PDF files, RTF and Latin-1 text
- ZIP expansion and per-file error isolation in bulk parsing
- the API: hashed passwords, auth failures, single and bulk parsing
- the CLI

CI runs them on Python 3.10 and 3.12.

## Project layout

```text
cv_parser/
  extract.py      text extraction per format
  taxonomy.py     taxonomy loading, alias handling, n-gram matcher
  parser.py       contacts + skills -> ParsedResume
  bulk.py         concurrent parsing, ZIP expansion with size/count limits
  api.py          Flask app factory, JWT auth, SQLAlchemy user store
  __main__.py     CLI
  data/           skills.csv.gz (taxonomy), aliases.json
scripts/build_taxonomy.py   rebuilds skills.csv.gz from the original MySQL dump
examples/, tests/
```

## History and limitations

Version 1 (2020) was a Flask + MySQL service with plain-text passwords and per-line scanning of the whole taxonomy. Version 2 is a rewrite with the same goal: a reusable package, a hash-indexed matcher, hashed passwords, SQLite by default, tests and CI. For a newer take with evaluation metrics and an MCP server, see [JobFit](https://github.com/siva-jega/jobfit-ai).

- The 2020 taxonomy has gaps, including FastAPI, LangChain and Terraform. It contains the role "PostgreSQL DBA" but lacks a standalone "PostgreSQL" skill. Generic terms such as "Languages" and "Pipelines" can cause false positives.
- Legacy `.doc` (Word 97–2003) files aren't supported. Convert them to `.docx` first.
- Names and work history aren't extracted.

## License

[MIT](LICENSE)
