from django.contrib import admin
from .models import User, Estimation


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('email', 'name')
    readonly_fields = ('id', 'created_at')


@admin.register(Estimation)
class EstimationAdmin(admin.ModelAdmin):
    list_display = ('project_type', 'industry', 'user', 'confidence_score', 'status', 'created_at')
    list_filter = ('status', 'industry', 'created_at')
    search_fields = ('project_type', 'industry', 'user__email')
    readonly_fields = ('id', 'created_at')
    raw_id_fields = ('user',)
