from django.contrib import admin

from .models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                     ShoppingCart, Tag)


class BaseNameAdmin(admin.ModelAdmin):
    """Базовый админ-класс с поиском по названию."""

    search_fields = ('name',)


@admin.register(Tag)
class TagAdmin(BaseNameAdmin):
    """Админка тегов."""

    list_display = ('id', 'name', 'slug')


@admin.register(Ingredient)
class IngredientAdmin(BaseNameAdmin):
    """Админка ингредиентов."""

    list_display = ('id', 'name', 'measurement_unit')


class RecipeIngredientInline(admin.TabularInline):
    """Инлайн ингредиентов."""

    model = RecipeIngredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    """Админка рецептов."""

    list_display = ('id', 'name', 'author', 'favorites_count')
    search_fields = ('name', 'author__username', 'author__email')
    list_filter = ('tags',)
    inlines = (RecipeIngredientInline,)

    @admin.display(description='В избранном')
    def favorites_count(self, recipe):
        return recipe.favorites.count()


@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
    """Админка ингредиентов в рецептах."""

    list_display = ('id', 'recipe', 'ingredient', 'amount')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Админка избранного."""

    list_display = ('id', 'user', 'recipe')


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    """Админка списка покупок."""

    list_display = ('id', 'user', 'recipe')
