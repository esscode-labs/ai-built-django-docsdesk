import logging

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .ingest import UploadRejected, ingest_document
from .models import Customer

logger = logging.getLogger(__name__)


def json_error(message: str, status: int) -> JsonResponse:
    return JsonResponse({"error": message}, status=status)


def customer_for_staff(request) -> Customer | None:
    """The customer comes from a membership row of the signed-in user. The posted key is only a choice among them."""
    key = request.POST.get("customer", "")
    return Customer.objects.filter(public_key=key, membership__user=request.user).first()


@require_POST
def upload_document(request):
    if not request.user.is_authenticated:
        return json_error("Sign in first.", 401)
    customer = customer_for_staff(request)
    if customer is None:
        return json_error(
            "Not found.", 404
        )  # the same answer for a customer that does not exist and one that is not yours
    upload = request.FILES.get("file")
    if upload is None:
        return json_error("Send a file in the field named file.", 400)
    try:
        document = ingest_document(customer, request.POST.get("title", ""), upload.name, upload.read())
    except UploadRejected as exc:
        return json_error(str(exc), 400)
    logger.info("upload customer=%s document=%s chunks=%s", customer.pk, document.pk, document.chunks.count())
    return JsonResponse(
        {"document": document.pk, "title": document.title, "chunks": document.chunks.count()}, status=201
    )
