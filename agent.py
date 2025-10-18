import requests
import json
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()

async def main():
    try:
        # Configuração da API REST do Google Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        
        headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': api_key
        }
        # Pergunta direta ao Gemini
        task = "Responda em português: compare o preço do dólar em relação ao real. Use informações atualizadas."
        
        data = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": task
                        }
                    ]
                }
            ]
        }
        
        print("🚀 Consultando o Gemini via API REST...")
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                content = result['candidates'][0]['content']['parts'][0]['text']
                print("✅ Resultado:")
                print(content)
            else:
                print("❌ Resposta inesperada da API")
                print(json.dumps(result, indent=2))
        else:
            print(f"❌ Erro HTTP {response.status_code}: {response.text}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    asyncio.run(main())