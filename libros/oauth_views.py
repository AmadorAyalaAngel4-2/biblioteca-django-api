from django.conf import settings
from django.contrib.auth import get_user_model
from django.shortcuts import redirect  # ← IMPORTAR REDIRECT
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from urllib.parse import urlencode  # ← IMPORTAR URLENCODE
import requests
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def google_oauth_callback(request):
    # 1. Obtener el código
    code = request.data.get('code') or request.query_params.get('code')
    error = request.query_params.get('error')

    # Si hay error de Google, redirigir al frontend con el error
    if error:
        return redirect(f'{settings.FRONTEND_URL}?error={error}')

    if not code:
        return Response({'error': 'Código requerido'}, status=400)

    try:
        # 2. Intercambiar código por token de Google
        token_url = 'https://oauth2.googleapis.com/token'
        google_config = settings.SOCIALACCOUNT_PROVIDERS['google']['APP']
        
        token_data = {
            'code': code,
            'client_id': google_config['client_id'],
            'client_secret': google_config['secret'],
            # ⚠️ IMPORTANTE: Usa 127.0.0.1 para coincidir con tu redirect_uri de Google Cloud
            'redirect_uri': settings.GOOGLE_REDIRECT_URI, 
            'grant_type': 'authorization_code'
        }
        
        token_response = requests.post(token_url, data=token_data)
        
        # Si Google rechaza el código (ej. redirect_uri mismatch), capturamos el error
        if not token_response.ok:
            return Response({'error': 'Google rechazó el código', 'details': token_response.json()}, status=400)
            
        google_access_token = token_response.json().get('access_token')

        # 3. Obtener info del usuario
        userinfo_response = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {google_access_token}'}
        )
        user_data = userinfo_response.json()
        email = user_data.get('email')

        # 4. Crear/Actualizar usuario Django
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
                'first_name': user_data.get('given_name', ''),
                'last_name': user_data.get('family_name', ''),
            }
        )
        
        # 5. Generar nuestros tokens JWT
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        # ---------------------------------------------------------
        # AQUÍ ESTÁ LA SOLUCIÓN MÁGICA
        # ---------------------------------------------------------
        
        # Si la petición vino del navegador (GET), REDIRIGIMOS al HTML
        if request.method == 'GET':
            base_frontend_url = settings.FRONTEND_URL
            
            # Preparamos los parámetros para enviarlos a tu HTML
            params = urlencode({
                'access': access_token,
                'refresh': refresh_token,
                'username': user.username,
                'email': user.email,
                'picture': user_data.get('picture', '')
            })
            
            # El usuario viaja a: http://.../oauth/login/?access=ey...&refresh=ey...
            return redirect(f'{base_frontend_url}?{params}')

        # Si la petición fue POST (por si lo usas vía API directa), devolvemos JSON
        return Response({
            'access': access_token,
            'refresh': refresh_token,
            'user': {'email': user.email}
        })

    except Exception as e:
        logger.error(f"Error: {e}")
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def google_oauth_redirect(request):
    """
    Endpoint que redirige al usuario a Google para autorización
    
    GET /api/auth/google/redirect/
    
    Devuelve la URL a la que el frontend debe redirigir al usuario
    """
    
    google_config = settings.SOCIALACCOUNT_PROVIDERS['google']['APP']
    scopes = settings.SOCIALACCOUNT_PROVIDERS['google']['SCOPE']
    
    # Construir parámetros como diccionario para usar urlencode
    params = {
        'client_id': google_config["client_id"],
        'redirect_uri': settings.GOOGLE_REDIRECT_URI,  # Usar 127.0.0.1
        'scope': " ".join(scopes),
        'response_type': 'code',
        'access_type': 'offline',
        'prompt': 'consent',
    }
    
    # Construir URL con urlencode para codificar correctamente los parámetros
    auth_url = f'https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}'  # ← USAR URLENCODE
    
    return Response({
        'auth_url': auth_url
    }, status=status.HTTP_200_OK)