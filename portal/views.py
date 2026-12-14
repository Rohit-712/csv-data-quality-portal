import csv
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import content_disposition_header
from django.views.decorators.http import require_POST

from .models import Change, Dataset
from .quality import RULES, issues, parse


def owned(request):
    if not request.session.session_key:
        request.session.create()
    return Dataset.objects.filter(owner=request.session.session_key)


def home(request):
    datasets = owned(request).defer("rows", "original", "headers", "rules").order_by("-created")
    return render(request, "home.html", {"datasets": datasets})


def create(request, name, raw, sample=False):
    headers, rows = parse(raw)
    rules = [["required"] for _ in headers]
    if sample:
        rules[0].append("unique")
        rules[3].append("email")
    dataset = owned(request).create(owner=request.session.session_key, name=name,
                                    original=raw, headers=headers, rows=rows, rules=rules)
    return redirect("review", pk=dataset.pk)


@require_POST
def upload(request):
    file = request.FILES.get("file")
    try:
        if not file or not file.name.lower().endswith(".csv"):
            raise ValueError("Choose a .csv file to upload.")
        return create(request, file.name, file.read())
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("home")


@require_POST
def demo(request):
    path = Path(settings.BASE_DIR, "samples", "employee_directory.csv")
    return create(request, path.name, path.read_bytes(), sample=True)


def review(request, pk):
    data = get_object_or_404(owned(request).defer("original"), pk=pk)
    errors = issues(data.rows, data.rules)
    flagged = {r for r, _ in errors}
    only = request.GET.get("show") == "flagged"
    indices = sorted(flagged) if only else range(len(data.rows))
    page = Paginator(indices, 25).get_page(request.GET.get("page"))
    records = [(r + 1, [(value, errors.get((r, c), "")) for c, value in enumerate(data.rows[r])])
               for r in page.object_list]
    return render(request, "review.html", {
        "data": data, "records": records, "page": page, "only": only,
        "flagged": len(flagged), "clean": len(data.rows) - len(flagged),
        "score": round(100 * (len(data.rows) - len(flagged)) / len(data.rows), 1),
        "columns": zip(data.headers, data.rules), "options": RULES.items(),
        "history": data.changes.order_by("-id")[:50],
    })


def commit(data, version, **updates):
    return Dataset.objects.filter(pk=data.pk, version=version).update(version=version + 1, **updates)


def conflict():
    return HttpResponse("This dataset changed in another tab. Reload the review page and retry.", status=409)


@require_POST
@transaction.atomic
def edit(request, pk):
    data = get_object_or_404(owned(request).defer("original"), pk=pk)
    try:
        row = int(request.POST["row"]) - 1
        col = int(request.POST["column"])
        version = int(request.POST["version"])
        value = request.POST["value"]
        if not (0 <= row < len(data.rows) and 0 <= col < len(data.headers)):
            raise ValueError
    except (ValueError, KeyError):
        return HttpResponse("Invalid cell edit.", status=400)
    if version != data.version:
        return conflict()
    previous = data.rows[row][col]
    if previous != value:
        data.rows[row][col] = value
        if not commit(data, version, rows=data.rows):
            return conflict()
        Change.objects.create(dataset=data, row=row + 1, column=data.headers[col], before=previous, after=value)
        messages.success(request, "Correction saved. All records revalidated.")
    return redirect("review", pk=pk)


@require_POST
def rules(request, pk):
    data = get_object_or_404(owned(request).only("headers"), pk=pk)
    active = [request.POST.getlist(f"column_{i}") for i in range(len(data.headers))]
    if any(rule not in RULES for column in active for rule in column):
        return HttpResponse("Unknown rule.", status=400)
    try:
        version = int(request.POST["version"])
    except (KeyError, ValueError):
        return HttpResponse("Invalid version.", status=400)
    if not commit(data, version, rules=active):
        return conflict()
    messages.success(request, "Rules saved. All records revalidated.")
    return redirect("review", pk=pk)


def export(request, pk, kind):
    data = get_object_or_404(owned(request), pk=pk)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    if kind == "original":
        response.write(bytes(data.original))
    elif kind == "cleaned":
        if issues(data.rows, data.rules):
            messages.error(request, "Resolve flagged cells before exporting the cleaned CSV.")
            return redirect("review", pk=pk)
        writer = csv.writer(response)
        writer.writerow(data.headers)
        writer.writerows(data.rows)
    else:
        raise Http404
    response["Content-Disposition"] = content_disposition_header(True, f"{kind}_{data.name}")
    return response
