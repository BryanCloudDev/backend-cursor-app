# AI Food Planner - Backend

Planificador de comida con IA usando Flask + LangChain + Gemini.

## 🚀 Inicio Rápido

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno
```bash
# Copiar archivo de ejemplo
cp env_example.txt .env

# Editar .env y agregar tu API key de Gemini
GEMINI_API_KEY=tu_api_key_aqui
```

### 3. Ejecutar servidor
```bash
python app.py
```

El servidor estará disponible en `http://localhost:5000`

## 📋 Endpoints

### POST /plan
Crear plan de comidas personalizado.

**Request:**
```json
{
  "preferences": "Comida mediterránea",
  "dietary_restrictions": "Vegetariano",
  "meals_count": 3
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "plan": [
      {
        "meal": "Desayuno - Avena con frutas",
        "time": "08:00",
        "description": "Avena con fresas y miel",
        "ingredients": ["avena", "fresas", "miel", "leche"],
        "nutrition": {
          "calories": 350,
          "protein": "12g",
          "carbs": "45g",
          "fat": "8g"
        }
      }
    ],
    "total_calories": 1200,
    "tips": ["Bebe agua", "Come vegetales"]
  },
  "source": "gemini"
}
```

### GET /health
Verificar estado del servicio.

### GET /
Información básica de la API.

## 🔧 Características

- ✅ Integración con Google Gemini via LangChain
- ✅ Sistema de fallback local si Gemini no responde
- ✅ Respuestas en JSON
- ✅ CORS habilitado para frontend
- ✅ Manejo de errores robusto
- ✅ Código modular y comentado

## 🛠️ Desarrollo

El servidor se ejecuta en modo debug por defecto. Para producción:

```bash
DEBUG=False python app.py
```

## 📝 Notas

- Sin base de datos (estado stateless)
- Sin autenticación
- Fallback local garantiza funcionamiento sin API externa
