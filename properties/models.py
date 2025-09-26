from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Agent(models.Model):
    """Модель агента по недвижимости"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    photo = models.ImageField(upload_to='agents/', blank=True, null=True, verbose_name="Фото")
    bio = models.TextField(blank=True, verbose_name="О себе")
    experience_years = models.PositiveIntegerField(default=0, verbose_name="Опыт работы (лет)")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        verbose_name = "Агент"
        verbose_name_plural = "Агенты"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.phone}"


class PropertyType(models.Model):
    """Тип недвижимости"""
    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")

    class Meta:
        verbose_name = "Тип недвижимости"
        verbose_name_plural = "Типы недвижимости"

    def __str__(self):
        return self.name


class Property(models.Model):
    """Модель недвижимости"""
    PROPERTY_STATUS = [
        ('available', 'Доступна'),
        ('sold', 'Продана'),
        ('reserved', 'Зарезервирована'),
    ]

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")
    property_type = models.ForeignKey(PropertyType, on_delete=models.CASCADE, verbose_name="Тип недвижимости")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Цена")
    area = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Площадь (м²)")
    rooms = models.PositiveIntegerField(verbose_name="Количество комнат")
    floor = models.IntegerField(verbose_name="Этаж")
    total_floors = models.PositiveIntegerField(verbose_name="Всего этажей")
    address = models.CharField(max_length=300, verbose_name="Адрес")
    city = models.CharField(max_length=100, verbose_name="Город")
    district = models.CharField(max_length=100, blank=True, verbose_name="Район")
    year_built = models.PositiveIntegerField(blank=True, null=True, verbose_name="Год постройки")
    condition = models.CharField(max_length=100, blank=True, verbose_name="Состояние")
    features = models.TextField(blank=True, verbose_name="Особенности")
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, verbose_name="Агент")
    status = models.CharField(max_length=20, choices=PROPERTY_STATUS, default='available', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    is_featured = models.BooleanField(default=False, verbose_name="Рекомендуемая")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Количество просмотров")

    class Meta:
        verbose_name = "Недвижимость"
        verbose_name_plural = "Недвижимость"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.price} руб."

    def get_main_image(self):
        """Получить главное изображение"""
        return self.images.filter(is_main=True).first()


class PropertyImage(models.Model):
    """Изображения недвижимости"""
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images', verbose_name="Недвижимость")
    image = models.ImageField(upload_to='properties/', verbose_name="Изображение")
    is_main = models.BooleanField(default=False, verbose_name="Главное изображение")
    caption = models.CharField(max_length=200, blank=True, verbose_name="Подпись")

    class Meta:
        verbose_name = "Изображение недвижимости"
        verbose_name_plural = "Изображения недвижимости"

    def __str__(self):
        return f"{self.property.title} - {self.caption or 'Изображение'}"


class ContactRequest(models.Model):
    """Заявки на контакт"""
    REQUEST_TYPE = [
        ('viewing', 'Просмотр'),
        ('info', 'Информация'),
        ('price', 'Обсуждение цены'),
        ('other', 'Другое'),
    ]

    property = models.ForeignKey(Property, on_delete=models.CASCADE, verbose_name="Недвижимость")
    name = models.CharField(max_length=100, verbose_name="Имя")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")
    message = models.TextField(verbose_name="Сообщение")
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPE, default='info', verbose_name="Тип запроса")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_processed = models.BooleanField(default=False, verbose_name="Обработано")

    class Meta:
        verbose_name = "Заявка на контакт"
        verbose_name_plural = "Заявки на контакт"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.property.title}"


class Review(models.Model):
    """Отзывы клиентов"""
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='reviews', verbose_name="Недвижимость")
    name = models.CharField(max_length=100, verbose_name="Имя")
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Рейтинг"
    )
    comment = models.TextField(verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_approved = models.BooleanField(default=False, verbose_name="Одобрено")

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.rating} звезд"

