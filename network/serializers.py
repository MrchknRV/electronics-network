from rest_framework import serializers

from .models import NetworkNode, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "model", "release_date"]
        read_only_fields = ["id"]


class NetworkNodeListSerializer(serializers.ModelSerializer):
    """
    Сериализатор для списка узлов сети
    """

    supplier_name = serializers.CharField(source="supplier.name", read_only=True, allow_null=True)
    level = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "name",
            "country",
            "city",
            "supplier",
            "supplier_name",
            "level",
            "debt",
            "created_at",
        ]
        read_only_fields = ["debt", "created_at", "level", "supplier_name"]

    def get_level(self, obj):
        return obj.get_level()


class NetworkNodeDetailSerializer(serializers.ModelSerializer):
    """
    Сериализатор для детального просмотра и редактирования узла сети
    """

    supplier = serializers.PrimaryKeyRelatedField(
        queryset=NetworkNode.objects.all(),
        allow_null=True,
        required=False,
        help_text="ID поставщика (может быть null для заводов)",
    )
    supplier_name = serializers.CharField(source="supplier.name", read_only=True, allow_null=True)
    level = serializers.SerializerMethodField(read_only=True)
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "name",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
            "supplier_name",
            "level",
            "debt",
            "created_at",
            "products",
        ]
        read_only_fields = ["debt", "created_at", "level", "supplier_name", "products"]

    def get_level(self, obj):
        return obj.get_level()

    def validate_supplier(self, value):
        """
        Запрещаем циклические зависимости и самоссылки
        """
        if not value:
            return value

        if value == self.instance:
            raise serializers.ValidationError("Узел не может быть поставщиком сам себе")

        current = value
        visited = set()
        while current:
            if current == self.instance:
                raise serializers.ValidationError("Обнаружен цикл в цепочке поставщиков")
            if current.id in visited:
                raise serializers.ValidationError("Обнаружен цикл в цепочке поставщиков")
            visited.add(current.id)
            current = current.supplier

        return value
