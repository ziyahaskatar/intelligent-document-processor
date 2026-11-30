# Intelligent Document Processor

An end-to-end automated document ingestion, structured AI extraction, and conditional routing pipeline built with **FastAPI**, **SQLite**, **Google Gemini**, and **n8n**.

## Architecture

```mermaid
flowchart LR
    A[n8n Form Trigger] -->|PDF Binary| B[POST /documents/upload]
    B -->|Extract Text & Save| C[(SQLite: document_records)]
    B -->|Returns document_id| D[POST /documents/:id/analyze]
    D -->|Structured Prompt| E[Gemini API]
    E -->|JSON: sender, category, amount, urgency, summary| C
    D -->|Analysis Payload| F{n8n Router: urgency == 'Yüksek'?}
    F -->|True| G[Urgent Approval Queue]
    F -->|False| H[Standard Archive Queue]
```

## Key Features

* **Decoupled Backend Service:** Core document parsing, persistence, and LLM extraction logic live inside an independent FastAPI service rather than being tightly coupled to low-code nodes.
* **Structured LLM Extraction:** Uses the `google-genai` SDK (`gemini-3.5-flash-lite`) with strict JSON schema enforcement to extract `sender`, `category`, `amount`, `urgency`, and `summary` fields from raw PDF text.
* **API Key Security:** Protects all CRUD and processing endpoints via custom `x-api-key` header validation.
* **Automated Workflow Orchestration:** Includes an exportable n8n workflow (`n8n_workflow.json`) that handles file submission, chains dynamic API calls (`upload` $\rightarrow$ `analyze`), and routes records based on urgency level.

## Tech Stack

* **Backend:** Python, FastAPI, Uvicorn, Pydantic
* **Database:** SQLite, SQLAlchemy ORM
* **AI & Parsing:** Google GenAI SDK (`gemini-3.5-flash-lite`), `pypdf`
* **Orchestration:** n8n

## API Endpoints

All endpoints require the `x-api-key` header.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/documents/upload` | Uploads a PDF file, extracts raw text, and creates a `document_records` entry. |
| `POST` | `/documents/{document_id}/analyze` | Runs Gemini structured extraction on the stored text and updates the record. |
| `GET` | `/documents` | Lists all stored documents and their extracted metadata. |
| `POST` | `/documents` | Manually creates a structured document record. |
| `DELETE` | `/documents/{document_id}` | Deletes a specific record by ID. |

## Local Setup

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone [https://github.com/](https://github.com/)ziyahaskatar/intelligent-document-processor.git
   cd intelligent-document-processor
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_google_ai_studio_api_key
   ```

4. **Start the FastAPI server:**
   ```bash
   uvicorn main:app --reload
   ```
   Interactive Swagger documentation is available at `http://127.0.0.1:8000/docs`.

5. **Import the n8n workflow (Optional):**
   Start n8n locally (`npx n8n`), create a new workflow, select **Import from File**, and load `n8n_workflow.json`. Sample PDFs are provided in the `samples/` directory.ssor