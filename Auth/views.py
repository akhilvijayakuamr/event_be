from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserRegistrationSerializer, CustomTokenSerializer, EventSerializer
from rest_framework_simplejwt.exceptions import TokenError
from .models import CustomUser, Event
from .auth import get_user_from_token
from rest_framework_simplejwt.views import TokenObtainPairView
from .email import send_welcome_email
from rest_framework import mixins, viewsets
from rest_framework.exceptions import PermissionDenied

# Create your views here.

# User Registration View

class UserRegistrationView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            otp = send_welcome_email(serializer.data['email'])
            CustomUser.objects.filter(email=serializer.data['email']).update(otp=otp)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)      
        
    

# User SignIn View to be implemented

class UserSignInView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = CustomTokenSerializer  
        

    def post(self, request, *args, **kwargs):
        # SignIn logic to be implemented
        try:
            response = super().post(request, *args, **kwargs)
        except TokenError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        data = response.data 
        access_token = data.get("access")

        if access_token:
            user_id = get_user_from_token(access_token)
            user = CustomUser.objects.get(id=user_id)
            if user is None:
                return Response({"message": "User not found."}, status=status.HTTP_404_NOT_FOUND)
            response.data["email"] = user.email
            response.data["userId"] = user.id 
            response.data["message"] = "SignIn successful."

            return Response(response.data, status=status.HTTP_200_OK)
        else:
            return Response({"message": "User Does not exist"}, status=status.HTTP_400_BAD_REQUEST)
        



# Email Verification View

class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = request.data.get('email')
        otp = request.data.get('otp')

        if not email or not otp:
            return Response({"message": "Email and OTP are required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({"message": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        if user.otp == otp:
            user.is_verified = True
            user.otp = None 
            user.save()
            return Response({"message": "Email verified successfully."}, status=status.HTTP_200_OK)
        else:
            return Response({"message": "Invalid OTP."}, status=status.HTTP_400_BAD_REQUEST)
        


class EventViewSet(mixins.CreateModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin,
                   mixins.DestroyModelMixin,
                   mixins.ListModelMixin,
                   viewsets.GenericViewSet):
    

    # permission_classes = [IsAuthenticated]
    permission_classes = [AllowAny]
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_queryset(self):
        return Event.objects.all()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)   

    def perform_update(self, serializer):
        if serializer.instance.created_by != self.request.user:
            raise PermissionDenied("You do not have permission to edit this event.")
        serializer.save()

    def perform_destroy(self, instance):
        print(instance.created_by, self.request.user)
        if instance.created_by != self.request.user:
            raise PermissionDenied("You do not have permission to delete this event.")
        instance.delete()   


    

