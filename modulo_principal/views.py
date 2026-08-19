from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db import transaction
from .models import Producto, Categoria, Venta, DetalleVenta
from .forms import ProductoForm, CategoriaForm, RegistroVentaForm, RegistroUsuarioForm



def login_view(request):
    if request.user.is_authenticated:
        return redirect('listar_productos')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"¡Bienvenido de nuevo, {user.first_name or user.username}!")
                next_url = request.GET.get('next', 'listar_productos')
                return redirect(next_url)
        else:
            messages.error(request, "Usuario o contraseña incorrectos. Por favor verifique sus datos.")
    else:
        form = AuthenticationForm()

    return render(request, 'modulo_principal/login.html', {'form': form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('listar_productos')

    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"¡Cuenta creada exitosamente! Bienvenido {user.username}.")
            return redirect('listar_productos')
        else:
            messages.error(request, "Por favor corrija los errores en el formulario.")
    else:
        form = RegistroUsuarioForm()

    return render(request, 'modulo_principal/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('login')


@login_required(login_url='login')
def listar_productos(request):
    """Lista todos los productos en inventario con filtro opcional de categoría."""
    categoria_id = request.GET.get('categoria')
    categorias = Categoria.objects.all()
    
    if categoria_id:
        productos = Producto.objects.filter(categoria_id=categoria_id)
    else:
        productos = Producto.objects.all()

    return render(request, 'modulo_principal/productos_list.html', {
        'productos': productos,
        'categorias': categorias,
        'categoria_seleccionada': int(categoria_id) if categoria_id else None
    })


@login_required(login_url='login')
def crear_producto(request):
    """Vista para agregar un nuevo producto al inventario."""
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f"Producto '{producto.nombre}' creado exitosamente.")
            return redirect('listar_productos')
    else:
        form = ProductoForm()

    return render(request, 'modulo_principal/producto_form.html', {
        'form': form,
        'titulo': 'Agregar Nuevo Producto'
    })


@login_required(login_url='login')
def editar_producto(request, producto_id):
    """Vista para modificar un producto existente."""
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, f"Producto '{producto.nombre}' actualizado correctamente.")
            return redirect('listar_productos')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'modulo_principal/producto_form.html', {
        'form': form,
        'titulo': f'Editar Producto: {producto.nombre}',
        'producto': producto
    })


@login_required(login_url='login')
def registrar_venta(request):
    """
    Momento 2: Procesar la venta asociada al usuario mediante transacciones atómicas.
    Utiliza transaction.atomic() para asegurar que si falla la reducción de stock o
    el detalle, no se cree el registro de venta.
    """
    if request.method == 'POST':
        form = RegistroVentaForm(request.POST)
        if form.is_valid():
            producto = form.cleaned_data['producto']
            cantidad = form.cleaned_data['cantidad']

            try:
                # Transacción Atómica
                with transaction.atomic():
                    # 1. Crear cabecera de la venta
                    venta = Venta.objects.create(
                        cliente=request.user,
                        total=0.00
                    )

                    # 2. Crear detalle de la venta
                    detalle = DetalleVenta.objects.create(
                        venta=venta,
                        producto=producto,
                        cantidad=cantidad,
                        precio_unitario=producto.precio,
                        subtotal=producto.precio * cantidad
                    )

                    # 3. Actualizar el total de la venta
                    venta.total = detalle.subtotal
                    venta.save()

                    # 4. Reducir stock atómicamente
                    producto.reducir_stock(cantidad)

                messages.success(
                    request,
                    f"¡Venta #{venta.id} registrada exitosamente! Se vendieron {cantidad} unidad(es) de '{producto.nombre}' por un total de ${venta.total}."
                )
                return redirect('listar_ventas')

            except Exception as e:
                messages.error(request, f"Ocurrió un error al procesar la venta: {str(e)}")
        else:
            messages.error(request, "La transacción fue rechazada debido a errores en la validación.")
    else:
        form = RegistroVentaForm()

    productos = Producto.objects.filter(activo=True)
    return render(request, 'modulo_principal/registrar_venta.html', {
        'form': form,
        'productos': productos
    })


@login_required(login_url='login')
def listar_ventas(request):
    """Muestra el historial de ventas realizadas en el sistema."""
    if request.user.is_staff:
        ventas = Venta.objects.all().prefetch_related('detalles__producto', 'cliente')
    else:
        ventas = Venta.objects.filter(cliente=request.user).prefetch_related('detalles__producto', 'cliente')

    return render(request, 'modulo_principal/ventas_list.html', {'ventas': ventas})


@login_required(login_url='login')
def categorias_list(request):
    """Lista y creación rápida de categorías."""
    categorias = Categoria.objects.all()
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Categoría creada con éxito.")
            return redirect('categorias_list')
    else:
        form = CategoriaForm()

    return render(request, 'modulo_principal/categorias_list.html', {
        'categorias': categorias,
        'form': form
    })
