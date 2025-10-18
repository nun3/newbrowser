import requests
import json
from browser_use import Agent, ChatGoogle, Browser
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()

class HybridAgent:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        
    async def ask_gemini(self, question):
        """Faz pergunta direta ao Gemini via API REST"""
        try:
            headers = {
                'Content-Type': 'application/json',
                'X-goog-api-key': self.gemini_api_key
            }
            
            data = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": question
                            }
                        ]
                    }
                ]
            }
            
            print("🧠 Consultando Gemini para explicação...")
            response = requests.post(self.gemini_url, headers=headers, json=data)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    return result['candidates'][0]['content']['parts'][0]['text']
                else:
                    return "❌ Resposta inesperada da API Gemini"
            else:
                return f"❌ Erro HTTP {response.status_code}: {response.text}"
                
        except Exception as e:
            return f"❌ Erro ao consultar Gemini: {e}"
    
    async def navigate_with_browser(self, task):
        """Navega na web usando browser-use"""
        try:
            # Configuração do browser-use com Gemini
            llm = ChatGoogle(
                model="gemini-2.0-flash", 
                api_key=self.gemini_api_key
            )
            
            # Cria agente para navegação
            agent = Agent(task=task, llm=llm)
            
            print("🌐 Iniciando navegação com browser-use...")
            result = await agent.run()
            
            return result
            
        except Exception as e:
            return f"❌ Erro na navegação: {e}"
    
    async def create_explanation(self, navigation_result, original_task):
        """Cria explicação clara do que foi encontrado"""
        explanation_prompt = f"""
        Analise os resultados da navegação web e crie uma explicação clara e detalhada em português.
        
        TAREFA ORIGINAL: {original_task}
        
        RESULTADOS DA NAVEGAÇÃO:
        {navigation_result}
        
        Por favor, explique:
        1. O que foi encontrado na navegação
        2. Principais informações relevantes
        3. Conclusões importantes
        4. Recomendações se aplicável
        
        Seja claro, objetivo e útil para o usuário.
        """
        
        return await self.ask_gemini(explanation_prompt)
    
    async def run_hybrid_workflow(self, task):
        """Executa o fluxo completo: navegar + explicar"""
        print("🚀 Iniciando Agente Híbrido...")
        print(f"📋 Tarefa: {task}")
        print("=" * 50)
        
        # Passo 1: Navegação com browser-use
        print("\n🌐 FASE 1: Navegação Web")
        navigation_result = await self.navigate_with_browser(task)
        
        print("\n" + "=" * 50)
        print("📊 RESULTADOS DA NAVEGAÇÃO:")
        print("=" * 50)
        print(navigation_result)
        
        # Passo 2: Explicação com Gemini API REST
        print("\n🧠 FASE 2: Análise e Explicação")
        explanation = await self.create_explanation(navigation_result, task)
        
        print("\n" + "=" * 50)
        print("📝 EXPLICAÇÃO DETALHADA:")
        print("=" * 50)
        print(explanation)
        
        return {
            "navigation_result": navigation_result,
            "explanation": explanation
        }

async def main():
    # Exemplo de uso do agente híbrido
    agent = HybridAgent()
    
    # Tarefa que combina navegação e análise
    task = "Encontre informações sobre o preço atual do dólar em relação ao real e compare com dados históricos recentes"
    
    # Executa o fluxo completo
    results = await agent.run_hybrid_workflow(task)
    
    print("\n" + "=" * 50)
    print("✅ AGENTE HÍBRIDO CONCLUÍDO!")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())