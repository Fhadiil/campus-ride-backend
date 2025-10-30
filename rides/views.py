from rest_framework import status, generics, permissions, serializers
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer, RideSerializer, RideRequestSerializer, RatingSerializer
from .models import Ride, RideRequest, Rating


User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response({
            "user": UserSerializer(user).data,
            "tokens": tokens
        }, status=status.HTTP_201_CREATED)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        tokens = get_tokens_for_user(user)
        return Response({
            "user": UserSerializer(user).data,
            "tokens": tokens
        })




# Create a ride
class CreateRideView(generics.CreateAPIView):
    serializer_class = RideSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(driver=self.request.user)


# List all rides or search
class ListRidesView(generics.ListAPIView):
    serializer_class = RideSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Ride.objects.all().order_by('-created_at')
        origin = self.request.query_params.get('origin')
        destination = self.request.query_params.get('destination')
        if origin:
            queryset = queryset.filter(origin__icontains=origin)
        if destination:
            queryset = queryset.filter(destination__icontains=destination)
        return queryset


# Request a ride
class RequestRideView(generics.CreateAPIView):
    serializer_class = RideRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        ride = serializer.validated_data.get('ride')
        if ride.available_seats < 1:
            raise serializers.ValidationError("No seats available for this ride.")
        serializer.save(rider=self.request.user)
        ride.available_seats -= 1
        ride.save()


# View requests for a specific ride (for drivers)
class DriverRideRequestsView(generics.ListAPIView):
    serializer_class = RideRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return RideRequest.objects.filter(ride__driver=self.request.user)


# Accept/Reject ride request
from rest_framework.response import Response
from rest_framework import status

class UpdateRideRequestStatusView(generics.UpdateAPIView):
    serializer_class = RideRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = RideRequest.objects.all()

    def patch(self, request, *args, **kwargs):
        request_obj = self.get_object()
        if request.user != request_obj.ride.driver:
            return Response({"error": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        new_status = request.data.get('status')
        if new_status not in ['accepted', 'rejected']:
            return Response({"error": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        request_obj.status = new_status
        request_obj.save()
        return Response(RideRequestSerializer(request_obj).data)





class CreateRatingView(generics.CreateAPIView):
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        ride_id = self.request.data.get('ride')
        rated_user_id = self.request.data.get('rated_user')

        # Validation
        if not ride_id or not rated_user_id:
            raise serializers.ValidationError("Ride ID and rated user ID are required.")
        if int(rated_user_id) == self.request.user.id:
            raise serializers.ValidationError("You cannot rate yourself.")

        serializer.save(
            rater=self.request.user,
            rated_user_id=rated_user_id
        )


class UserRatingsView(generics.ListAPIView):
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # View all ratings received by the logged-in user
        return Rating.objects.filter(rated_user=self.request.user)
