from django.shortcuts import get_object_or_404, render
from .models import TreatmentGroup, TreatmentSubTopic


def treatment_group(request, group_key):
    group = get_object_or_404(TreatmentGroup.objects.prefetch_related("sub_topics"), key=group_key)
    all_groups = TreatmentGroup.objects.all()
    return render(request, "treatments/group.html", {"group": group, "all_groups": all_groups})


def treatment_detail(request, group_key, slug):
    topic = get_object_or_404(TreatmentSubTopic.objects.select_related("group"), group__key=group_key, slug=slug)
    siblings = topic.group.sub_topics.all()
    return render(request, "treatments/detail.html", {"topic": topic, "siblings": siblings})
