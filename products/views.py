import json
from django.http import QueryDict
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import BaseParser, JSONParser, FormParser, MultiPartParser
from rest_framework.exceptions import ParseError

from .models import Product
from .serializers import ProductSerializer


class LenientParser(BaseParser):
    media_type = '*/*'

    def parse(self, stream, media_type=None, parser_context=None):
        media_type = media_type or ''
        if 'multipart' in media_type:
            return MultiPartParser().parse(stream, media_type, parser_context)

        if 'application/x-www-form-urlencoded' in media_type:
            return FormParser().parse(stream, media_type, parser_context)

        raw = stream.read()
        try:
            return json.loads(raw.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            pass
        try:
            return QueryDict(raw, encoding='utf-8')
        except Exception:
            pass

        raise ParseError('Could not parse request body as JSON or form data')



class ProductListView(APIView):
    parser_classes = [LenientParser]

    def get(self, request):
        queryset = Product.objects.filter(is_delete=False)

        name = request.query_params.get("name")
        location = request.query_params.get("location")

        if name:
            queryset = queryset.filter(name__icontains=name)
        if location:
            queryset = queryset.filter(location__icontains=location)

        serializer = ProductSerializer(
            queryset, many=True, context={"request": request}
        )
        return Response({"products": serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProductSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailView(APIView):
    parser_classes = [LenientParser]

    def get_object(self, pk, include_deleted=False):
        try:
            if include_deleted:
                return Product.objects.get(pk=pk)
            return Product.objects.get(pk=pk, is_delete=False)
        except Product.DoesNotExist:
            return None

    def get(self, request, pk):
        product = self.get_object(pk, include_deleted=True)
        if product is None:
            return Response(
                {"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProductSerializer(product, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        product = self.get_object(pk)
        if product is None:
            return Response(
                {"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProductSerializer(
            product, data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        product = self.get_object(pk)
        if product is None:
            return Response(
                {"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND
            )
        product.is_delete = True
        product.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
