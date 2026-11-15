import io

from django.contrib.auth import get_user_model
from django.db.models import F, Sum
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django_filters.rest_framework import DjangoFilterBackend
from djoser.views import UserViewSet as DjoserUserViewSet
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import (IsAuthenticated,
                                        IsAuthenticatedOrReadOnly)
from rest_framework.response import Response

from recipes.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                            ShoppingCart, Tag)
from users.models import Subscription

from .filters import IngredientFilter, RecipeFilter
from .permissions import IsAuthorOrReadOnly
from .serializers import (AvatarSerializer, IngredientSerializer,
                          RecipeCreateSerializer, RecipeSerializer,
                          SubscriptionCreateSerializer, SubscriptionSerializer,
                          TagSerializer, UserSerializer)

User = get_user_model()


class CreateDestroyMixin:
    """Миксин для добавления/удаления связи (избранное, корзина, подписка)."""

    def _add_or_remove(self, model, user, recipe=None, author=None):
        """Общая логика добавления/удаления."""
        if self.request.method == 'POST':
            kwargs = {'user': user}
            if recipe is not None:
                kwargs['recipe'] = recipe
            if author is not None:
                kwargs['author'] = author
            _, created = model.objects.get_or_create(**kwargs)
            if not created:
                raise serializers.ValidationError(
                    'Объект уже добавлен.'
                )
            return Response(status=status.HTTP_201_CREATED)

        kwargs = {'user': user}
        if recipe is not None:
            kwargs['recipe'] = recipe
        if author is not None:
            kwargs['author'] = author
        deleted, _ = model.objects.filter(**kwargs).delete()
        if not deleted:
            raise serializers.ValidationError(
                'Объекта нет в списке.'
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """Вьюсет тегов."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    pagination_class = None


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    """Вьюсет ингредиентов."""

    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    pagination_class = None
    filter_backends = (DjangoFilterBackend,)
    filterset_class = IngredientFilter


class RecipeViewSet(CreateDestroyMixin, viewsets.ModelViewSet):
    """Вьюсет рецептов."""

    queryset = Recipe.objects.all()
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)
    filter_backends = (DjangoFilterBackend,)
    filterset_class = RecipeFilter

    def get_serializer_class(self):
        if self.action in {'create', 'update', 'partial_update'}:
            return RecipeCreateSerializer
        return RecipeSerializer

    @action(
        detail=True,
        methods=('post', 'delete'),
        permission_classes=(IsAuthenticated,),
    )
    def favorite(self, request, pk=None):
        """Добавление/удаление из избранного."""
        recipe = get_object_or_404(Recipe, pk=pk)
        return self._add_or_remove(Favorite, request.user, recipe=recipe)

    @action(
        detail=True,
        methods=('post', 'delete'),
        permission_classes=(IsAuthenticated,),
    )
    def shopping_cart(self, request, pk=None):
        """Добавление/удаление из списка покупок."""
        recipe = get_object_or_404(Recipe, pk=pk)
        return self._add_or_remove(ShoppingCart, request.user, recipe=recipe)

    @action(
        detail=False,
        methods=('get',),
        permission_classes=(IsAuthenticated,),
    )
    def download_shopping_cart(self, request):
        """Скачать список покупок."""
        ingredients = RecipeIngredient.objects.filter(
            recipe__shopping_cart__user=request.user
        ).values(
            name=F('ingredient__name'),
            measurement_unit=F('ingredient__measurement_unit'),
        ).annotate(total=Sum('amount')).order_by('name')

        text = 'Список покупок:\n\n'
        text += '\n'.join(
            (
                f'{index}. {item["name"]} — {item["total"]} '
                f'{item["measurement_unit"]}'
            )
            for index, item in enumerate(ingredients, 1)
        )
        file = io.BytesIO(text.encode('utf-8'))
        return FileResponse(
            file,
            as_attachment=True,
            filename='shopping_cart.txt',
            content_type='text/plain',
        )

    @action(
        detail=True,
        methods=('get',),
        permission_classes=(IsAuthenticated,),
    )
    def get_link(self, request, pk=None):
        """Короткая ссылка на рецепт."""
        recipe = self.get_object()
        short_path = reverse('recipe-short-link', kwargs={'pk': recipe.pk})
        short_link = request.build_absolute_uri(short_path)
        return Response({'short-link': short_link})


class UserViewSet(CreateDestroyMixin, DjoserUserViewSet):
    """Вьюсет пользователей."""

    queryset = User.objects.all()
    serializer_class = UserSerializer

    @action(
        detail=False,
        methods=('get',),
        permission_classes=(IsAuthenticated,),
    )
    def subscriptions(self, request):
        """Мои подписки."""
        authors = User.objects.filter(following__user=request.user)
        page = self.paginate_queryset(authors)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(
        detail=True,
        methods=('post', 'delete'),
        permission_classes=(IsAuthenticated,),
    )
    def subscribe(self, request, id=None):
        """Подписка/отписка."""
        author = get_object_or_404(User, pk=id)

        if request.method == 'POST':
            serializer = SubscriptionCreateSerializer(
                data={'author': author.id},
                context={'request': request}
            )
            serializer.is_valid(raise_exception=True)

            _, created = Subscription.objects.get_or_create(
                user=request.user, author=author
            )
            if not created:
                raise serializers.ValidationError('Вы уже подписаны.')

            return Response(
                SubscriptionSerializer(
                    author, context={'request': request}
                ).data,
                status=status.HTTP_201_CREATED,
            )

        deleted, _ = Subscription.objects.filter(
            user=request.user, author=author
        ).delete()
        if not deleted:
            raise serializers.ValidationError('Вы не подписаны.')
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=False,
        methods=('put', 'delete'),
        permission_classes=(IsAuthenticated,),
        url_path='me/avatar',
    )
    def avatar(self, request):
        """Управление аватаром."""
        user = request.user

        if request.method == 'PUT':
            serializer = AvatarSerializer(
                user, data=request.data
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

        user.avatar.delete()
        user.avatar = None
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
