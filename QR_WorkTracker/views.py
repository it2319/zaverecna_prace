import time

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache

from . import qr
from .models import Machine, Job, Time, Status, jobStatus
from accounts.models import WorkerProfile

def home(request):
    return render(request, "index.html")

@login_required
def test_page(request):
    record = get_object_or_404(Time, pk=request.session.get("record.id"))
    worker = get_object_or_404(WorkerProfile, user_id=request.user)

    if request.method == "POST":
        record.job = get_object_or_404(Job, pk=request.POST.get("job_id"))
        record.status = request.POST.get("status")

        if record.status == Status.START:
            record.job.status = jobStatus.ACTIVE
            record.job.save(update_fields=["status"])
        elif record.status == Status.END:
            record.job.status = jobStatus.COMPLETED
            record.job.save(update_fields=["status"])
        elif record.status == Status.BREAK:
            record.job.status = jobStatus.AVAILABLE
            record.job.save(update_fields=["status"])    

        record.save()
        request.session.pop("record.id", None)
        return redirect("home")

    jobs = Job.objects.filter(status=jobStatus.AVAILABLE) | Job.objects.filter(status=jobStatus.ACTIVE)


    return render(request, "test.html", {
        "machine": record.machine,
        "jobs": jobs,
        "statuses": Status.choices
    })
@staff_member_required
def manage(request):
    machines = Machine.objects.all()
    jobs = Job.objects.all()
    workers = WorkerProfile.objects.all()

    return render(request, "manage.html",{
        "machines": machines,
        "jobs": jobs,
        "workers": workers
    })

@staff_member_required
def qr_display(request,code):
    machine = get_object_or_404(Machine, code=code)
    return render(request, "qr.html", {"machine": machine})

@staff_member_required
@never_cache
def qr_image(request, code):
    machine = get_object_or_404(Machine, code=code)
    url = settings.PUBLIC_BASE_URL + reverse("scan", args=[qr.create_token(machine)])
    return HttpResponse(qr.render_svg(url), content_type="image/svg+xml")

@login_required
def scan(request, token):
    code = token.split(".",1)[0]
    machine = get_object_or_404(Machine, code__iexact=code)
    if not qr.verify_token(machine, token):
        return HttpResponseForbidden("Invalid or expired QR code.")

    worker = get_object_or_404(WorkerProfile, user_id=request.user)

    record = Time.objects.create(
        worker = worker,
        machine = machine
    )
    
    request.session["record.id"] = record.pk
    return redirect("test_page")