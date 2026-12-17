from django.http import HttpResponse
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .services import compare_smartphones


def smartphone_demo_view(request):
    query = request.GET.get("q", "").strip().lower()
    items = compare_smartphones()
    if query:
        items = [
            item for item in items
            if query in item["name"].lower() or query in item["verdict"].lower()
        ]

    # If called via HTMX, return just the comparison cards fragment
    if request.headers.get("HX-Request"):
        rows_html = "".join(
            f"""
            <div class="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
              <div class="flex items-center justify-between gap-2">
                <h2 class="font-semibold text-slate-900">{i['name']}</h2>
                <span class="rounded bg-emerald-100 px-2 py-0.5 text-xs font-medium text-emerald-800">{i['verdict']}</span>
              </div>
              <p class="mt-1 text-sm text-slate-700">Price: <strong>৳{i['price_bdt']:,}</strong> · Weighted Score: <strong>{i['weighted_score']}</strong> ({i['review_count']} reviews)</p>
              <p class="mt-1 text-xs text-slate-600">{i['reason']}</p>
              {"<p class='mt-1 text-xs text-amber-700'>Sponsored listing (does not affect score or verdict)</p>" if i["is_sponsored"] else ""}
            </div>
            """
            for i in items
        ) or "<p class='text-sm text-slate-500'>No matching smartphones found.</p>"
        return HttpResponse(rows_html)

    return render(request, "catalog/smartphone_demo.html", {"items": items, "query": query})


@api_view(["GET"])
def api_smartphone_comparison(request):
    data = compare_smartphones()
    return Response({"category": "smartphones", "count": len(data), "results": data})