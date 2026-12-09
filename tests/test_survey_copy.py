import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from djf_surveys.models import (
    TYPE_FIELD,
    Answer,
    Question,
    Survey,
    TermsValidators,
    UserAnswer,
)

from dds_registration.core.helpers.surveys import copy_survey


@pytest.fixture
def survey():
    survey = Survey.objects.create(
        name="Summer school 2026 application",
        description="Tell us about yourself",
        editable=False,
        duplicate_entry=True,
        notification_to="org@example.com",
        success_page_content="<p>Thanks!</p>",
    )
    motivation = Question.objects.create(
        survey=survey,
        key="motivation",
        label="Why do you want to attend?",
        type_field=TYPE_FIELD.text_area,
        help_text="A few sentences",
        ordering=1,
    )
    Question.objects.create(
        survey=survey,
        label="Career stage",
        type_field=TYPE_FIELD.radio,
        choices="Student, Postdoc, Other",
        required=False,
        ordering=2,
    )
    TermsValidators.objects.create(question=motivation, terms={"min_length": 10})
    return survey


@pytest.fixture
def staff_user():
    return get_user_model().objects.create_user(
        username="staff@example.com", email="staff@example.com", password="pw", is_staff=True
    )


@pytest.mark.django_db
def test_copy_survey_copies_settings_and_questions(survey):
    user = get_user_model().objects.create_user(username="a@example.com", email="a@example.com")
    answer = UserAnswer.objects.create(survey=survey, user=user)
    Answer.objects.create(question=survey.questions.first(), value="Because", user_answer=answer)

    copy = copy_survey(survey)

    assert copy.pk != survey.pk
    assert copy.name == "Copy of Summer school 2026 application"
    assert copy.slug and copy.slug != survey.slug
    for field in ("description", "editable", "duplicate_entry", "notification_to", "success_page_content"):
        assert getattr(copy, field) == getattr(survey, field)

    original = list(survey.questions.all())
    copied = list(copy.questions.all())
    assert [(q.label, q.type_field, q.choices, q.help_text, q.required, q.ordering) for q in copied] == [
        (q.label, q.type_field, q.choices, q.help_text, q.required, q.ordering) for q in original
    ]
    assert {q.key for q in copied}.isdisjoint({q.key for q in original})
    assert copied[0].key.startswith("motivation")

    assert TermsValidators.objects.get(question=copied[0]).terms == {"min_length": 10}
    assert not TermsValidators.objects.filter(question=copied[1]).exists()

    # Answers stay with the original
    assert not UserAnswer.objects.filter(survey=copy).exists()
    assert survey.questions.count() == 2


@pytest.mark.django_db
def test_copy_survey_truncates_long_names():
    survey = Survey.objects.create(name="x" * 200)
    assert len(copy_survey(survey).name) == 200


@pytest.mark.django_db
def test_copy_view_copies_and_redirects_to_editor(client, survey, staff_user):
    client.force_login(staff_user)
    response = client.post(reverse("djf_surveys:admin_copy_survey", args=[survey.slug]))

    copy = Survey.objects.exclude(pk=survey.pk).get()
    assert response.status_code == 302
    assert response.url == reverse("djf_surveys:admin_forms_survey", args=[copy.slug])
    assert copy.questions.count() == 2


@pytest.mark.django_db
def test_copy_view_rejects_get(client, survey, staff_user):
    client.force_login(staff_user)
    response = client.get(reverse("djf_surveys:admin_copy_survey", args=[survey.slug]))
    assert response.status_code == 405
    assert Survey.objects.count() == 1


@pytest.mark.django_db
def test_copy_view_requires_staff(client, survey):
    user = get_user_model().objects.create_user(username="u@example.com", email="u@example.com", password="pw")
    client.force_login(user)
    response = client.post(reverse("djf_surveys:admin_copy_survey", args=[survey.slug]))
    assert response.status_code == 302
    assert "login" in response.url
    assert Survey.objects.count() == 1


@pytest.mark.django_db
def test_survey_list_shows_copy_button_to_superusers(client, survey):
    admin = get_user_model().objects.create_superuser(
        username="root@example.com", email="root@example.com", password="pw"
    )
    client.force_login(admin)
    response = client.get(reverse("djf_surveys:admin_survey"))
    assert response.status_code == 200
    assert reverse("djf_surveys:admin_copy_survey", args=[survey.slug]).encode() in response.content
