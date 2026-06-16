# ORKG Contribution Export

FastAPI service for retrieving the contributions of an ORKG paper and exporting
their properties to a JSON file.

The exported file has this structure:

```json
[
  {
    "paper_title": "Paper title",
    "paper_id": "R1000",
    "contributions": [
      {
        "contribution_id": "R282419",
        "Property label": "Property value",
        "Another property": "Another value"
      }
    ]
  }
]
```

Each dictionary inside `contributions` represents one ORKG contribution. The
`contribution_id` key identifies the contribution, and the other keys are the
property labels retrieved with SPARQL.

## Requirements

- Internet access to query ORKG.
- `uv`, to install Python and the project dependencies.
- Python `3.14`, as required by `pyproject.toml`.

## Install uv

Check whether `uv` is already installed:

```bash
uv --version
```

If the command is not found, install `uv`.

On Linux or macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

If `curl` is not available:

```bash
wget -qO- https://astral.sh/uv/install.sh | sh
```

On Windows PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen the terminal after installation, then verify:

```bash
uv --version
```

Official uv documentation:

```txt
https://docs.astral.sh/uv/getting-started/installation/
```

## Install the Project

From the project directory:

```bash
git clone https://github.com/jeanpetitY/orkg_export
cd orkg_export
```

Install Python `3.14` if needed:

```bash
uv python install 3.14
```

Install the dependencies:

```bash
uv sync
```

This command creates or updates the `.venv` virtual environment with the
dependencies declared in `pyproject.toml`.

## Optional Configuration

The project works without a `.env` file, using these default values:

```env
API_HOST=0.0.0.0
API_PORT=8003
ORKG_API_ENDPOINT=https://orkg.org/api
ORKG_SPARQL_ENDPOINT=https://orkg.org/triplestore
```

To override a value, copy the example environment file:

```bash
cp .example.env .env
```

Then edit `.env`:

```env
API_HOST=127.0.0.1
API_PORT=8003
ORKG_API_ENDPOINT=https://orkg.org/api
ORKG_SPARQL_ENDPOINT=https://orkg.org/triplestore
```

## Run the API

```bash
uv run python main.py
```

By default, the API listens on:

```txt
http://localhost:8003
```

The Swagger documentation is available at:

```txt
http://localhost:8003/docs
```

## Available Endpoints

### List the Contributions of a Paper

```txt
GET /contribution/paper/{paper_id}
```

Example:

```bash
curl http://localhost:8003/contribution/paper/R1000
```

This endpoint returns the contributions declared in the ORKG paper record, with
their `id` and `label`.

### Export Contributions to JSON

```txt
GET /contribution/paper/{paper_id}/export
```

Example:

```bash
curl -OJ http://localhost:8003/contribution/paper/R1000/export
```

This endpoint:

1. retrieves the paper from the ORKG API;
2. reads the paper contributions;
3. queries the ORKG triplestore with SPARQL for each contribution;
4. converts property labels into JSON keys;
5. writes the file into the `data/` directory;
6. returns the JSON file as a download.

The generated file is named:

```txt
data/paper_{paper_id}_contributions.json
```

Example:

```txt
data/paper_R1000_contributions.json
```

## SPARQL Query

For each contribution, the project runs a query like this:

```sparql
PREFIX orkg: <http://orkg.org/orkg/resource/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {
  orkg:R1000 ?property ?value .
  FILTER(?property != rdf:type && ?property != rdfs:label)
  OPTIONAL { ?property rdfs:label ?propertyLabel . }
  OPTIONAL { ?value rdfs:label ?valueLabel . }
}
ORDER BY ?propertyLabel ?valueLabel ?value
```

In the code, `R1000` is replaced by the actual contribution id.

## Output Example

```json
[
  {
    "paper_title": "",
    "paper_id": "R1000",
    "contributions": [
      {
        "contribution_id": "R282419",
        "City": "Sarawak",
        "FirstAuthor": "Abdullah  Samsuri",
        "GeographicalRegion": "Southeast Asia",
        "Methods": "Direct Comparison to a Reference Period",
        "StudyStartDate": "2020-03-14",
        "StudyEndDate": "2020-04-14",
        "country": "Malaysia"
      }
    ]
  }
]
```

If the same property appears multiple times in one contribution, its value is
exported as a list.

## Check the Code

Quick compilation check:

```bash
uv run python -m py_compile main.py src/app.py src/utils/runtime.py src/core/config.py src/routers/contribution.py src/helper/client.py
```

Test the export directly from Python:

```bash
uv run python -c "from src.helper.client import ORKGClient; data = ORKGClient().export_paper_contributions('R1000'); print(data[0]['paper_id'], len(data[0]['contributions']))"
```

## Troubleshooting

If `uv` is not found after installation, close and reopen the terminal.

If the server does not start because the port is already in use, change the port:

```bash
API_PORT=8004 uv run python main.py
```

If the export fails with an ORKG or SPARQL error, check that:

- the `paper_id` exists in ORKG;
- the machine has internet access;
- `ORKG_API_ENDPOINT` and `ORKG_SPARQL_ENDPOINT` point to the same ORKG instance.
