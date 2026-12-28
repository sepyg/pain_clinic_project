from django.shortcuts import render
from .models import GalleryItem


def gallery_list(request):
    items = list(GalleryItem.objects.all())
    gallery_data = [
        {
            "id": g.id,
            "category": g.category,
            "categoryLabel": g.get_category_display(),
            "title": g.title,
            "subtitle": g.subtitle,
            "description": g.description,
            "badge": g.badge,
            "visualTheme": g.visual_theme,
            "imageUrl": g.image.url if g.image else "",
        }
        for g in items
    ]
    return render(request, "gallery/list.html", {"gallery_items": items, "gallery_data": gallery_data})
