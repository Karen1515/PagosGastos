from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Autenticación
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Gastos
    path('gastos/', views.gasto_list, name='gasto_list'),
    path('gastos/crear/', views.gasto_create, name='gasto_create'),
    path('gastos/<int:pk>/', views.gasto_detail, name='gasto_detail'),
    path('gastos/<int:pk>/editar/', views.gasto_edit, name='gasto_edit'),
    path('gastos/<int:pk>/aprobar/', views.gasto_aprobar, name='gasto_aprobar'),
    path('gastos/<int:pk>/generar-pago/', views.gasto_generar_pago, name='gasto_generar_pago'),
    path('gastos/<int:pk>/cancelar/', views.gasto_cancelar, name='gasto_cancelar'),

    # Pagos
    path('pagos/', views.pago_list, name='pago_list'),
    path('pagos/<int:pk>/', views.pago_detail, name='pago_detail'),
    path('pagos/<int:pk>/marcar-pagado/', views.pago_marcar_pagado, name='pago_marcar_pagado'),

    # Cuentas Bancarias
    path('cuentas/', views.cuenta_list, name='cuenta_list'),
    path('cuentas/crear/', views.cuenta_create, name='cuenta_create'),
    path('cuentas/<int:pk>/', views.cuenta_detail, name='cuenta_detail'),
    path('cuentas/<int:pk>/editar/', views.cuenta_edit, name='cuenta_edit'),

    # Categorías
    path('categorias/', views.categoria_list, name='categoria_list'),
    path('categorias/crear/', views.categoria_create, name='categoria_create'),
    path('categorias/<int:pk>/editar/', views.categoria_edit, name='categoria_edit'),
]
