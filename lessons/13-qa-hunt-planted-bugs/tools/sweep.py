"""Print the threshold sweep on the golden set: python tools/sweep.py   (offline, in-memory database, stub model)."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")

import django  # noqa: E402

django.setup()
from django.core.management import call_command  # noqa: E402

call_command("migrate", verbosity=0)

from docsdesk.models import Customer  # noqa: E402
from docsdesk.quality import load_cases, sweep  # noqa: E402
from tests.conftest import HARBOR_DOC, PINE_DOC, make_document  # noqa: E402


def main() -> int:
    harbor = Customer.objects.create(name="Harbor Cafe", monthly_budget_cents=500)
    make_document(harbor, "Harbor Cafe help", HARBOR_DOC)
    pine = Customer.objects.create(name="Pine Street Clinic", monthly_budget_cents=500)
    make_document(pine, "Pine Street help", PINE_DOC)
    print("threshold  correct answers  false answers  false refusals")
    for threshold, report in sweep({"harbor": harbor, "pine": pine}, load_cases(), [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]):
        print(
            f"{threshold:<10} {report.correct_answers:<16} {len(report.false_answers):<14} {len(report.false_refusals)}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
