# -*- coding: utf-8 -*-
"""AgroVision Bot - API və səhifə görünüşləri (views)."""
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import DetectionResult, RobotCommand


# ---------- Veb səhifə ----------
def index(request):
    """Əsas səhifə."""
    return render(request, "index.html")


# ---------- API ----------

@require_http_methods(["GET"])
def api_results(request):
    """Bütün detekt nəticələri (JSON)."""
    results = DetectionResult.objects.all().order_by("-created_at")[:50]
    data = [
        {
            "id": r.id,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "status": r.status,
            "total": r.total,
            "classes": json.loads(r.classes) if r.classes else [],
            "detections": json.loads(r.detections) if r.detections else [],
        }
        for r in results
    ]
    return JsonResponse({"results": data})


@require_http_methods(["GET"])
def api_latest(request):
    """Ən son detekt nəticəsi (JSON)."""
    r = DetectionResult.objects.order_by("-created_at").first()
    if not r:
        return JsonResponse({"result": None})
    return JsonResponse({
        "result": {
            "id": r.id,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "status": r.status,
            "total": r.total,
            "classes": json.loads(r.classes) if r.classes else [],
            "detections": json.loads(r.detections) if r.detections else [],
            "image": r.image.url if r.image else None,
        }
    })


@csrf_exempt
@require_http_methods(["POST"])
def api_add_result(request):
    """Robot-dan gələn detekt nəticəsini qeyd edir."""
    try:
        classes = request.POST.get("classes", "[]")
        detections = request.POST.get("detections", "[]")
        status = request.POST.get("status", "saglam")
        total = int(request.POST.get("total", 0))

        result = DetectionResult.objects.create(
            status=status,
            total=total,
            classes=classes,
            detections=detections,
        )
        return JsonResponse({"ok": True, "id": result.id})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def api_set_command(request):
    """Veb interfeysdən robota əmr göndərir."""
    cmd = request.POST.get("command", "")
    if not cmd:
        return JsonResponse({"ok": False, "error": "Əmr boşdur"}, status=400)

    RobotCommand.objects.create(command=cmd)
    return JsonResponse({"ok": True, "command": cmd})


@require_http_methods(["GET"])
def api_get_command(request):
    """Robot bu nöqtədən gözləyən əmri oxuyur."""
    pending = RobotCommand.objects.filter(executed=False).order_by("created_at").first()
    if not pending:
        return JsonResponse({"command": ""})

    pending.executed = True
    pending.save()
    return JsonResponse({"command": pending.command})
