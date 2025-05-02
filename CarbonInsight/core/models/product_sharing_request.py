from django.db import models
from .product_sharing_request_status import ProductSharingRequestStatus


class ProductSharingRequest(models.Model):
    product = models.ForeignKey(
        "Product",
        on_delete=models.CASCADE,
        related_name="product_sharing_requests",
    )
    requester = models.ForeignKey(
        "Company",
        on_delete=models.CASCADE,
        related_name="requester"
    )
    status = models.CharField(
        max_length=20,
        choices=ProductSharingRequestStatus.choices,
        default=ProductSharingRequestStatus.PENDING,
    )

    class Meta:
        verbose_name = "Product sharing request"
        verbose_name_plural = "Product sharing requests"
        ordering = ["-id"]

    def __str__(self):
        return f"{self.product} requested by {self.requester} is {self.status}"
