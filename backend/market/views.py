from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from ratelimit.decorators import ratelimit
from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.request import Request

from .forms import RegistrationForm, ProductForm
from .models import FarmerProfile, Product
from .serializers import RegisterSerializer, ProductSerializer
from .permissions import IsOwnerOrReadOnly
from .filters import ProductFilter
from .storage import SupabaseStorageClient


def home(request: HttpRequest) -> HttpResponse:
    queryset = Product.objects.select_related('farmer').order_by('-created_at')
    # Simple filters for UI
    q = request.GET.get('q')
    location = request.GET.get('location')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if q:
        queryset = queryset.filter(product_name__icontains=q)
    if location:
        queryset = queryset.filter(location__icontains=location)
    if min_price:
        queryset = queryset.filter(price__gte=min_price)
    if max_price:
        queryset = queryset.filter(price__lte=max_price)

    return render(request, 'market/home.html', {
        'products': queryset,
        'filters': {'q': q or '', 'location': location or '', 'min_price': min_price or '', 'max_price': max_price or ''}
    })


@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def register(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1'],
            )
            FarmerProfile.objects.create(
                user=user,
                name=form.cleaned_data['name'],
                location=form.cleaned_data['location'],
                contact_number=form.cleaned_data['contact_number'],
            )
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'market/register.html', {'form': form})


@ratelimit(key='ip', rate='20/m', method='POST', block=True)
def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'market/login.html')


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    farmer = getattr(request.user, 'farmer_profile', None)
    products = Product.objects.filter(farmer=farmer).order_by('-created_at') if farmer else []
    return render(request, 'market/dashboard.html', {'products': products})


@login_required
def product_create(request: HttpRequest) -> HttpResponse:
    farmer = getattr(request.user, 'farmer_profile', None)
    if farmer is None:
        messages.error(request, 'You must be a farmer to create products')
        return redirect('dashboard')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = farmer
            # Handle Supabase upload if configured
            image_file = request.FILES.get('photo')
            if image_file is not None:
                client = SupabaseStorageClient()
                if client.is_configured:
                    url = client.upload_image(image_file.read(), image_file.content_type)
                    if url:
                        product.photo_url = url
                        product.photo = None
                # If not configured, local file will be saved by form
            product.save()
            messages.success(request, 'Product created')
            return redirect('dashboard')
    else:
        form = ProductForm()
    return render(request, 'market/product_form.html', {'form': form, 'action': 'Create'})


@login_required
def product_edit(request: HttpRequest, pk: int) -> HttpResponse:
    farmer = getattr(request.user, 'farmer_profile', None)
    product = get_object_or_404(Product, pk=pk, farmer=farmer)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            image_file = request.FILES.get('photo')
            if image_file is not None:
                client = SupabaseStorageClient()
                if client.is_configured:
                    url = client.upload_image(image_file.read(), image_file.content_type)
                    if url:
                        product.photo_url = url
                        product.photo = None
            product.save()
            messages.success(request, 'Product updated')
            return redirect('dashboard')
    else:
        form = ProductForm(instance=product)
    return render(request, 'market/product_form.html', {'form': form, 'action': 'Edit'})


@login_required
def product_delete(request: HttpRequest, pk: int) -> HttpResponse:
    farmer = getattr(request.user, 'farmer_profile', None)
    product = get_object_or_404(Product, pk=pk, farmer=farmer)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted')
        return redirect('dashboard')
    return render(request, 'market/product_delete_confirm.html', {'product': product})


# API
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filterset_class = ProductFilter
    search_fields = ['product_name', 'description', 'location']
    ordering_fields = ['created_at', 'price']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Product.objects.select_related('farmer').all()
        q = self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(product_name__icontains=q)
        return queryset

    def perform_create(self, serializer):
        serializer.save()


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_register(request: Request) -> Response:
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response({'id': user.id, 'username': user.username, 'email': user.email})


