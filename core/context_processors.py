from core.models import ClinicSettings
from treatments.models import TreatmentGroup


def clinic_context(request):
    return {
        "clinic": ClinicSettings.objects.first(),
        "treatment_groups": TreatmentGroup.objects.prefetch_related("sub_topics").all(),
    }