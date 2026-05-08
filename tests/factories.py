import factory
from django.contrib.auth import get_user_model

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f'user_{n}')
    email = factory.Sequence(lambda n: f'user_{n}@example.com')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')


class AdminUserFactory(UserFactory):
    is_staff = True
    is_superuser = True


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = 'catalog.Category'

    name = factory.Faker('word')
    slug = factory.Faker('slug')
    description = factory.Faker('text')


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = 'catalog.Product'

    category = factory.SubFactory(CategoryFactory)
    name = factory.Faker('word')
    slug = factory.Faker('slug')
    description = factory.Faker('text')
    price = factory.Faker('pydecimal', left_digits=5, right_digits=2, positive=True)
    inventory_count = factory.Faker('random_int', min=0, max=1000)
    active = True


class OrderFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = 'orders.Order'

    user = factory.SubFactory(UserFactory)
    reference = factory.Faker('uuid4')
    status = 'pending'
    total_amount = factory.Faker('pydecimal', left_digits=8, right_digits=2, positive=True)


class OrderItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = 'orders.OrderItem'

    order = factory.SubFactory(OrderFactory)
    product = factory.SubFactory(ProductFactory)
    quantity = factory.Faker('random_int', min=1, max=10)
    unit_price = factory.Faker('pydecimal', left_digits=5, right_digits=2, positive=True)
