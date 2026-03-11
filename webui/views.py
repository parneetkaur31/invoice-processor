import os

from django.shortcuts import render
from django.conf import settings
from django.http import FileResponse, HttpResponse

from invoice_processor.pipeline import run_pipeline
from webui.models import Invoice


def upload_view(request):

    if request.method == "POST":

        files = request.FILES.getlist("files")

        if not files:
            return render(request, "upload.html", {
                "error": "Please upload at least one PDF."
            })

        base_dir = settings.MEDIA_ROOT

        input_folder = os.path.join(base_dir, "input")
        processed_folder = os.path.join(base_dir, "processed")
        unknown_folder = os.path.join(base_dir, "unknown")
        error_folder = os.path.join(base_dir, "error")
        output_folder = os.path.join(base_dir, "output")

        os.makedirs(input_folder, exist_ok=True)
        os.makedirs(processed_folder, exist_ok=True)
        os.makedirs(unknown_folder, exist_ok=True)
        os.makedirs(error_folder, exist_ok=True)
        os.makedirs(output_folder, exist_ok=True)

        # Save uploaded files
        for file in files:

            file_path = os.path.join(input_folder, file.name)

            with open(file_path, "wb+") as destination:
                for chunk in file.chunks():
                    destination.write(chunk)

        #Run ML pipeline
        data, excel_path = run_pipeline(
            input_folder,
            processed_folder,
            unknown_folder,
            error_folder,
            output_folder
        )

        if not data:
            return render(request, "result.html", {
                "error": "No valid invoices processed."
            })

        # CLEAR OLD TABLE
        Invoice.objects.all().delete()

        # Save extracted invoices to DB
        for item in data:
            Invoice.objects.create(
                pdf_name=item.get("PDF Name"),
                company=item.get("Company") or "UNKNOWN",
                invoice_date=item.get("Invoice Date") or "",
                invoice_no=item.get("Invoice No"),
                order_id=item.get("Order ID"),
                order_date=item.get("ORDER DATE"),
                total=item.get("TOTAL"),
                grand_total=item.get("GRAND TOTAL"),
            )

        invoices = Invoice.objects.all().order_by("-created_at")

        request.session["excel_path"] = excel_path

        return render(request, "result.html", {
            "invoices": invoices
        })

    return render(request, "upload.html")


def download_excel(request):

    path = request.session.get("excel_path")

    if not path:
        return HttpResponse("No file available.")

    if not os.path.exists(path):
        return HttpResponse("File not found.")

    return FileResponse(
        open(path, "rb"),
        as_attachment=True,
        filename="processed_invoices.xlsx"
    )


