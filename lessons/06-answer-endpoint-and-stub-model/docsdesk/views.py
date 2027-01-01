import json
import logging

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .ai import build_adapter
from .ai.adapter import ModelError
from .ai.budget import BudgetExceeded
from .answering import answer_question
from .ingest import UploadRejected, ingest_document
from .models import Chunk, Customer

logger = logging.getLogger(__name__)
MAX_QUESTION_CHARS = 500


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


@csrf_exempt  # a public chat call carries a customer key, not a cookie; origin rules come with the widget (lecture 3.7)
@require_POST
def ask(request):
    customer = Customer.objects.filter(public_key=request.headers.get("X-Customer-Key", "")).first()
    if customer is None:
        return json_error("Not found.", 404)
    try:
        payload = json.loads(request.body or b"{}")
        question = payload["question"].strip()
    except (ValueError, KeyError, AttributeError):
        return json_error('Send JSON like {"question": "..."}.', 400)
    if not question or len(question) > MAX_QUESTION_CHARS:
        return json_error(f"The question must be 1 to {MAX_QUESTION_CHARS} characters.", 400)
    try:
        answer = answer_question(customer, question, build_adapter(), str(payload.get("visitor", "")))
    except BudgetExceeded:
        return json_error("This run reached its token cap.", 429)
    except ModelError:
        return json_error("The model could not answer. Try again later.", 502)
    chunks = Chunk.objects.for_customer(customer).filter(pk__in=answer.cited_chunk_ids).select_related("document")
    citations = [{"chunk_id": c.pk, "document": c.document.title, "text": c.text} for c in chunks.order_by("pk")]
    return JsonResponse({"answer": answer.text, "citations": citations, "flagged": answer.flagged})
