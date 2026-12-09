"""The survey (application form) pages render inside the site layout, not django-form-surveys' Tailwind app."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from djf_surveys.models import TYPE_FIELD, Answer, Question, Survey, UserAnswer


@pytest.fixture
def survey():
    survey = Survey.objects.create(name="Workshop application", description="About you")
    Question.objects.create(survey=survey, label="Motivation", type_field=TYPE_FIELD.text_area, ordering=1)
    Question.objects.create(survey=survey, label="Stage", type_field=TYPE_FIELD.radio, choices="Student, Other", ordering=2)
    Question.objects.create(survey=survey, label="Start", type_field=TYPE_FIELD.date, required=False, ordering=3)
    return survey


@pytest.fixture
def admin_client(client):
    admin = get_user_model().objects.create_superuser(username="root@example.com", email="root@example.com", password="pw")
    client.force_login(admin)
    client.user = admin
    return client


def page_names(survey, answer_id):
    return [
        ("djf_surveys:admin_survey", []),
        ("djf_surveys:admin_forms_survey", [survey.slug]),
        ("djf_surveys:admin_edit_survey", [survey.slug]),
        ("djf_surveys:admin_create_survey", []),
        ("djf_surveys:admin_summary_survey", [survey.slug]),
        ("djf_surveys:admin_edit_question", [survey.questions.first().pk]),
        ("djf_surveys:detail", [survey.slug]),
        ("djf_surveys:detail_result", [answer_id]),
        ("djf_surveys:success", [survey.slug]),
        ("djf_surveys:index", []),
    ]


@pytest.mark.django_db
def test_survey_pages_use_site_layout(admin_client, survey):
    answer = UserAnswer.objects.create(survey=survey, user=admin_client.user)
    Answer.objects.create(question=survey.questions.first(), user_answer=answer, value="Learning")

    for name, args in page_names(survey, answer.pk):
        response = admin_client.get(reverse(name, args=args))
        assert response.status_code == 200, name
        html = response.content.decode()
        assert "page-header-navbar" in html, f"{name} is missing the site header"
        assert "djf-surveys" in html, name
        assert "tailwindcss" not in html, f"{name} still loads Tailwind"


@pytest.mark.django_db
def test_survey_form_uses_bootstrap_controls(client, survey):
    user = get_user_model().objects.create_user(username="a@example.com", email="a@example.com", password="pw")
    client.force_login(user)
    html = client.get(reverse("djf_surveys:create", args=[survey.slug])).content.decode()
    assert 'class="form-control"' in html
    assert 'class="form-check-input"' in html
    assert 'type="date"' in html
