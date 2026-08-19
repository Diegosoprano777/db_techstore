from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from modulo_principal.models import Categoria, Producto, Venta, DetalleVenta
from modulo_principal.forms import RegistroVentaForm

class TechStoreSecurityAndBusinessLogicTests(TestCase):

    def setUp(self):
        # Configuración de cliente de prueba
        self.client = Client()

        # 1. Crear categoría y productos de prueba
        self.categoria = Categoria.objects.create(
            nombre="Computadores",
            descripcion="Equipos de computación"
        )
        self.producto_con_stock = Producto.objects.create(
            categoria=self.categoria,
            nombre="Laptop Test",
            precio=1000.00,
            stock=5,
            activo=True
        )

        # 2. Crear usuario para pruebas con contraseña encriptada
        self.raw_password = 'ClaveSegura123$'
        self.user = User.objects.create_user(
            username='testuser',
            email='test@techstore.co',
            password=self.raw_password
        )

    def test_prueba_1_bloqueo_acceso_no_autorizado(self):
        """
        Prueba 1: Verificar que usuarios no autenticados sean bloqueados y
        redirigidos al formulario de login al intentar acceder a rutas protegidas.
        """
        response = self.client.get(reverse('listar_productos'))
        # Redirección esperada a /login/?next=/productos/
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_prueba_2_almacenamiento_encriptado_password(self):
        """
        Prueba 2: Verificar que las contraseñas no se almacenen en texto plano en auth_user,
        sino utilizando el algoritmo de cifrado hash PBKDF2 (pbkdf2_sha256$...).
        """
        user_db = User.objects.get(username='testuser')
        # La clave en BD debe iniciar con pbkdf2_sha256$ u otro hash Django configurado
        self.assertNotEqual(user_db.password, self.raw_password)
        self.assertTrue(user_db.password.startswith('pbkdf2_sha256$'))

    def test_prueba_3_regla_de_negocio_control_de_stock_excedido(self):
        """
        Prueba 3: Intentar vender una cantidad mayor al stock registrado para un producto.
        El sistema debe rechazar la transacción y mantener intacto el stock.
        """
        form_data = {
            'producto': self.producto_con_stock.id,
            'cantidad': 10  # Stock actual es 5
        }
        form = RegistroVentaForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Stock insuficiente', str(form.errors))

        # Verificar que el stock en la base de datos se mantiene en 5
        self.producto_con_stock.refresh_from_db()
        self.assertEqual(self.producto_con_stock.stock, 5)

    def test_prueba_3_regla_de_negocio_venta_exitosa_reduccion_stock(self):
        """
        Prueba 3 (Complemento): Venta exitosa debe reducir el stock atómicamente.
        """
        self.client.login(username='testuser', password=self.raw_password)
        response = self.client.post(reverse('registrar_venta'), {
            'producto': self.producto_con_stock.id,
            'cantidad': 2
        })
        self.assertEqual(response.status_code, 302)
        
        # Verificar reducción de stock (5 - 2 = 3)
        self.producto_con_stock.refresh_from_db()
        self.assertEqual(self.producto_con_stock.stock, 3)

        # Verificar creación de Venta y Detalle
        venta = Venta.objects.latest('id')
        self.assertEqual(venta.cliente, self.user)
        self.assertEqual(venta.total, 2000.00)

    def test_prueba_4_proteccion_csrf(self):
        """
        Prueba 4: Verificar la inclusión de la etiqueta de protección CSRF en el formulario HTML.
        """
        self.client.login(username='testuser', password=self.raw_password)
        response = self.client.get(reverse('registrar_venta'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
