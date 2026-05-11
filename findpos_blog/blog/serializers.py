from rest_framework import serializers
from .models import Post, Field, Degree, University, User, Currency, Field, Country
from django.contrib.auth.models import User


class FieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Field
        fields = ['name']


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        exclude = ['status', "author", 'raw_data_id']


class PostSerializer(serializers.ModelSerializer):
    field = serializers.StringRelatedField()
    university = serializers.StringRelatedField()
    degree = serializers.StringRelatedField(many=True)
    author = serializers.StringRelatedField()
    currency = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Post
        exclude = ['raw_data_id', 'status', 'content']


class PostDetailSerializer(serializers.ModelSerializer):
    field = serializers.StringRelatedField()
    university = serializers.StringRelatedField()
    degree = serializers.StringRelatedField(many=True)
    author = serializers.StringRelatedField()
    currency = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Post
        exclude = ['raw_data_id', 'status']

    def to_internal_value(self, data):

        ret = super().to_internal_value(data)

        ret['field'] = Field.objects.get(name=data['field'])
        ret['university'] = University.objects.get(name=data['university'])
        ret['author'] = User.objects.get(username=data['author'])
        ret['currency'] = Currency.objects.get(currency_code=data['currency'])
        ret['country'] = Country.objects.get(name=data['country'])

        degree_names = data.get('degree', [])
        ret['degree'] = [Degree.objects.get(name=name) for name in degree_names]

        return ret

class PostAutoCreateSerializer(serializers.ModelSerializer):
    degree = serializers.PrimaryKeyRelatedField(many=True, queryset=Degree.objects.all())

    class Meta:
        model = Post
        exclude = ['field', 'university']


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # fields = '__all__'
        exclude = ['password']
        extra_kwargs = {
            'is_staff': {'read_only': True}
        }


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'


class UserSignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name']
        extra_kwargs = {
            'password': {'write_only': True},
        }
