from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import AppReview
from .serializers import AppReviewSerializer

class AppReviewListCreateView(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = AppReviewSerializer
    queryset = AppReview.objects.order_by('-created_at')

    def perform_create(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(user=user)
