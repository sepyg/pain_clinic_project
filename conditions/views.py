from django.shortcuts import get_object_or_404, render
from .models import Condition


def condition_list(request):
    return render(request, "conditions/list.html", {"conditions": Condition.objects.all()})


def condition_detail(request, slug):
    condition = get_object_or_404(Condition, slug=slug)
    return render(request, "conditions/detail.html", {"condition": condition})
