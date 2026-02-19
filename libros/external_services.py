import requests
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class GoogleBooksAPI:
    """Cliente para Google Books API"""
    
    BASE_URL = 'https://www.googleapis.com/books/v1/volumes'
    API_KEY = 'AIzaSyCGa3vG58fXevpmhH3oU-9Q9RqU_AI9RUU' # 👈 Agrega tu llave
    TIMEOUT = 10  # segundos

    @classmethod
    def buscar_libro(cls, isbn):
        isbn_limpio = str(isbn).replace('-', '').replace(' ', '')
        # Agregamos la key a la URL
        url = f"{cls.BASE_URL}?q=isbn:{isbn_limpio}&key={cls.API_KEY}"
    
        print(f"🔍 Consultando: {url}") # Debug temporal en consola
    
        try:
            response = requests.get(url, timeout=cls.TIMEOUT)
            if response.status_code == 429:
                logger.error("Rate limit excedido en Google Books")
                return {"error": "limit_exceeded"}

            response.raise_for_status()
        
            data = response.json()
            print(f"📊 Items encontrados: {data.get('totalItems')}") # Debug temporal
        
            if data.get('totalItems', 0) > 0:
                return cls._parsear_libro(data['items'][0])
        
            logger.info(f'Libro con ISBN {isbn_limpio} no encontrado')
            return None
        
        except requests.RequestException as e:
            # ⚠️ Esto es clave: si hay un error de SSL o red, lo verás aquí
            logger.error(f'Error de conexión con Google Books: {str(e)}')
            print(f"❌ ERROR: {e}") 
            return None
    
    
    @classmethod
    def _parsear_libro(cls, item):
        """Parsear respuesta de Google Books"""
        volume_info = item.get('volumeInfo', {})
        
        return {
            'titulo': volume_info.get('title'),
            'subtitulo': volume_info.get('subtitle', ''),
            'autores': volume_info.get('authors', []),
            'editorial': volume_info.get('publisher'),
            'fecha_publicacion': volume_info.get('publishedDate'),
            'descripcion': volume_info.get('description'),
            'paginas': volume_info.get('pageCount'),
            'categorias': volume_info.get('categories', []),
            'imagen_portada': volume_info.get('imageLinks', {}).get('thumbnail'),
            'idioma': volume_info.get('language'),
            'isbn_10': cls._extraer_isbn(volume_info, 'ISBN_10'),
            'isbn_13': cls._extraer_isbn(volume_info, 'ISBN_13'),
        }
    
    @classmethod
    def _extraer_isbn(cls, volume_info, tipo):
        """Extraer ISBN específico"""
        identifiers = volume_info.get('industryIdentifiers', [])
        for identifier in identifiers:
            if identifier.get('type') == tipo:
                return identifier.get('identifier')
        return None