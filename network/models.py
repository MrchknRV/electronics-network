from django.core.validators import MinValueValidator
from django.db import models


class NetworkNode(models.Model):
    """
    Узел сети (завод, розничная сеть, ИП)
    """

    LEVEL_CHOICES = (
        (0, "Завод"),
        (1, "Розничная сеть"),
        (2, "Индивидуальный предприниматель"),
    )

    name = models.CharField(max_length=255, verbose_name="Название")

    email = models.EmailField(verbose_name="Email")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=200, verbose_name="Улица")
    house_number = models.CharField(max_length=50, verbose_name="Номер дома")

    supplier = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="supplied_nodes",
        verbose_name="Поставщик",
    )

    debt = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Задолженность перед поставщиком",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        db_table = "network"
        verbose_name = "Узел сети"
        verbose_name_plural = "Узлы сети"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.city})"

    def get_level(self):
        """Возвращает уровень иерархии (0, 1, 2, ...)"""
        level = 0
        current = self
        while current.supplier:
            level += 1
            current = current.supplier
            if level > 20:
                return -1
        return level

    def get_level_display(self):
        level = self.get_level()
        if level == 0:
            return "Завод"
        elif level == 1:
            return "Розничная сеть"
        elif level == 2:
            return "ИП"
        else:
            return f"Уровень {level}"


class Product(models.Model):
    """
    Продукт, связанный с узлом сети
    """

    network_node = models.ForeignKey(
        NetworkNode, on_delete=models.CASCADE, related_name="products", verbose_name="Узел сети"
    )

    name = models.CharField(max_length=255, verbose_name="Название продукта")
    model = models.CharField(max_length=100, verbose_name="Модель")
    release_date = models.DateField(verbose_name="Дата выхода на рынок")

    class Meta:
        db_table = "product"
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.model})"
