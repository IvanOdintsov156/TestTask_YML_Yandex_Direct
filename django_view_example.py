from django.http import HttpResponse
from django.utils import timezone

from feed_task import CATEGORIES, PRODUCTS, build_yml


def yml_feed_view(request):
    xml = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=timezone.now(),
    )
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


# urls.py:
# from django.urls import path
# from .views import yml_feed_view
#
# urlpatterns = [
#     path("yml.xml", yml_feed_view, name="yml-feed"),
# ]
