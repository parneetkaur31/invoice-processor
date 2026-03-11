from django.db import models

class Invoice(models.Model):

    pdf_name = models.CharField(max_length=255)
    company = models.CharField(max_length=255)

    invoice_date = models.CharField(max_length=50, null=True, blank=True)
    invoice_no = models.CharField(max_length=100, null=True, blank=True)

    order_id = models.CharField(max_length=100, null=True, blank=True)
    order_date = models.CharField(max_length=50, null=True, blank=True)

    total = models.CharField(max_length=50, null=True, blank=True)
    grand_total = models.CharField(max_length=50, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)