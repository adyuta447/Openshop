from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "description",
            "shop",
            "location",
            "price",
            "discount",
            "category",
            "stock",
            "is_available",
            "picture",
            "is_delete",
        ]
        read_only_fields = ["id", "is_delete"]
        extra_kwargs = {
            "picture": {"required": False, "allow_blank": True},
            "discount": {"required": False},
        }

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        request = self.context.get("request")
        if request is not None:
            base_url = request.build_absolute_uri("/").rstrip("/")
        else:
            base_url = ""

        product_id = str(instance.id)

        representation["_links"] = [
            {
                "rel": "self",
                "href": f"{base_url}/products",
                "action": "POST",
                "types": ["application/json"],
            },
            {
                "rel": "self",
                "href": f"{base_url}/products/{product_id}/",
                "action": "GET",
                "types": ["application/json"],
            },
            {
                "rel": "self",
                "href": f"{base_url}/products/{product_id}/",
                "action": "PUT",
                "types": ["application/json"],
            },
            {
                "rel": "self",
                "href": f"{base_url}/products/{product_id}/",
                "action": "DELETE",
                "types": ["application/json"],
            },
        ]

        return representation
