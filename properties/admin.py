from django.contrib import admin
from .models import Property, PropertyType, Agent, PropertyImage, ContactRequest, Review


@admin.register(PropertyType)
class PropertyTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'experience_years', 'is_active']
    list_filter = ['is_active', 'experience_years']
    search_fields = ['user__first_name', 'user__last_name', 'phone']


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'area', 'rooms', 'city', 'status', 'agent', 'created_at']
    list_filter = ['status', 'property_type', 'city', 'created_at']
    search_fields = ['title', 'address', 'city']
    inlines = [PropertyImageInline]
    readonly_fields = ['views_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'property_type', 'price', 'area', 'rooms')
        }),
        ('Расположение', {
            'fields': ('address', 'city', 'district')
        }),
        ('Характеристики', {
            'fields': ('floor', 'total_floors', 'year_built', 'condition', 'features')
        }),
        ('Агент и статус', {
            'fields': ('agent', 'status', 'is_featured')
        }),
        ('Статистика', {
            'fields': ('views_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'property', 'request_type', 'created_at', 'is_processed']
    list_filter = ['request_type', 'is_processed', 'created_at']
    search_fields = ['name', 'phone', 'email']
    readonly_fields = ['created_at']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['name', 'property', 'rating', 'created_at', 'is_approved']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['name', 'comment']
    readonly_fields = ['created_at']

