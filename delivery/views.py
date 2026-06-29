from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import DeliveryJob, JobStatus
from .serializers import DeliveryJobSerializer
from orders.models import Order, OrderStatus, OrderStatusHistory
from users.permissions import IsDriver

class AvailableJobsView(generics.ListAPIView):
    permission_classes = [IsDriver]
    serializer_class = DeliveryJobSerializer

    def get_queryset(self):
        return DeliveryJob.objects.filter(status=JobStatus.AVAILABLE).select_related('order')

class TakeJobView(APIView):
    permission_classes = [IsDriver]

    def post(self, request, job_id):
        job = get_object_or_404(DeliveryJob, id=job_id, status=JobStatus.AVAILABLE)
        job.driver = request.user
        job.status = JobStatus.TAKEN
        job.taken_at = timezone.now()
        job.save()

        order = job.order
        order.current_status = OrderStatus.SEDANG_DIKIRIM
        order.save()
        OrderStatusHistory.objects.create(
            order=order, status=OrderStatus.SEDANG_DIKIRIM,
            note=f'Driver {request.user.username} took the job'
        )
        return Response(DeliveryJobSerializer(job).data)

class CompleteJobView(APIView):
    permission_classes = [IsDriver]

    def post(self, request, job_id):
        job = get_object_or_404(DeliveryJob, id=job_id, driver=request.user, status=JobStatus.TAKEN)
        job.status = JobStatus.COMPLETED
        job.completed_at = timezone.now()
        job.save()

        order = job.order
        order.current_status = OrderStatus.PESANAN_SELESAI
        order.save()
        OrderStatusHistory.objects.create(
            order=order, status=OrderStatus.PESANAN_SELESAI,
            note='Delivery completed'
        )
        return Response(DeliveryJobSerializer(job).data)

class DriverJobHistoryView(generics.ListAPIView):
    permission_classes = [IsDriver]
    serializer_class = DeliveryJobSerializer

    def get_queryset(self):
        return DeliveryJob.objects.filter(driver=self.request.user).order_by('-created_at')

class DriverEarningsView(APIView):
    permission_classes = [IsDriver]

    def get(self, request):
        jobs = DeliveryJob.objects.filter(driver=request.user, status=JobStatus.COMPLETED)
        total = sum(j.earning for j in jobs)
        return Response({
            'total_earnings': total,
            'completed_jobs': DeliveryJobSerializer(jobs, many=True).data
        })
