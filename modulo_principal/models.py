from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Categoria(models.Model):
    nombre = models.CharField(
        max_length=100, unique=True, verbose_name="Nombre de Categoría"
    )
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name="productos",
        verbose_name="Categoría",
    )
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Producto")
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    stock = models.IntegerField(default=0, verbose_name="Stock Disponibilidad")
    activo = models.BooleanField(default=True, verbose_name="¿Está Activo?")

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} (Stock: {self.stock} - ${self.precio})"

    def reducir_stock(self, cantidad):

        if cantidad > self.stock:
            raise ValidationError(
                f"Stock insuficiente para {self.nombre}. Stock actual: {self.stock}"
            )
        self.stock -= cantidad
        self.save()


class Venta(models.Model):
    cliente = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="ventas", verbose_name="Cliente"
    )
    fecha = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    total = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.00, verbose_name="Monto Total"
    )

    class Meta:
        verbose_name = "Venta"
        verbose_name_plural = "Ventas"
        ordering = ["-fecha"]

    def __str__(self):
        return f"Venta #{self.id} - Cliente: {self.cliente.username} - Total: ${self.total}"


class DetalleVenta(models.Model):
    venta = models.ForeignKey(
        Venta, on_delete=models.CASCADE, related_name="detalles", verbose_name="Venta"
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles_venta",
        verbose_name="Producto",
    )
    cantidad = models.IntegerField(verbose_name="Cantidad")
    precio_unitario = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Precio Unitario"
    )
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Subtotal"
    )

    class Meta:
        verbose_name = "Detalle de Venta"
        verbose_name_plural = "Detalles de Venta"

    def save(self, *args, **kwargs):
        # Cálculo atómico del subtotal antes de guardar
        if self.precio_unitario is None:
            self.precio_unitario = self.producto.precio
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Detalle #{self.id} (Venta #{self.venta.id}): {self.cantidad} x {self.producto.nombre}"
