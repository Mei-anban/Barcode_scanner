import os
from io import BytesIO

import barcode
from barcode.writer import ImageWriter

from django.conf import settings
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Product


def main(request):
    products = Product.objects.all()

    context = {
        "products": products,
    }

    return render(
        request,
        "products/main.html",
        context
    )

def add_product(request):
    """
    Create a new product and automatically generate
    a Code128 barcode PNG.
    """

    if request.method == "POST":

        product_code = request.POST.get(
            "product_code",
            ""
        ).strip()

        name = request.POST.get(
            "name",
            ""
        ).strip()

        category = request.POST.get(
            "category",
            ""
        ).strip()

        brand = request.POST.get(
            "brand",
            ""
        ).strip()

        price = request.POST.get(
            "price",
            "0"
        ).strip()

        quantity = request.POST.get(
            "quantity",
            "0"
        ).strip()

        description = request.POST.get(
            "description",
            ""
        ).strip()

        image = request.FILES.get("image")

        if not product_code:
            messages.error(
                request,
                "Product code is required."
            )
            return redirect("products:add_product")

        if not name:
            messages.error(
                request,
                "Product name is required."
            )
            return redirect("products:add_product")

        if Product.objects.filter(
            product_code=product_code
        ).exists():

            messages.error(
                request,
                "Product code already exists."
            )

            return redirect(
                "products:add_product"
            )

        try:

            product = Product.objects.create(
                product_code=product_code,
                barcode=product_code,
                name=name,
                category=category,
                brand=brand,
                price=price,
                quantity=quantity,
                description=description,
                image=image,
            )

            # -----------------------------------------
            # Generate Code128 barcode
            # -----------------------------------------

            barcode_class = barcode.get_barcode_class(
                "code128"
            )

            barcode_object = barcode_class(
                product_code,
                writer=ImageWriter()
            )

            buffer = BytesIO()

            barcode_object.write(
                buffer,
                options={
                    "write_text": True,
                    "module_width": 0.35,
                    "module_height": 15,
                    "font_size": 12,
                    "text_distance": 5,
                    "quiet_zone": 6,
                }
            )

            buffer.seek(0)

            filename = f"{product_code}.png"

            product.barcode_image.save(
                filename,
                ContentFile(buffer.read()),
                save=False
            )

            product.save()

            messages.success(
                request,
                "Product created successfully."
            )

            return redirect(
                "products:main"
            )

        except Exception as e:

            if "product" in locals():
                product.delete()

            messages.error(
                request,
                f"Unable to create product: {str(e)}"
            )

            return redirect(
                "products:add_product"
            )

    return render(
        request,
        "products/add_product.html"
    )


from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

# from .models import Product


@require_POST
def scan_product(request):

    barcode = request.POST.get("barcode", "").strip()

    if not barcode:
        return JsonResponse(
            {
                "success": False,
                "message": "Barcode is required"
            },
            status=400
        )

    try:

        product = Product.objects.get(
            barcode=barcode
        )

        product_data = {
            "id": product.id,
            "product_code": product.product_code,
            "barcode": product.barcode,
            "barcode_image": (
                request.build_absolute_uri(
                    product.barcode_image.url
                )
                if product.barcode_image
                else None
            ),
            "name": product.name,
            "category": product.category,
            "brand": product.brand,
            "price": str(product.price),
            "quantity": product.quantity,
            "description": product.description,
            "image": (
                request.build_absolute_uri(
                    product.image.url
                )
                if product.image
                else None
            ),
            "created_at": product.created_at.isoformat(),
        }

        response_data = {
            "success": True,
            "message": "Product Found",
            "product": product_data
        }

        # PRINT JSON IN DJANGO TERMINAL
        print("\n========== SCANNED PRODUCT ==========")
        print(
            json.dumps(
                response_data,
                indent=4
            )
        )
        print("=====================================\n")

        return JsonResponse(response_data)

    except Product.DoesNotExist:

        response_data = {
            "success": False,
            "message": "Product Not Found",
            "barcode": barcode
        }

        # PRINT NOT FOUND JSON IN TERMINAL
        print("\n========== PRODUCT NOT FOUND ==========")
        print(
            json.dumps(
                response_data,
                indent=4
            )
        )
        print("=======================================\n")

        return JsonResponse(
            response_data,
            status=404
        )


def scan_page(request):
    return render(request, "scan.html")


def scan_barcode(request):
    barcode = request.GET.get("barcode")

    if not barcode:
        return JsonResponse({
            "error": "Barcode not provided"
        })

    try:
        product = Product.objects.get(barcode=barcode)

        data = {
            "success": True,
            "product": {
                "id": product.id,
                "name": product.name,
                "price": float(product.price),
                "barcode": product.barcode
            }
        }

        print(data)  # Terminal response

        return JsonResponse(data)

    except Product.DoesNotExist:

        data = {
            "success": False,
            "error": "Product not found",
            "barcode": barcode
        }

        print(data)

        return JsonResponse(data, status=404)