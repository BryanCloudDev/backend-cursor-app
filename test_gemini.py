"""
Test simple para verificar conexión con Gemini
"""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Cargar variables de entorno
load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
print(f"API Key: {GEMINI_API_KEY[:10]}...")

try:
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.7
    )
    
    print("✅ Modelo inicializado")
    
    # Test simple
    response = model.invoke("Hola, ¿cómo estás?")
    print(f"Respuesta: {response.content}")
    
except Exception as e:
    print(f"❌ Error: {e}")
