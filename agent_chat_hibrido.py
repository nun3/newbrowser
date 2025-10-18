import requests
import json
from browser_use import Agent, ChatGoogle, Browser
from dotenv import load_dotenv
import asyncio
import os
import sys

load_dotenv()

class ConversationalHybridAgent:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        self.conversation_history = []
        
    def print_banner(self):
        """Exibe banner de boas-vindas"""
        print("🤖" + "=" * 60 + "🤖")
        print("    AGENTE CONVERSACIONAL HÍBRIDO - GEMINI + BROWSER")
        print("🤖" + "=" * 60 + "🤖")
        print("💡 Comandos especiais:")
        print("   • 'navegar: [tarefa]' - Navega na web e explica")
        print("   • 'explicar: [pergunta]' - Apenas explicação (sem navegação)")
        print("   • 'historico' - Mostra histórico da conversa")
        print("   • 'sair' ou 'quit' - Encerra o agente")
        print("   • Qualquer outra mensagem - Conversa direta com Gemini")
        print("🤖" + "=" * 60 + "🤖")
        
    async def ask_gemini(self, question, show_loading=True):
        """Faz pergunta direta ao Gemini via API REST"""
        try:
            if show_loading:
                print("🧠 Consultando Gemini...")
                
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
            print("🌐 Iniciando navegação na web...")
            
            # Configuração do browser-use com Gemini
            llm = ChatGoogle(
                model="gemini-2.0-flash", 
                api_key=self.gemini_api_key
            )
            
            # Cria agente para navegação
            agent = Agent(task=task, llm=llm)
            
            result = await agent.run()
            return result
            
        except Exception as e:
            return f"❌ Erro na navegação: {e}"
    
    async def handle_navigation_command(self, task):
        """Processa comando de navegação"""
        print(f"\n🚀 NAVEGAÇÃO: {task}")
        print("=" * 50)
        
        # Passo 1: Navegação
        navigation_result = await self.navigate_with_browser(task)
        
        # Passo 2: Análise com Gemini
        print("\n🧠 Analisando resultados...")
        analysis_prompt = f"""
        Analise os resultados da navegação web e crie uma explicação clara e detalhada em português.
        
        TAREFA: {task}
        RESULTADOS: {navigation_result}
        
        Explique de forma clara e útil:
        1. O que foi encontrado
        2. Principais informações
        3. Conclusões importantes
        4. Recomendações se aplicável
        """
        
        explanation = await self.ask_gemini(analysis_prompt, show_loading=False)
        
        # Salva na conversa
        self.conversation_history.append({
            "type": "navigation",
            "task": task,
            "result": explanation
        })
        
        return explanation
    
    async def handle_explanation_command(self, question):
        """Processa comando de explicação direta"""
        print(f"\n💭 EXPLICAÇÃO: {question}")
        print("=" * 50)
        
        response = await self.ask_gemini(question)
        
        # Salva na conversa
        self.conversation_history.append({
            "type": "explanation",
            "question": question,
            "result": response
        })
        
        return response
    
    def show_history(self):
        """Mostra histórico da conversa"""
        if not self.conversation_history:
            print("📝 Nenhuma conversa registrada ainda.")
            return
            
        print("\n📚 HISTÓRICO DA CONVERSA:")
        print("=" * 50)
        
        for i, entry in enumerate(self.conversation_history, 1):
            if entry["type"] == "navigation":
                print(f"\n{i}. 🌐 NAVEGAÇÃO: {entry['task']}")
                print(f"   📊 Resultado: {entry['result'][:100]}...")
            else:
                print(f"\n{i}. 💭 EXPLICAÇÃO: {entry['question']}")
                print(f"   💡 Resposta: {entry['result'][:100]}...")
    
    async def process_user_input(self, user_input):
        """Processa entrada do usuário"""
        user_input = user_input.strip()
        
        if user_input.lower() in ['sair', 'quit', 'exit']:
            return False
        
        elif user_input.lower() == 'historico':
            self.show_history()
            return True
            
        elif user_input.startswith('navegar:'):
            task = user_input[8:].strip()
            if task:
                result = await self.handle_navigation_command(task)
                print(f"\n✅ RESULTADO DA NAVEGAÇÃO:")
                print("=" * 50)
                print(result)
            else:
                print("❌ Por favor, especifique uma tarefa para navegação.")
            return True
            
        elif user_input.startswith('explicar:'):
            question = user_input[9:].strip()
            if question:
                result = await self.handle_explanation_command(question)
                print(f"\n✅ EXPLICAÇÃO:")
                print("=" * 50)
                print(result)
            else:
                print("❌ Por favor, faça uma pergunta.")
            return True
            
        else:
            # Conversa direta com Gemini
            print(f"\n💬 CONVERSA: {user_input}")
            print("=" * 50)
            result = await self.ask_gemini(user_input)
            print(f"\n🤖 Gemini:")
            print(result)
            
            # Salva na conversa
            self.conversation_history.append({
                "type": "conversation",
                "question": user_input,
                "result": result
            })
            return True
    
    async def start_conversation(self):
        """Inicia a conversa interativa"""
        self.print_banner()
        
        print("\n👋 Olá! Sou seu Agente Híbrido. Como posso ajudar hoje?")
        
        while True:
            try:
                print("\n" + "─" * 50)
                user_input = input("🤖 Você: ").strip()
                
                if not user_input:
                    continue
                
                should_continue = await self.process_user_input(user_input)
                
                if not should_continue:
                    print("\n👋 Até logo! Obrigado por usar o Agente Híbrido!")
                    break
                    
            except KeyboardInterrupt:
                print("\n\n👋 Encerrando agente... Até logo!")
                break
            except Exception as e:
                print(f"\n❌ Erro inesperado: {e}")
                print("🔄 Continuando conversa...")

async def main():
    agent = ConversationalHybridAgent()
    await agent.start_conversation()

if __name__ == "__main__":
    asyncio.run(main())