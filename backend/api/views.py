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
from .permissions import IsAuthorOrAdminOrReadOnly
from .serializers import (AvatarSerializer, IngredientSerializer,
                          RecipeCreateSerializer, RecipeSerializer,
                          RecipeShortSerializer, SubscriptionCreateSerializer,
                          SubscriptionSerializer, TagSerializer,
                          UserSerializer)

User = get_user_model()


class CreateDestroyMixin:
    """Миксин для добавления/удаления связи (избранное, корзина, подписка)."""

    def _add_or_remove(self, model, user, recipe=None, author=None):
        kwargs = {}
        if recipe is not None:
            kwargs['recipe'] = recipe
        if author is not None:
            kwargs['author'] = author

        if self.request.method == 'POST':
            if model.objects.filter(user=user, **kwargs).exists():
                raise serializers.ValidationError('Объект уже добавлен.')
            model.objects.create(user=user, **kwargs)
            if recipe is not None:
                return Response(
                    RecipeShortSerializer(
                        recipe, context={'request': self.request}
                    ).data,
                    status=status.HTTP_201_CREATED,
                )
            return Response(status=status.HTTP_201_CREATED)

        deleted, _ = model.objects.filter(user=user, **kwargs).delete()
        if not deleted:
            raise serializers.ValidationError('Объекта нет в списке.')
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
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrAdminOrReadOnly)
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

        lines = ['Список покупок:', '']
        for index, item in enumerate(ingredients, 1):
            name = item['name']
            total = item['total']
            unit = item['measurement_unit']
            lines.append(f'{index}. {name} — {total} {unit}')

        text = '\n'.join(lines)
        file = io.BytesIO(text.encode('utf-8'))
        return FileResponse(
            file,
            as_attachment=True,
            filename='shopping_cart.txt',
            content_type='text/plain',
        )

    @action(detail=True)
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
        permission_classes=(IsAuthenticated,),
    )
    def subscriptions(self, request):
        """Мои подписки."""
        authors = User.objects.filter(following__user=request.user)
        page = self.paginate_queryset(authors)
        serializer = SubscriptionSerializer(
            page,
            many=True,
            context=self.get_serializer_context(),
        )
        return self.get_paginated_response(serializer.data)

    @action(
        detail=True,
        methods=('post',),
        permission_classes=(IsAuthenticated,),
    )
    def subscribe(self, request, id=None):
        """Подписка на автора."""
        author = get_object_or_404(User, pk=id)
        serializer = SubscriptionCreateSerializer(
            data={'author': author.id}, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            SubscriptionSerializer(
                author,
                context={'request': request}
            ).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=('delete',),
        permission_classes=(IsAuthenticated,),
    )
    def unsubscribe(self, request, id=None):
        """Отписка от автора."""
        author = get_object_or_404(User, pk=id)
        subscription = get_object_or_404(
            Subscription, user=request.user, author=author
        )
        subscription.delete()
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

        if user.avatar:
            user.avatar.delete()
            user.avatar = None
            user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
