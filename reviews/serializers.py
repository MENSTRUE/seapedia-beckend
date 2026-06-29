from rest_framework import serializers
from .models import AppReview
import html

class AppReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppReview
        fields = ('id', 'reviewer_name', 'rating', 'comment', 'created_at')
        read_only_fields = ('id', 'created_at')

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate_comment(self, value):
        # XSS prevention - escape HTML
        return html.escape(value)

    def validate_reviewer_name(self, value):
        return html.escape(value)
