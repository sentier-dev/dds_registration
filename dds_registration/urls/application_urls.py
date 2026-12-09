from django.urls import include, path
from djf_surveys import views
from djf_surveys.app_settings import SURVEYS_ADMIN_BASE_PATH

from ..views.applications import CreateApplicationFormView, EditApplicationFormView, copy_survey_view

urlpatterns = [
    path("", views.SurveyListView.as_view(), name="index"),
    path("detail/<str:slug>/", views.DetailSurveyView.as_view(), name="detail"),
    path("edit/<int:pk>/", EditApplicationFormView.as_view(), name="edit"),
    path("detail/result/<int:pk>/", views.DetailResultSurveyView.as_view(), name="detail_result"),
    path("create/<str:slug>/", CreateApplicationFormView.as_view(), name="create"),
    path("delete/<int:pk>/", views.DeleteSurveyAnswerView.as_view(), name="delete"),
    path("share/<str:slug>/", views.share_link, name="share_link"),
    path("success/<str:slug>/", views.SuccessPageSurveyView.as_view(), name="success"),
    path(SURVEYS_ADMIN_BASE_PATH + "copy/survey/<str:slug>/", copy_survey_view, name="admin_copy_survey"),
    path(SURVEYS_ADMIN_BASE_PATH, include("djf_surveys.admins.urls")),
]
