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