#  OneOCR — Intelligent Document Extraction System

## Overview

**OneOCR** is a full-stack AI-powered system that extracts structured data from any PDF document — regardless of format or complexity.

It supports multiple extraction strategies and returns clean, schema-driven JSON output using **Azure + GPT-4o**.

---

## Key Features

* 📄 Works with **any PDF** (digital, scanned, complex layouts)
*  **3 Extraction Modes**

  * **Mode 1** — Direct text extraction (fast)
  * **Mode 2** — Docling (AI structural parsing via container)
  * **Mode 3** — Vision (GPT-4o image-based extraction)
*  **Custom schema support** (user-defined fields)
*  Fully deployed on **Azure (serverless + container apps)**
*  Secure file handling using **SAS URLs**

---

##  Architecture

```
Frontend (Azure Web App)
        ↓
Azure Function App (API)
        ↓
Azure Container App (Docling)
        ↓
Azure OpenAI (GPT-4o)
        ↓
Structured JSON Output
```

---

##  API Usage

### Endpoint

```
POST /api/extract
```

---

### Request Example

```json
{
  "pdf_url": "https://<storage>.blob.core.windows.net/uploads/file.pdf?<sas>",
  "extraction_type": 2,
  "schema": {
    "vendor_name": "string",
    "invoice_number": "string",
    "invoice_date": "string",
    "total_amount": "number"
  }
}
```

---

### Response Example

```json
{
  "status": "success",
  "extraction_type": 2,
  "data": {
    "vendor_name": "ABC Pvt Ltd",
    "invoice_number": "INV-1023",
    "invoice_date": "2024-01-15",
    "total_amount": 4500
  }
}
```

---

##  Extraction Modes

| Mode | Description               | Best For                |
| ---- | ------------------------- | ----------------------- |
| 1    | Direct text extraction    | Simple digital PDFs     |
| 2    | Docling (container-based) | Complex layouts, tables |
| 3    | Vision (GPT-4o)           | Scanned / image PDFs    |

---

##  Tech Stack

* **Frontend:** HTML, JavaScript
* **Backend:** Azure Functions (Python)
* **Container Service:** FastAPI (Docling)
* **AI Layer:** Azure OpenAI (GPT-4o)
* **Storage:** Azure Blob Storage
* **Deployment:** Azure Web App + Function App + Container App

---

##  Environment Variables

Set these in Azure:

```
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_API_KEY
AZURE_OPENAI_DEPLOYMENT_NAME
AZURE_STORAGE_CONNECTION_STRING
AZURE_STORAGE_CONTAINER
DOCLING_CONTAINER_URL
DOCLING_API_KEY (optional)
```

---

##  Deployment

### 1. Function App

```
func azure functionapp publish <app-name>
```

---

### 2. Container App

* Build & push Docker image to ACR
* Configure:

  * Port: 8000
  * Min replicas: 1
  * Ingress: Enabled

---

### 3. Web App (UI)

* Deploy static files via ZIP
* Update API config in `index.html`

---

## Important Notes

*  Do NOT expose API keys in frontend
*  Use fresh SAS URLs (expiry: 2 hours)
*  Container App must be running (min replicas = 1)

---

##  Use Cases

* Invoice data extraction
* Contract parsing
* Purchase order automation
* Healthcare document processing
* Logistics & shipment docs

---

##  Project Highlights

* Built a **production-ready AI document pipeline**
* Integrated **serverless + container microservices**
* Designed **schema-driven extraction system**
* Implemented **multi-mode intelligent processing**

---

##  Interview Summary

> Built an end-to-end AI-powered document extraction system using Azure Functions, Container Apps, and GPT-4o, capable of processing any PDF format and returning structured data based on dynamic schemas.

---

##  Author

**Tejas Donde**

---

##  Future Improvements

* Authentication (Azure AD)
* Async processing (Durable Functions)
* Dashboard for extraction history
* CI/CD pipeline (GitHub Actions)

---
## UI Screenshot
<img width="954" height="447" alt="image" src="https://github.com/user-attachments/assets/ea5ba348-9796-4581-a52b-b14ed9dafde3" />

