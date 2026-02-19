import os
import random
from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from libros.models import Categoria, Autor, Libro, Prestamo

# 1. Crear un Superusuario (para el campo creado_por)
admin_user, _ = User.objects.get_or_create(
    username='admin2', 
    defaults={'is_staff': True, 'is_superuser': True}
)
if _: admin_user.set_password('123456'); admin_user.save()

print("--- Iniciando población de base de datos ---")

# 2. Categorías (5)
categorias_nombres = [
    ('Ficción', 'Obras narrativas de imaginación.'),
    ('Realismo Mágico', 'Elementos fantásticos en un entorno realista.'),
    ('Poesía', 'Expresión literaria de la belleza o el sentimiento.'),
    ('Historia', 'Relatos y análisis de sucesos pasados.'),
    ('Ensayo', 'Textos en prosa que analizan un tema libre.')
]
categorias_objs = []
for nom, desc in categorias_nombres:
    cat, created = Categoria.objects.get_or_create(nombre=nom, defaults={'descripcion': desc})
    categorias_objs.append(cat)
print(f"✅ {len(categorias_objs)} Categorías listas.")

# 3. Autores Latinoamericanos (5)
autores_data = [
    ('Gabriel', 'García Márquez', '1927-03-06', 'Colombia', 'Premio Nobel de Literatura 1982.'),
    ('Isabel', 'Allende', '1942-08-02', 'Chile', 'Escritora viva más leída de lengua española.'),
    ('Jorge Luis', 'Borges', '1899-08-24', 'Argentina', 'Maestro del cuento y el ensayo filosófico.'),
    ('Laura', 'Esquivel', '1950-09-30', 'México', 'Famosa por Como agua para chocolate.'),
    ('Julio', 'Cortázar', '1914-08-26', 'Argentina', 'Figura clave del boom latinoamericano.')
]
autores_objs = []
for nom, ape, fecha, pais, bio in autores_data:
    autor, created = Autor.objects.get_or_create(
        nombre=nom, apellido=ape, 
        defaults={'fecha_nacimiento': fecha, 'pais_origen': pais, 'biografia': bio}
    )
    autores_objs.append(autor)
print(f"✅ {len(autores_objs)} Autores listos.")

# 4. Libros (5)
libros_data = [
    ('Cien años de soledad', '9780307474728', autores_objs[0], categorias_objs[1], 550.00),
    ('La casa de los espíritus', '9781501117015', autores_objs[1], categorias_objs[1], 420.50),
    ('El Aleph', '9788420633114', autores_objs[2], categorias_objs[0], 310.00),
    ('Como agua para chocolate', '9780385721233', autores_objs[3], categorias_objs[0], 280.00),
    ('Rayuela', '9788466331906', autores_objs[4], categorias_objs[0], 490.99)
]
libros_objs = []
for i, (tit, isbn, aut, cat, precio) in enumerate(libros_data):
    libro, created = Libro.objects.get_or_create(
        isbn=isbn,
        defaults={
            'titulo': tit,
            'autor': aut,
            'categoria': cat,
            'precio': Decimal(str(precio)),
            'stock': 10,
            'creado_por': admin_user,
            'valoracion': Decimal(str(random.uniform(4.0, 5.0)))
        }
    )
    libros_objs.append(libro)
print(f"✅ {len(libros_objs)} Libros listos.")

# 5. Préstamos (5)
for i in range(5):
    Prestamo.objects.create(
        libro=libros_objs[i],
        usuario=admin_user,
        fecha_devolucion_esperada=date.today() + timedelta(days=7),
        estado='activo',
        notas=f"Préstamo de prueba {i+1}"
    )
print(f"✅ 5 Préstamos listos.")
print("--- 🎉 Población completada exitosamente ---")