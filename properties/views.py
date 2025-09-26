from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Property, PropertyType, Agent, ContactRequest, Review
from .forms import ContactRequestForm, ReviewForm, CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm


def home(request):
    """Главная страница"""
    featured_properties = Property.objects.filter(
        is_featured=True, 
        status='available'
    )[:6]
    
    recent_properties = Property.objects.filter(
        status='available'
    ).order_by('-created_at')[:6]
    
    context = {
        'featured_properties': featured_properties,
        'recent_properties': recent_properties,
    }
    return render(request, 'properties/home.html', context)


def property_list(request):
    """Список всех квартир"""
    properties = Property.objects.filter(status='available')
    
    # Фильтрация
    property_type = request.GET.get('type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    min_rooms = request.GET.get('min_rooms')
    max_rooms = request.GET.get('max_rooms')
    city = request.GET.get('city')
    search = request.GET.get('search')
    
    if property_type:
        properties = properties.filter(property_type_id=property_type)
    
    if min_price:
        properties = properties.filter(price__gte=min_price)
    
    if max_price:
        properties = properties.filter(price__lte=max_price)
    
    if min_rooms:
        properties = properties.filter(rooms__gte=min_rooms)
    
    if max_rooms:
        properties = properties.filter(rooms__lte=max_rooms)
    
    if city:
        properties = properties.filter(city__icontains=city)
    
    if search:
        properties = properties.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(address__icontains=search)
        )
    
    # Сортировка
    sort_by = request.GET.get('sort', '-created_at')
    properties = properties.order_by(sort_by)
    
    # Пагинация
    paginator = Paginator(properties, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    property_types = PropertyType.objects.all()
    
    context = {
        'page_obj': page_obj,
        'property_types': property_types,
        'current_filters': {
            'type': property_type,
            'min_price': min_price,
            'max_price': max_price,
            'min_rooms': min_rooms,
            'max_rooms': max_rooms,
            'city': city,
            'search': search,
            'sort': sort_by,
        }
    }
    return render(request, 'properties/property_list.html', context)


def property_detail(request, pk):
    """Детальная страница квартиры"""
    property_obj = get_object_or_404(Property, pk=pk)
    
    # Увеличиваем счетчик просмотров
    property_obj.views_count += 1
    property_obj.save(update_fields=['views_count'])
    
    # Получаем похожие объекты
    similar_properties = Property.objects.filter(
        property_type=property_obj.property_type,
        status='available'
    ).exclude(pk=pk)[:4]
    
    # Получаем отзывы
    reviews = property_obj.reviews.filter(is_approved=True)
    
    # Формы
    contact_form = ContactRequestForm()
    review_form = ReviewForm()
    
    if request.method == 'POST':
        if 'contact_form' in request.POST:
            contact_form = ContactRequestForm(request.POST)
            if contact_form.is_valid():
                contact_request = contact_form.save(commit=False)
                contact_request.property = property_obj
                contact_request.save()
                messages.success(request, 'Ваша заявка отправлена! Мы свяжемся с вами в ближайшее время.')
                return redirect('property_detail', pk=pk)
        
        elif 'review_form' in request.POST:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.property = property_obj
                review.save()
                messages.success(request, 'Спасибо за ваш отзыв! Он будет опубликован после модерации.')
                return redirect('property_detail', pk=pk)
    
    context = {
        'property': property_obj,
        'similar_properties': similar_properties,
        'reviews': reviews,
        'contact_form': contact_form,
        'review_form': review_form,
    }
    return render(request, 'properties/property_detail.html', context)


def agents_list(request):
    """Список агентов"""
    agents = Agent.objects.filter(is_active=True)
    context = {
        'agents': agents,
    }
    return render(request, 'properties/agents_list.html', context)


def agent_detail(request, pk):
    """Детальная страница агента"""
    agent = get_object_or_404(Agent, pk=pk, is_active=True)
    agent_properties = Property.objects.filter(agent=agent, status='available')
    
    context = {
        'agent': agent,
        'agent_properties': agent_properties,
    }
    return render(request, 'properties/agent_detail.html', context)


def about(request):
    """О компании"""
    agents_count = Agent.objects.filter(is_active=True).count()
    properties_count = Property.objects.filter(status='available').count()
    sold_count = Property.objects.filter(status='sold').count()
    
    context = {
        'agents_count': agents_count,
        'properties_count': properties_count,
        'sold_count': sold_count,
    }
    return render(request, 'properties/about.html', context)


def contact(request):
    """Контакты"""
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        # Здесь можно добавить логику отправки email
        messages.success(request, 'Ваше сообщение отправлено! Мы свяжемся с вами в ближайшее время.')
        return redirect('contact')
    
    return render(request, 'properties/contact.html')


def register_view(request):
    """Регистрация пользователя"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name}! Регистрация прошла успешно.')
            return redirect('profile')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'properties/register.html', {'form': form})


def login_view(request):
    """Авторизация пользователя"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name}!')
            return redirect('profile')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'properties/login.html', {'form': form})


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('home')


@login_required
def profile_view(request):
    """Профиль пользователя"""
    try:
        agent = request.user.agent
    except Agent.DoesNotExist:
        # Если у пользователя нет профиля агента, создаем его
        agent = Agent.objects.create(
            user=request.user,
            phone='',
            bio='',
            experience_years=0
        )
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=agent, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=agent, user=request.user)
    
    # Получаем недвижимость пользователя (если он агент)
    user_properties = Property.objects.filter(agent=agent)
    
    context = {
        'form': form,
        'agent': agent,
        'user_properties': user_properties,
    }
    return render(request, 'properties/profile.html', context)

