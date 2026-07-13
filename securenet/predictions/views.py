from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .ml_engine import DATASET_BY_MODULE, predict
from user.models import JournalPrediction


@login_required
@require_GET
def ml_predict_view(request):
	module = (request.GET.get("module") or "").strip().lower()
	journal_input = (request.GET.get("input") or "").strip()

	if module not in DATASET_BY_MODULE:
		return JsonResponse(
			{
				"ok": False,
				"error": "Invalid module. Use one of: tech, engineering, medical, management, arts, other.",
			},
			status=400,
		)

	if not journal_input:
		return JsonResponse({"ok": False, "error": "Input is required."}, status=400)

	try:
		result = predict(module, journal_input)
		# Save prediction to history
		JournalPrediction.objects.create(
			user=request.user,
			journal_url=journal_input,
			category=module,
			risk_score=result['risk_score'],
			verdict=result['verdict']
		)
	except Exception as exc:
		return JsonResponse({"ok": False, "error": str(exc)}, status=500)

	return JsonResponse({"ok": True, **result})
