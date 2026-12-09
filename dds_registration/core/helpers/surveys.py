from django.db import transaction
from djf_surveys.models import Question, Survey, TermsValidators

COPY_PREFIX = "Copy of "

# Survey settings carried over to the copy. Name and slug are set separately;
# timestamps are new.
SURVEY_COPY_FIELDS = (
    "description",
    "editable",
    "deletable",
    "duplicate_entry",
    "private_response",
    "can_anonymous_user",
    "notification_to",
    "success_page_content",
)

QUESTION_COPY_FIELDS = (
    "label",
    "type_field",
    "choices",
    "help_text",
    "required",
    "ordering",
)


@transaction.atomic
def copy_survey(survey: Survey) -> Survey:
    """Make a new survey with the same settings, questions and validators.

    Answers are not copied, and the copy is not linked to any event. The copy
    gets a fresh slug, and each question a fresh unique key derived from the
    original one.
    """
    name_max_length = Survey._meta.get_field("name").max_length
    new_survey = Survey(name=(COPY_PREFIX + survey.name)[:name_max_length])
    for field in SURVEY_COPY_FIELDS:
        setattr(new_survey, field, getattr(survey, field))
    new_survey.save()  # Generates a unique slug from the new name

    for question in survey.questions.all():
        new_question = Question(survey=new_survey, key=question.key)
        for field in QUESTION_COPY_FIELDS:
            setattr(new_question, field, getattr(question, field))
        new_question.save()  # Makes the key unique

        validator = TermsValidators.objects.filter(question=question).first()
        if validator is not None:
            TermsValidators.objects.create(question=new_question, terms=validator.terms)

    return new_survey
