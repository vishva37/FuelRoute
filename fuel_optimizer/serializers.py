from rest_framework import serializers


class RouteRequestSerializer(serializers.Serializer):

    start_location = serializers.CharField(
        max_length=255,
        required=True,
        allow_blank=False
    )

    end_location = serializers.CharField(
        max_length=255,
        required=True,
        allow_blank=False
    )

    def validate(self, data):

        start = data["start_location"].strip()
        end = data["end_location"].strip()

        if start.lower() == end.lower():
            raise serializers.ValidationError(
                "Start and destination must be different."
            )

        data["start_location"] = start
        data["end_location"] = end

        return data