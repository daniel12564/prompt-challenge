import factory
from django.contrib.auth.models import User
from prompts.models import Prompt


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')
    is_active = True


class PromptFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Prompt

    user = factory.SubFactory(UserFactory)
    prompt = factory.Faker('sentence', nb_words=10)
    response = factory.Faker('sentence', nb_words=15)
    embedding = factory.LazyFunction(lambda: '[0.1, 0.2, 0.3, 0.4, 0.5]')
