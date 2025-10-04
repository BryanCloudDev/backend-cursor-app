"""
AI Food Planner - Backend Flask App
Planificador de comida con IA usando LangChain + Gemini
"""

import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
CORS(app)  # Permitir CORS para el frontend

# Configuración de Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Fallback local si Gemini no está disponible
FALLBACK_PLANS = {
    "breakfast": [
        "Avena con frutas y miel",
        "Tostadas integrales con aguacate y huevo",
        "Yogurt griego con granola y berries"
    ],
    "lunch": [
        "Ensalada de quinoa con vegetales",
        "Pollo a la plancha con arroz integral",
        "Salmón con brócoli al vapor"
    ],
    "dinner": [
        "Sopa de lentejas con pan integral",
        "Pasta integral con salsa de tomate",
        "Ensalada de garbanzos con vegetales"
    ]
}

def get_gemini_model():
    """Inicializar modelo Gemini con configuración optimizada"""
    try:
        print("🤖 Intentando conectar con Gemini...")
        
        GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
        if not GEMINI_API_KEY:
            print("❌ GEMINI_API_KEY no encontrada")
            raise ValueError("GEMINI_API_KEY no encontrada")
        
        print(f"🔑 Usando API Key: {GEMINI_API_KEY[:10]}...")
        
        model = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.3
        )
        
        print("✅ Modelo Gemini inicializado correctamente")
        return model
        
    except Exception as e:
        print(f"❌ Error inicializando Gemini: {e}")
        return None

def create_meal_plan_prompt(available_ingredients, diet_type, restrictions, cuisine_type):
    """Crear prompt optimizado para recetas con ingredientes disponibles"""
    return f"""Crea 1 receta usando SOLO estos ingredientes: {available_ingredients}

Preferencias:
- Dieta: {diet_type}
- Restricciones: {restrictions} 
- Cocina: {cuisine_type}

IMPORTANTE: 
- Usa SOLO los ingredientes listados
- NO incluyas ingredientes que no estén disponibles
- Añade solo condimentos básicos (sal, pimienta, aceite) si no están listados
- La lista de compras debe ser para condimentos básicos que falten

JSON:
{{
  "recipes": [{{
    "name": "Nombre del Plato",
    "description": "Descripción breve",
    "prep_time": "X min",
    "difficulty": "Fácil",
    "ingredients_needed": [
      {{"ingredient": "ingrediente_disponible", "amount": "cantidad", "available": true}}
    ],
    "instructions": ["Paso 1", "Paso 2", "Paso 3"],
    "nutrition": {{"calories": 400, "protein": "30g", "carbs": "50g", "fat": "10g"}},
    "servings": 2
  }}],
  "shopping_list": ["solo condimentos básicos que falten"],
  "tips": ["Consejos útiles"]
}}"""

def generate_fallback_recipes(available_ingredients, diet_type, restrictions, cuisine_type):
    """Generar recetas de fallback local"""
    import random
    
    # Recetas simples basadas en ingredientes comunes
    simple_recipes = [
        {
            "name": "Pasta con Salsa de Tomate",
            "description": "Pasta simple con salsa de tomate casera",
            "prep_time": "20 minutos",
            "difficulty": "Fácil",
            "ingredients_needed": [
                {"ingredient": "pasta", "amount": "200g", "available": True},
                {"ingredient": "tomate", "amount": "2 unidades", "available": True},
                {"ingredient": "ajo", "amount": "2 dientes", "available": True},
                {"ingredient": "aceite de oliva", "amount": "2 cucharadas", "available": False}
            ],
            "instructions": [
                "Hierve agua y cocina la pasta según las instrucciones",
                "Mientras tanto, pica los tomates y el ajo",
                "En una sartén, calienta aceite y saltea el ajo",
                "Añade los tomates y cocina 10 minutos",
                "Sirve la pasta con la salsa"
            ],
            "nutrition": {
                "calories": 350,
                "protein": "12g",
                "carbs": "65g",
                "fat": "8g"
            },
            "servings": 2
        },
        {
            "name": "Ensalada Mixta",
            "description": "Ensalada fresca con ingredientes disponibles",
            "prep_time": "15 minutos",
            "difficulty": "Fácil",
            "ingredients_needed": [
                {"ingredient": "lechuga", "amount": "1 cabeza", "available": True},
                {"ingredient": "tomate", "amount": "2 unidades", "available": True},
                {"ingredient": "cebolla", "amount": "1/2 unidad", "available": True},
                {"ingredient": "aceite de oliva", "amount": "2 cucharadas", "available": False}
            ],
            "instructions": [
                "Lava y corta la lechuga en trozos",
                "Corta los tomates en rodajas",
                "Pica la cebolla finamente",
                "Mezcla todos los ingredientes",
                "Aliña con aceite, sal y pimienta"
            ],
            "nutrition": {
                "calories": 120,
                "protein": "4g",
                "carbs": "15g",
                "fat": "6g"
            },
            "servings": 2
        }
    ]
    
    return {
        "recipes": simple_recipes,
        "shopping_list": ["aceite de oliva", "sal", "pimienta"],
        "tips": [
            "Usa ingredientes frescos cuando sea posible",
            "Prepara las recetas en lotes para ahorrar tiempo",
            "Mantén especias básicas en tu despensa"
        ]
    }

@app.route('/plan', methods=['POST'])
def create_meal_plan():
    """
    Endpoint principal para generar recetas con ingredientes disponibles
    Recibe: available_ingredients, diet_type, restrictions, cuisine_type
    Retorna: JSON con recetas sugeridas
    """
    try:
        # Obtener datos del request
        data = request.get_json()
        
        available_ingredients = data.get('available_ingredients', '')
        diet_type = data.get('diet_type', 'Libre')
        restrictions = data.get('restrictions', 'Ninguna')
        cuisine_type = data.get('cuisine_type', 'Internacional')
        
        # Validar entrada
        if not available_ingredients or available_ingredients.strip() == '':
            return jsonify({
                'error': 'available_ingredients es requerido'
            }), 400
        
        # Intentar usar Gemini
        print("🤖 Intentando conectar con Gemini...")
        model = get_gemini_model()
        
        if model:
            try:
                print("📝 Creando prompt optimizado...")
                # Crear prompt optimizado
                prompt = create_meal_plan_prompt(available_ingredients, diet_type, restrictions, cuisine_type)
                
                print("🚀 Enviando request a Gemini (timeout: 15s)...")
                import time
                start_time = time.time()
                
                # Generar respuesta con timeout
                response = model.invoke([HumanMessage(content=prompt)])
                
                elapsed_time = time.time() - start_time
                print(f"⏱️ Tiempo de respuesta: {elapsed_time:.2f}s")
                
                print("📥 Respuesta recibida de Gemini")
                # Intentar parsear JSON de la respuesta
                response_text = response.content.strip()
                print(f"📄 Respuesta completa: '{response_text}'")
                print(f"📄 Longitud: {len(response_text)} caracteres")
                
                # Verificar si la respuesta está vacía
                if not response_text:
                    raise Exception("Respuesta vacía de Gemini")
                
                # Limpiar respuesta si tiene markdown
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0]
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0]
                
                # Limpiar espacios y saltos de línea
                response_text = response_text.strip()
                
                print(f"📄 JSON limpio: '{response_text[:200]}...'")
                
                # Verificar si sigue vacío después de limpiar
                if not response_text:
                    raise Exception("Respuesta vacía después de limpiar")
                
                # Parsear JSON
                recipes_data = json.loads(response_text)
                print("✅ JSON parseado correctamente")
                
                return jsonify({
                    'success': True,
                    'data': recipes_data,
                    'source': 'gemini',
                    'response_time': f"{elapsed_time:.2f}s"
                })
                
            except Exception as e:
                print(f"❌ Error con Gemini: {e}")
                print(f"❌ Respuesta que causó error: {response_text if 'response_text' in locals() else 'No disponible'}")
                # Retornar error en lugar de fallback
                return jsonify({
                    'success': False,
                    'error': f'Error procesando respuesta de Gemini: {str(e)}',
                    'source': 'gemini_error'
                }), 500
        
        # Si no hay modelo, retornar error
        return jsonify({
            'success': False,
            'error': 'No se pudo conectar con Gemini',
            'source': 'no_model'
        }), 500
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error interno: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de salud para verificar que el servidor funciona"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Food Planner',
        'version': '1.0.0'
    })

@app.route('/', methods=['GET'])
def root():
    """Endpoint raíz con información básica"""
    return jsonify({
        'message': 'AI Food Planner API - Generador de Recetas',
        'description': 'Genera recetas basadas en ingredientes disponibles',
        'endpoints': {
            'POST /plan': 'Generar recetas con ingredientes disponibles',
            'GET /health': 'Verificar salud del servicio'
        },
        'request_format': {
            'available_ingredients': 'string (requerido) - Lista de ingredientes disponibles',
            'diet_type': 'string (opcional) - Tipo de dieta (Libre, Vegetariano, Vegano, etc.)',
            'restrictions': 'string (opcional) - Alergias o restricciones',
            'cuisine_type': 'string (opcional) - Tipo de cocina (Internacional, Italiana, Asiática, etc.)'
        }
    })

if __name__ == '__main__':
    # Configuración para desarrollo
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    print(f"🍽️  AI Food Planner iniciando en puerto {port}")
    print(f"📋 Endpoint principal: http://localhost:{port}/plan")
    print(f"🔍 Health check: http://localhost:{port}/health")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
