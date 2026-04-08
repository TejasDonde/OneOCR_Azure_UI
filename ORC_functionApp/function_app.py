
import azure.functions as func
import json
import logging
import traceback

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

logger = logging.getLogger(__name__)

# Common CORS headers
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, x-functions-key",
    "Content-Type": "application/json"
}


# ─────────────────────────────────────────────────────────────
# EXTRACT ENDPOINT
# ─────────────────────────────────────────────────────────────

@app.route(route="extract", methods=["POST", "OPTIONS"])
async def extract(req: func.HttpRequest) -> func.HttpResponse:

    # Handle CORS preflight
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=200, headers=CORS_HEADERS)

    # Lazy imports
    from shared.validators import validate_request
    from shared.pdf_utils import download_pdf
    from extractors.simple import extract_simple
    from extractors.docling import extract_docling
    from extractors.vision import extract_vision
    from services.gpt import call_gpt

    logger.info("Received request to /api/extract")

    # ── 1. Parse body ────────────────────────────────────────
    try:
        body = req.get_json()
    except ValueError:
        return _error(400, "INVALID_REQUEST", "Request body must be valid JSON.")

    # ── 2. Validate ──────────────────────────────────────────
    validation_error = validate_request(body)
    if validation_error:
        return _error(400, "INVALID_REQUEST", validation_error)

    pdf_url         = body["pdf_url"]
    extraction_type = int(body["extraction_type"])
    schema          = body["schema"]

    # ── 3. Download PDF ──────────────────────────────────────
    try:
        pdf_bytes = await download_pdf(pdf_url)
    except ValueError as e:
        return _error(400, "PDF_UNREACHABLE", str(e))
    except Exception:
        return _error(500, "PDF_DOWNLOAD_ERROR", traceback.format_exc())

    # ── 4. Extract ───────────────────────────────────────────
    try:
        if extraction_type == 1:
            extracted = await extract_simple(pdf_bytes)

        elif extraction_type == 2:
            extracted = await extract_docling(pdf_url)

        elif extraction_type == 3:
            result = await extract_vision(pdf_bytes, schema)
            return _success(extraction_type, result)

        else:
            return _error(400, "INVALID_REQUEST", "Invalid extraction_type.")

    except ConnectionError as e:
        return _error(502, "DOCLING_UNREACHABLE", str(e))
    except Exception:
        return _error(500, "EXTRACTION_ERROR", traceback.format_exc())

    # ── 5. GPT ───────────────────────────────────────────────
    try:
        result = await call_gpt(extracted_text=extracted, schema=schema)
    except Exception:
        return _error(500, "GPT_ERROR", traceback.format_exc())

    return _success(extraction_type, result)


# ─────────────────────────────────────────────────────────────
# UPLOAD ENDPOINT
# ─────────────────────────────────────────────────────────────

@app.route(route="upload", methods=["POST", "OPTIONS"])
async def upload_pdf(req: func.HttpRequest) -> func.HttpResponse:

    # Handle CORS preflight
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=200, headers=CORS_HEADERS)

    try:
        import os
        import uuid
        from datetime import datetime, timedelta, timezone
        from azure.storage.blob import (
            BlobServiceClient,
            generate_blob_sas,
            BlobSasPermissions,
        )

        # ── Read PDF ─────────────────────────────────────────
        pdf_bytes = req.get_body()

        if not pdf_bytes:
            return _error(400, "NO_FILE", "No file received.")

        if not pdf_bytes.startswith(b"%PDF"):
            return _error(400, "INVALID_FILE", "Uploaded file is not a valid PDF.")

        if len(pdf_bytes) > 50 * 1024 * 1024:
            return _error(400, "FILE_TOO_LARGE", "PDF must be under 50 MB.")

        # ── Config ───────────────────────────────────────────
        connection_string = os.environ["AZURE_STORAGE_CONNECTION_STRING"]
        container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "uploads")

        # ── Upload ───────────────────────────────────────────
        blob_name = f"{uuid.uuid4()}.pdf"

        client = BlobServiceClient.from_connection_string(connection_string)

        try:
            client.get_container_client(container_name).create_container()
        except Exception:
            pass

        blob_client = client.get_blob_client(container=container_name, blob=blob_name)
        blob_client.upload_blob(pdf_bytes, overwrite=True)

        logger.info(f"Uploaded PDF: {blob_name}")

        # ── Generate SAS ─────────────────────────────────────
        sas_token = generate_blob_sas(
            account_name=client.account_name,
            container_name=container_name,
            blob_name=blob_name,
            account_key=client.credential.account_key,
            permission=BlobSasPermissions(read=True),
            expiry=datetime.now(timezone.utc) + timedelta(hours=2),
        )

        sas_url = (
            f"https://{client.account_name}.blob.core.windows.net"
            f"/{container_name}/{blob_name}?{sas_token}"
        )

        return func.HttpResponse(
            json.dumps({"status": "success", "pdf_url": sas_url}),
            status_code=200,
            headers=CORS_HEADERS
        )

    except KeyError as e:
        return _error(500, "CONFIG_ERROR", f"Missing environment variable: {e}")

    except Exception:
        logger.error(traceback.format_exc())
        return _error(500, "UPLOAD_ERROR", "Upload failed.")


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def _success(extraction_type: int, data: dict) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps({
            "status": "success",
            "extraction_type": extraction_type,
            "data": data
        }),
        status_code=200,
        headers=CORS_HEADERS
    )


def _error(status: int, code: str, message: str) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps({
            "status": "error",
            "code": code,
            "message": message
        }),
        status_code=status,
        headers=CORS_HEADERS
    )