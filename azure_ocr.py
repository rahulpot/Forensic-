
import os
import time
import requests

from dotenv import load_dotenv

load_dotenv()

AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT", "").rstrip("/")
AZURE_KEY = os.getenv("AZURE_KEY")

MODEL_ID = "prebuilt-read"
API_VERSION = "2024-11-30"


def perform_azure_ocr(image_bytes, content_type):

    if not AZURE_ENDPOINT or not AZURE_KEY:
        raise RuntimeError("Azure credentials are not configured")

    analyze_url = (
        f"{AZURE_ENDPOINT}/documentintelligence/"
        f"documentModels/{MODEL_ID}:analyze"
        f"?api-version={API_VERSION}"
    )

    headers = {
        "Ocp-Apim-Subscription-Key": AZURE_KEY,
        "Content-Type": content_type
    }

    response = requests.post(
        analyze_url,
        headers=headers,
        data=image_bytes,
        timeout=60
    )

    response.raise_for_status()

    operation_url = response.headers.get(
        "Operation-Location"
    )

    if not operation_url:
        raise RuntimeError(
            "Azure did not return Operation-Location"
        )

    result_headers = {
        "Ocp-Apim-Subscription-Key": AZURE_KEY
    }

    max_attempts = 60

    for attempt in range(max_attempts):

        result_response = requests.get(
            operation_url,
            headers=result_headers,
            timeout=30
        )

        result_response.raise_for_status()

        result = result_response.json()

        status = result.get("status")

        print(f"Azure OCR status: {status}")


        if status == "succeeded":
            return result

        if status == "failed":
            raise RuntimeError(
                f"Azure OCR failed: {result.get('error')}"
            )

        # -----------------------------------
        # STEP 7: Wait before next polling
        # -----------------------------------

        retry_after = result_response.headers.get(
            "Retry-After", "1"
        )

        try:
            wait_seconds = max(1, int(retry_after))
        except ValueError:
            wait_seconds = 1

        time.sleep(wait_seconds)

    raise TimeoutError(
        "Azure OCR processing timed out"
    )
