from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import TrackerViewSet

app_name = "tracker"

router = DefaultRouter()
router.register("", TrackerViewSet, basename="tracker")
urlpatterns = router.urls
