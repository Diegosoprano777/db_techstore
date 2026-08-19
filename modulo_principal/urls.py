from django.urls import path
from . import views

urlpatterns = [
    # Autenticación (Momento 3)
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Productos e Inventario (Momento 2 y 4)
    path('', views.listar_productos, name='index'),
    path('productos/', views.listar_productos, name='listar_productos'),
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/<int:producto_id>/editar/', views.editar_producto, name='editar_producto'),

    # Categorías
    path('categorias/', views.categorias_list, name='categorias_list'),

    # Ventas y Lógica de Negocio (Momento 2)
    path('ventas/', views.listar_ventas, name='listar_ventas'),
    path('ventas/registrar/', views.registrar_venta, name='registrar_venta'),
]
