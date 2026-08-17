.PHONY: install forecast validate clean help

help:
	@echo "RetailCast India 28-Day Forecast Pipeline"
	@echo ""
	@echo "Commands:"
	@echo "  make install     - Install Python dependencies"
	@echo "  make forecast    - Generate submission.csv (main command)"
	@echo "  make validate    - Validate submission.csv format"
	@echo "  make clean       - Remove generated submission.csv"
	@echo "  make help        - Show this help message"
	@echo ""
	@echo "Quick start: make install && make forecast"

install:
	pip install -r requirements.txt

forecast:
	python3 src/forecast.py

validate:
	python3 src/validate_format.py --submission submission.csv --sample data/raw/sample_submission.csv

clean:
	rm -f submission.csv
