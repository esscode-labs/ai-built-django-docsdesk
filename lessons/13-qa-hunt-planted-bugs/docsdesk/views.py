import json
import logging
from pathlib import Path

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from .ai import build_adapter
from .ai.adapter import ModelError
from .ai.budget import BudgetExceeded
from .answering import NO_SOURCE_TEXT, answer_question
from .ingest import UploadRejected, ingest_document
from .keys import hash_secret, secret_matches
from .models import Answer, Chunk, Customer
from .origin import origin_allowed
from .ratelimit import allow_request
from .usage import CapReached

logger = logging.getLogger(__name__)
MAX_QUESTION_CHARS = 500
WIDGET_JS = Path(__file__).resolve().parent / "widget" / "widget.js"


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
        {
            "document": document.pk,
            "title": document.title,
            "chunks": document.chunks.count(),
            "status": document.status,
        },
        status=201,
    )


def with_cors(response, origin):
    """Let the browser page read the reply: echo ONE allowed origin, never "*", and never allow credentials."""
    if origin:
        response["Access-Control-Allow-Origin"] = origin
        response["Vary"] = "Origin"
    return response


def serve_question(request, customer):
    """The one path for a question: origin check, rate limit, then the answer. Shared by both entry points."""
    origin = request.headers.get("Origin")
    if origin is not None and not origin_allowed(customer, origin):
        return json_error("This page is not allowed to use the assistant.", 403)  # no CORS headers on a refusal
    if not allow_request(customer, request.META.get("REMOTE_ADDR", "")):
        response = json_error("Too many questions. Try again in a minute.", 429)
        response["Retry-After"] = "60"
        return with_cors(response, origin)
    try:
        payload = json.loads(request.body or b"{}")
        question = payload["question"].strip()
    except (ValueError, KeyError, AttributeError):
        return with_cors(json_error('Send JSON like {"question": "..."}.', 400), origin)
    if not question or len(question) > MAX_QUESTION_CHARS:
        return with_cors(json_error(f"The question must be 1 to {MAX_QUESTION_CHARS} characters.", 400), origin)
    try:
        answer = answer_question(customer, question, build_adapter(), str(payload.get("visitor", "")))
    except BudgetExceeded:
        return with_cors(json_error("This run reached its token cap.", 429), origin)
    except CapReached:  # the same words for both caps: a visitor learns nothing about budgets
        return with_cors(json_error("This assistant has reached its monthly limit.", 429), origin)
    except ModelError:
        return with_cors(json_error("The model could not answer. Try again later.", 502), origin)
    chunks = Chunk.objects.for_customer(customer).filter(pk__in=answer.cited_chunk_ids).select_related("document")
    citations = [{"chunk_id": c.pk, "document": c.document.title, "text": c.text} for c in chunks.order_by("pk")]
    return with_cors(JsonResponse({"answer": answer.text, "citations": citations, "flagged": answer.flagged}), origin)


@csrf_exempt  # no cookie or session is used here, so there is no ambient login for another site to ride on
@require_POST
def ask(request):
    """Server-to-server and tests: the customer key comes in a header."""
    customer = Customer.objects.filter(public_key=request.headers.get("X-Customer-Key", "")).first()
    if customer is None:
        return json_error("Not found.", 404)
    return serve_question(request, customer)


@csrf_exempt  # same reason: the public key in the path names the customer and grants nothing but "ask"
@require_http_methods(["POST", "OPTIONS"])
def widget_ask(request, key):
    """The embedded widget: the key is in the path, so the browser's preflight request can be answered too."""
    customer = Customer.objects.filter(public_key=key).first()
    if customer is None:
        return json_error("Not found.", 404)
    if request.method == "OPTIONS":
        origin = request.headers.get("Origin", "")
        if not origin_allowed(customer, origin):
            return json_error("This page is not allowed to use the assistant.", 403)
        response = with_cors(HttpResponse(status=204), origin)
        response["Access-Control-Allow-Methods"] = "POST"
        response["Access-Control-Allow-Headers"] = "Content-Type"
        response["Access-Control-Max-Age"] = "600"
        return response
    return serve_question(request, customer)


def widget_js(request):
    """The script the customer pastes into a page. It holds no secret; see docsdesk/widget/widget.js."""
    response = HttpResponse(WIDGET_JS.read_text(), content_type="application/javascript")
    response["Cache-Control"] = "public, max-age=300"
    return response


@require_http_methods(["GET"])
def unanswered_questions(request):
    """Management read, for an owner or a server. It needs the SECRET key; the public widget key opens nothing here."""
    secret = request.headers.get("X-Secret-Key", "")
    customer = Customer.objects.filter(secret_hash=hash_secret(secret)).first() if secret else None
    if customer is None or not secret_matches(secret, customer.secret_hash):
        return json_error("Not found.", 404)
    rows = Answer.objects.for_customer(customer).filter(text=NO_SOURCE_TEXT).order_by("-pk")[:50]
    return JsonResponse({"unanswered": [{"id": a.pk, "question": a.question} for a in rows]})
