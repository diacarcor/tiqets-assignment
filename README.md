# Tiqets Assignment

A command line tool that validates and processes ticket orders and barcodes data from CSV files, then writes aggregated results to an output CSV.

## What it does

1. Validates that input files exist, are in CSV format, and contain the required columns
2. Detects duplicate barcodes and orders without barcodes, logging warnings for each
3. Queries orders by customer with their associated barcodes and writes the results to an output CSV file
4. Reports the top 5 customers by ticket volume and counts unused barcodes

## Requirements

Python 3.x and the packages listed in `requirements.txt`. The main dependency is DuckDB, which is used to query the CSV files.

## Setup

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python -m src.main --barcodes <barcodes.csv> --orders <orders.csv> --output <output.csv>
```

Example:

```bash
python -m src.main --barcodes data/barcodes.csv --orders data/orders.csv --output output.csv
```

## Input format

Orders file (`order_id`, `customer_id`):

```
order_id,customer_id
1,10
2,11
```

Barcodes file (`barcode`, `order_id`):

```
barcode,order_id
11111111111,1
11111111112,2
```

## Output format

The output CSV contains one row per order with the list of barcodes as a JSON array:

```
customer_id,order_id,barcodes_ids
10,1,"[""11111111111""]"
11,2,"[""11111111112""]"
```

## Running tests

```bash
pytest
```

To generate a coverage report:

```bash
pytest --cov=src --cov-report=html
```

## Archictecture

### Sequence diagram
![Sequence Diagram](/docs/architecture/sequence_diagram.png)

### Data Model
Model representing how I would store this in a SQL database

![Data Model](/docs/architecture/data_model.png)

## Deployment Plan

### Context

As this is a stateless CLI batch-processing tool, there is no web server, no persistent database, and no network services. It is a single-run job.
It can be made deployable in any environment via Docker, with a CI/CD pipeline to run tests and build the image.
---

### Approach

#### 1. `Dockerfile`

A minimal multi-stage build:

- **Stage 1 (builder):** Install dependencies into a venv
- **Stage 2 (runtime):** Copy only the venv + src, run as non-root user

```dockerfile
# Stage 1 — builder
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2 — runtime
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY src/ src/
RUN useradd --no-create-home appuser && chown -R appuser /app
USER appuser
ENTRYPOINT ["python", "-m", "src.main"]
```

Input/output files are mounted at runtime via `-v`, not baked into the image.

**Example run:**
```bash
docker build -t tiqets-assignment .
```

```bash
docker run --rm \
  -v $(pwd)/data:/data \
  tiqets-assignment \
  --orders /data/orders.csv \
  --barcodes /data/barcodes.csv \
  --output /data/output.csv
```

---
#### 2. `Makefile`

Convenience targets for local development and CI:

| Target | Description |
|--------|-------------|
| `make install` | Install dependencies into local venv |
| `make test` | Run pytest with coverage |
| `make lint` | Check formatting with black |
| `make build` | Build the Docker image |
| `make run` | Run the container with `data/` mounted |

```makefile
IMAGE_NAME = tiqets-assignment

install:
	pip install -r requirements.txt

test:
	pytest --cov=src --cov-report=term-missing

lint:
	black --check src/ tests/

build:
	docker build -t $(IMAGE_NAME) .

run:
	docker run --rm \
		-v $(PWD)/data:/data \
		$(IMAGE_NAME) \
		--orders /data/orders.csv \
		--barcodes /data/barcodes.csv \
		--output /data/output.csv
```