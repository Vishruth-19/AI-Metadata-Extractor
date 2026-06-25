# AI Legal Metadata Extraction Engine

## Project Description
This project delivers an automated, production-ready pipeline designed to extract structured metadata from unstructured legal rental agreements. The system handles multimodal input format variations, processing text-based configurations (DOCX, PDF) as well as scanned document images (PNG). It encapsulates the analytical extraction layer within a RESTful web service built with FastAPI and provides an interactive web application dashboard implemented via Streamlit.


## Key Features
* Multimodal Document Routing: Automatic format detection utilizing specific text parsers for document streams and base64-encoding vision processing for document images.

* Context-Aware Prompt Engineering: Targeted instruction architectures that guide the Large Language Model to resolve strict legal edge cases, separate monthly rent obligations from large upfront security deposits, compute relative termination parameters, and convert variable time expressions into standardized days.

* Algorithmic Evaluation Pipeline: Automated performance metrics compilation that evaluates target classifications against a designated CSV ground-truth file using date-normalization formatting and Levenshtein distance computations for text matching.


## Project Architecture and Components
* `app.py`: The RESTful application service configuration mapping the API router endpoint (POST /extract/) and managing multi-part file payloads.
* `extractor.py`: Core orchestration module containing extraction constraints, structured system prompts, and the API interface with OpenRouter.
* `processor.py`: Document parsing utilities housing the underlying input/output text stream readers and serialization helper methods.
* `evaluate.py`: Validation pipeline executing batch validation metrics across local file repositories to determine final field-level extraction recall scores.
* `ui.py`: Interactive frontend dashboard implementation providing end-user upload controls and visual presentation panels.
* `run.py`: Multi-process process controller used to initialize and tear down the backend API service and the user dashboard interface concurrently.
* `requirements.txt`: Standardized dependency configuration file for environment replication.


## Prerequisites and Installation

1. Clone or extract the project workspace into your local development environment.

2. Open a terminal session in the project root directory and initialize a virtual environment:
    ```bash
    python -m venv venv
    ```

Activate the virtual environment workspace:
* **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
* **Windows (CMD):** `.\venv\Scripts\activate.bat`
* **Mac/Linux:** `source venv/bin/activate`

3. Install the required module dependencies using the configuration file:
    ```bash
    pip install -r requirements.txt
    ```

## Environment Configuration
The processing engine requires operational access keys to run evaluations. Create a text file named .env in the absolute root directory of your workspace and specify your credentials exactly as shown below
    OPENROUTER_API_KEY = your_actual_openrouter_api_key_here

## Operating Instructions

* Running Individual Services Separately: 
If you prefer to debug components individually across isolated terminals:
To run the REST API service standalone:
    ```bash
    uvicorn app:app --reload --port 8000
    ```
The interactive API explorer and documentation panel can be accessed at http://127.0.0.1:8000/docs.

To run the Streamlit user interface service standalone:
    ```bash
    streamlit run ui.py
    ```

* Launching the Complete Application Stack: To activate both services simultaneously using the process controller, run the following script execution:
    ```bash
    python run.py
    ```
The FastAPI backend engine will serve connections at: http://127.0.0.1:8000
The Streamlit interface service will resolve and launch at: http://localhost:8501

## Performance Evaluation and Metrics Validation:
The implementation incorporates a dedicated analytics script to benchmark extraction quality against standard evaluation datasets.

Verification Rules
* Absolute matching for standardized numeric structures (Agreement Values).
* Chronological normalization to a unified format (YYYY-MM-DD) prior to validating chronological     fields.
* Fuzzy string matching using a 0.80 Levenshtein sequence similarity threshold for party identity names to account for minor character drops, typographical inconsistencies, or missing prefixes.

## Executing Evaluation Metrics:
To compile batch validation performance data across the designated test folders, execute the script command:
    ```bash
    python evaluate.py
    ```

The application will print comprehensive field-by-field performance outputs to the console window and serialize individual granular classifications into an export record named predictions.csv.

```text
--- Evaluation Results ---
Agreement Value Recall: 1.00
Agreement Start Date Recall: 0.75
Agreement End Date Recall: 1.00
Renewal Notice (Days) Recall: 1.00
Party One Recall: 1.00
Party Two Recall: 1.00
```
