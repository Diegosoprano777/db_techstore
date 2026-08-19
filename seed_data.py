import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from modulo_principal.models import Categoria, Producto

def run_seed():
    print("--- Sembrando datos iniciales en la base de datos TechStore ---")

    
    user_aprendiz, created = User.objects.get_or_create(
        username='aprendiz_adso',
        defaults={
            'email': 'aprendiz@sena.edu.co',
            'first_name': 'Aprendiz',
            'last_name': 'SENA ADSO',
            'is_staff': True
        }
    )
    if created:
        user_aprendiz.set_password('clave_laboratorio_12345')
        user_aprendiz.save()
        print("[OK] Usuario 'aprendiz_adso' creado exitosamente con contraseña cifrada (PBKDF2).")
    else:
        print("[INFO] Usuario 'aprendiz_adso' ya existente.")

    
    admin_user, created_admin = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@techstore.co',
            'first_name': 'Admin',
            'last_name': 'TechStore',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created_admin:
        admin_user.set_password('admin123')
        admin_user.save()
        print("[OK] Superusuario 'admin' creado exitosamente.")

    
    cat_portatiles, _ = Categoria.objects.get_or_create(
        nombre="Portátiles y Laptops",
        defaults={'descripcion': "Equipos portátiles para trabajo y gaming."}
    )
    cat_monitores, _ = Categoria.objects.get_or_create(
        nombre="Monitores y Pantallas",
        defaults={'descripcion': "Pantallas de alta tasa de refresco y resolución."}
    )
    cat_perifericos, _ = Categoria.objects.get_or_create(
        nombre="Periféricos y Accesorios",
        defaults={'descripcion': "Teclados, mouses y audífonos para desarrolladores."}
    )

    print("[OK] Categorías creadas exitosamente.")

    
    productos_data = [
        {"categoria": cat_portatiles, "nombre": "Laptop Lenovo ThinkPad i7 16GB RAM", "precio": 3500000.00, "stock": 15, "activo": True},
        {"categoria": cat_portatiles, "nombre": "MacBook Air M2 256GB SSD", "precio": 5200000.00, "stock": 8, "activo": True},
        {"categoria": cat_monitores, "nombre": "Monitor Gaming 27'' 165Hz IPS", "precio": 1200000.00, "stock": 5, "activo": True},
        {"categoria": cat_perifericos, "nombre": "Teclado Mecánico RGB Red Switch", "precio": 250000.00, "stock": 3, "activo": True},
        {"categoria": cat_perifericos, "nombre": "Mouse Ergonómico Inalámbrico", "precio": 95000.00, "stock": 0, "activo": True},
    ]

    for p_info in productos_data:
        prod, created_p = Producto.objects.get_or_create(
            nombre=p_info["nombre"],
            defaults=p_info
        )
        if created_p:
            print(f"[OK] Producto '{prod.nombre}' agregado con stock: {prod.stock}.")


    print("--- Proceso de siembra finalizado exitosamente ---")

if __name__ == '__main__':
    run_seed()
