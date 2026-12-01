from django.http import HttpRequest, JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from azure_ocr import perform_azure_ocr


ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
}


@csrf_exempt
@require_POST
def azure_ocr(request: HttpRequest) -> JsonResponse:
    uploaded_file = request.FILES.get("file")

    if uploaded_file.content_type not in ALLOWED_TYPES:
        return JsonResponse(
            {"detail": "Only JPEG/PNG image files are allowed"},
            status=400,
        )

    try:
        result = perform_azure_ocr(
            uploaded_file.read(),
            uploaded_file.content_type,
        )
        extracted_text = result.get("analyzeResult", {}).get("content", "")
        return JsonResponse(
            {
                "status": "success",
                "filename": uploaded_file.name,
                "ocr_engine": "Azure Document Intelligence",
                "model": "prebuilt-read",
                "extracted_text": extracted_text,
                "azure_response": result,
            }
        )
    except Exception as error:
        return JsonResponse(
            {"detail": f"Azure OCR processing error: {error}"},
            status=502,
        )


urlpatterns = [
    path("api/ocr/azure", azure_ocr, name="azure-ocr"),
]
