from django.http import JsonResponse


async def health_check(request):
    return JsonResponse({'status': 'ok', 'uptime': 'healthy'})
