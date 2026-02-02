from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import NetworkNode, Product


class NetworkLevelFilter(admin.SimpleListFilter):
    title = "Уровень сети"
    parameter_name = "level"

    def lookups(self, request, model_admin):
        return (
            ("0", "Заводы"),
            ("1", "Розничные сети"),
            ("2", "ИП"),
            ("higher", "Выше 2 уровня"),
        )

    def queryset(self, request, queryset):
        if self.value() == "0":
            return queryset.filter(supplier__isnull=True)
        elif self.value() == "1":
            return queryset.filter(supplier__isnull=False, supplier__supplier__isnull=True)
        elif self.value() == "2":
            return queryset.filter(
                supplier__isnull=False, supplier__supplier__isnull=False, supplier__supplier__supplier__isnull=True
            )
        elif self.value() == "higher":
            return queryset.filter(supplier__supplier__supplier__isnull=False)
        return queryset


class ProductInline(admin.TabularInline):
    model = Product
    extra = 1
    fields = ("name", "model", "release_date")
    show_change_link = True


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "city",
        "country",
        "level_display",
        "supplier_link",
        "debt",
        "created_at_formatted",
    )
    list_display_links = ("name",)
    list_filter = ("city", "country", NetworkLevelFilter)
    search_fields = ("name", "city", "country", "email", "street")
    ordering = ("name",)
    readonly_fields = ("created_at", "level_display")
    actions = ["clear_debt"]
    inlines = [ProductInline]

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    "name",
                    "supplier",
                    "level_display",
                    "debt",
                    "created_at",
                )
            },
        ),
        (
            "Контакты",
            {
                "fields": (
                    "email",
                    "country",
                    "city",
                    "street",
                    "house_number",
                )
            },
        ),
    )

    @admin.display(description='Уровень')
    def level_display(self, obj):
        level = obj.get_level()
        styles = {
            0: ("#cc1616", "Завод"),
            1: ("#162bcc", "Розничная сеть"),
            2: ("#e8ce07", "ИП"),
        }
        color, label = styles.get(level, ("#121111", f"Уровень {level}"))
        return format_html('<span style="color:{};">{}</span>', color, label)

    @admin.display(description="Поставщик")
    def supplier_link(self, obj):
        if not obj.supplier:
            return "—"
        url = reverse("admin:network_networknode_change", args=(obj.supplier.pk,))
        return format_html('<a href="{}">{}</a>', url, obj.supplier)

    @admin.display(description="Дата создания")
    def created_at_formatted(self, obj):
        return obj.created_at.strftime("%d.%m.%Y %H:%M")

    @admin.action(description="Обнулить задолженность у выбранных узлов")
    def clear_debt(self, request, queryset):
        count = queryset.update(debt=0)
        if count == 1:
            msg = "Задолженность обнулена у 1 узла"
        else:
            msg = f"Задолженность обнулена у {count} узлов"
        self.message_user(request, msg)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(self.readonly_fields)
        if obj:
            readonly.append("debt")
        return readonly


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "model", "release_date", "network_node_link")
    list_filter = ("release_date", "network_node__city", "network_node__country")
    search_fields = ("name", "model", "network_node__name")
    raw_id_fields = ("network_node",)
    date_hierarchy = "release_date"

    @admin.display(description="Узел сети")
    def network_node_link(self, obj):
        url = reverse("admin:network_networknode_change", args=(obj.network_node.pk,))
        return format_html('<a href="{}">{}</a>', url, obj.network_node)
