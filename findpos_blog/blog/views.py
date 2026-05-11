from rest_framework.generics import ListAPIView, CreateAPIView, RetrieveUpdateDestroyAPIView, ListCreateAPIView, \
    RetrieveUpdateAPIView
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from .filters import PostMoneyFilter
from .permissions import IsSuperUser, IsStaffOrIsAuthorOrReadonly, IsNotAuthenticated, IsSuperOrIsAuthorOrReadonly
from .models import Post, Field, University, Degree
from .serializers import PostSerializer, UserSerializer, UserCreateSerializer, UserSignupSerializer, \
    PostCreateSerializer, UserProfileSerializer, PostAutoCreateSerializer, PostDetailSerializer


# Create your views here.
class PostList(ListAPIView):
    queryset = Post.objects.filter(status=True).order_by('-created')
    print(str(queryset.query))
    serializer_class = PostSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = PostMoneyFilter


class OwnerPostList(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Post.objects.filter(author=user)


class UsersPostList(ListAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        username = self.kwargs['username']
        user_id = get_object_or_404(User, username=username)
        return Post.objects.filter(author=user_id, status=True)


class PostAutoCreate(CreateAPIView):
    queryset = Post.objects.all()
    permission_classes = [IsSuperUser]
    serializer_class = PostAutoCreateSerializer

    def perform_create(self, serializer):
        field_name = self.request.data.get("field")
        university_name = self.request.data.get('university')
        field, _ = Field.objects.get_or_create(name=field_name)
        degree_ids = self.request.data.get('degree', [])
        degrees = Degree.objects.filter(id__in=degree_ids)
        university, _ = University.objects.get_or_create(name=university_name)
        serializer.save(field=field, university=university)
        serializer.instance.degree.set(degrees)


class PostCreate(CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PostCreateSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetail(RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostDetailSerializer
    permission_classes = [IsStaffOrIsAuthorOrReadonly]


class UserList(ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]


class UserDetail(RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsSuperUser]


class UserProfile(RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsSuperOrIsAuthorOrReadonly]



class UserCreate(CreateAPIView):
    serializer_class = UserCreateSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        password = serializer.validated_data['password']
        hashed_password = make_password(password)
        serializer.save(password=hashed_password)


class UserSignup(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSignupSerializer
    permission_classes = [IsNotAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        password = make_password(serializer.validated_data['password'])
        serializer.validated_data['password'] = password

        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)

        return Response({
            'message': 'User created successfully.'
        }, status=status.HTTP_201_CREATED, headers=headers)
