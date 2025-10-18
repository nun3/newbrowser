import requests
import json
from browser_use import Agent, ChatGoogle, Browser
from dotenv import load_dotenv
import asyncio
import os
import sys
from datetime import datetime

load_dotenv()

class PersistentBrowserHybridAgent:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        self.conversation_history = []
        self.max_context_length = 10
        self.browser = None
        self.browser_agent = None
        self.browser_llm = None
        self.browser_initialized = False
        
    def print_banner(self):
        """Exibe banner de boas-vindas"""
        print("🤖" + "=" * 60 + "🤖")
        print("    AGENTE HÍBRIDO COM BROWSER PERSISTENTE")
        print("    (keep_alive=True - Browser permanece aberto)")
        print("🤖" + "=" * 60 + "🤖")
        print("💡 Comandos especiais:")
        print("   • 'navegar: [tarefa]' - Navega na web e explica")
        print("   • 'continuar: [tarefa]' - Continua navegação no browser atual")
        print("   • 'explicar: [pergunta]' - Apenas explicação (sem navegação)")
        print("   • 'historico' - Mostra histórico da conversa")
        print("   • 'limpar' - Limpa o histórico da conversa")
        print("   • 'contexto' - Mostra o contexto atual")
        print("   • 'browser' - Status do browser")
        print("   • 'testar_browser' - Testa conexão do browser")
        print("   • 'reiniciar_browser' - Reinicia browser (limpa cache)")
        print("   • 'fechar_browser' - Fecha o browser atual")
        print("   • 'sair' ou 'quit' - Encerra o agente")
        print("   • Qualquer outra mensagem - Conversa com contexto")
        print("🤖" + "=" * 60 + "🤖")
        
    async def initialize_browser(self):
        """Inicializa o browser se ainda não foi criado"""
        if not self.browser_initialized:
            try:
                print("🌐 Inicializando browser persistente...")
                
                # Configuração do browser persistente
                self.browser = Browser(
                    executable_path='C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
                    user_data_dir='%LOCALAPPDATA%\\Google\\Chrome\\User Data',
                    profile_directory='Default',
                    keep_alive=True,  # CRUCIAL: Mantém browser aberto após conclusão do agente
                    headless=False,  # Mantém interface visível
                    window_size={'width': 1280, 'height': 720},  # Tamanho da janela
                    wait_between_actions=0.5,  # Aumenta tempo entre ações para evitar timeouts
                    minimum_wait_page_load_time=1.0,  # Aumenta tempo de espera para carregamento
                    wait_for_network_idle_page_load_time=1.0,  # Aumenta tempo de espera por rede
                    devtools=True,  # Mantém DevTools para debug e monitoramento
                    enable_default_extensions=False  # Desabilita extensões para evitar conflitos
                )
                
                # Configuração do LLM para browser
                self.browser_llm = ChatGoogle(
                    model="gemini-2.0-flash", 
                    api_key=self.gemini_api_key
                )
                
                self.browser_initialized = True
                print("✅ Browser inicializado com keep_alive=True!")
                print("🔄 Browser permanecerá aberto entre navegações!")
                
            except Exception as e:
                print(f"❌ Erro ao inicializar browser: {e}")
                return False
        
        return True
    
    async def close_browser(self):
        """Fecha o browser se estiver aberto"""
        if self.browser_initialized and self.browser:
            try:
                print("🔒 Fechando browser...")
                # O browser será fechado automaticamente quando o agente for finalizado
                self.browser_initialized = False
                self.browser = None
                self.browser_agent = None
                self.browser_llm = None
                print("✅ Browser fechado!")
            except Exception as e:
                print(f"❌ Erro ao fechar browser: {e}")
    
    def get_browser_status(self):
        """Retorna status do browser"""
        if self.browser_initialized and self.browser is not None:
            return "🟢 Browser ativo e pronto para navegação"
        else:
            return "🔴 Browser não inicializado"
    
    def build_conversation_context(self):
        """Constrói o contexto da conversa para o Gemini"""
        if not self.conversation_history:
            return ""
        
        # Pega os últimos itens para contexto (evita token limit)
        recent_history = self.conversation_history[-self.max_context_length:]
        
        context_parts = []
        context_parts.append("CONTEXTO DA CONVERSA:")
        context_parts.append("=" * 40)
        
        for i, entry in enumerate(recent_history, 1):
            if entry["type"] == "navigation":
                context_parts.append(f"{i}. 🌐 NAVEGAÇÃO: {entry['task']}")
                context_parts.append(f"   📊 Resultado: {entry['result'][:200]}...")
            elif entry["type"] == "explanation":
                context_parts.append(f"{i}. 💭 EXPLICAÇÃO: {entry['question']}")
                context_parts.append(f"   💡 Resposta: {entry['result'][:200]}...")
            elif entry["type"] == "conversation":
                context_parts.append(f"{i}. 💬 CONVERSA: {entry['question']}")
                context_parts.append(f"   🤖 Resposta: {entry['result'][:200]}...")
        
        context_parts.append("=" * 40)
        context_parts.append("Use este contexto para responder de forma consistente e relevante.")
        
        return "\n".join(context_parts)
    
    def build_navigation_context(self, task):
        """Constrói contexto específico para navegação"""
        context_parts = []
        
        # Adiciona contexto da conversa se houver
        conversation_context = self.build_conversation_context()
        if conversation_context:
            context_parts.append(conversation_context)
            context_parts.append("\n")
        
        # Adiciona contexto específico de navegação
        context_parts.append("CONTEXTO DE NAVEGAÇÃO:")
        context_parts.append("=" * 40)
        context_parts.append(f"TAREFA ATUAL: {task}")
        
        # Se há navegações anteriores, adiciona contexto
        navigation_history = [entry for entry in self.conversation_history if entry["type"] == "navigation"]
        if navigation_history:
            context_parts.append("\nNAVEGAÇÕES ANTERIORES:")
            for i, nav in enumerate(navigation_history[-3:], 1):  # Últimas 3 navegações
                context_parts.append(f"{i}. {nav['task']}")
                context_parts.append(f"   Resultado: {nav['result'][:150]}...")
        
        context_parts.append("=" * 40)
        context_parts.append("Use este contexto para navegações mais inteligentes e relevantes.")
        
        return "\n".join(context_parts)
    
    async def ask_gemini_with_context(self, question, show_loading=True):
        """Faz pergunta ao Gemini com contexto da conversa"""
        try:
            if show_loading:
                print("🧠 Consultando Gemini com contexto...")
            
            # Constrói o contexto da conversa
            context = self.build_conversation_context()
            
            # Monta a pergunta com contexto
            if context:
                full_question = f"""
{context}

PERGUNTA ATUAL: {question}

Por favor, responda considerando o contexto da conversa acima. Se a pergunta se refere a algo mencionado anteriormente, use essas informações para dar uma resposta mais precisa e relevante.
"""
            else:
                full_question = question
            
            headers = {
                'Content-Type': 'application/json',
                'X-goog-api-key': self.gemini_api_key
            }
            
            data = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": full_question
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
    
    async def ask_gemini(self, question, show_loading=True):
        """Faz pergunta direta ao Gemini (sem contexto)"""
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
    
    async def check_browser_status(self):
        """Verifica se o browser ainda está ativo"""
        if not self.browser_initialized or self.browser is None:
            return False
        
        # Tenta verificar se o browser ainda está respondendo
        try:
            # Se o browser tem um método para verificar status, usamos
            if hasattr(self.browser, 'is_connected'):
                return self.browser.is_connected()
            return True
        except:
            return False
    
    async def navigate_with_persistent_browser(self, task, is_continuation=False):
        """Navega na web usando browser persistente"""
        try:
            # Verifica se o browser ainda está ativo
            if not await self.check_browser_status():
                print("🔄 Browser não está ativo, reinicializando...")
                if not await self.initialize_browser():
                    return "❌ Não foi possível inicializar o browser"
            
            if is_continuation:
                print("🔄 Continuando navegação no browser atual...")
            else:
                print("🌐 Iniciando nova navegação...")
            
            # Constrói contexto para navegação
            navigation_context = self.build_navigation_context(task)
            
            # Cria agente com contexto
            enhanced_task = f"""
{navigation_context}

TAREFA DE NAVEGAÇÃO: {task}

Navegue na web considerando o contexto acima. Se esta é uma continuação de navegação anterior, use as informações já coletadas para aprofundar a pesquisa.
"""
            
            # Sempre cria um novo Agent para cada navegação (mais estável)
            # O browser permanece aberto graças ao keep_alive=True
            self.browser_agent = Agent(task=enhanced_task, llm=self.browser_llm, browser=self.browser)
            
            result = await self.browser_agent.run()
            
            # IMPORTANTE: Não fechamos o browser aqui para manter persistência
            return result
            
        except Exception as e:
            print(f"⚠️ Erro na navegação: {e}")
            
            # Verifica se é erro de timeout ou conexão
            if "timeout" in str(e).lower() or "websocket" in str(e).lower():
                print("🔄 Erro de timeout/conexão detectado. Reinicializando browser...")
            else:
                print("🔄 Erro geral detectado. Reinicializando browser...")
            
            # Tenta reinicializar o browser em caso de erro
            try:
                self.browser_initialized = False
                self.browser = None
                self.browser_agent = None
                
                if await self.initialize_browser():
                    print("✅ Browser reinicializado com sucesso!")
                    # Tenta novamente com o browser reinicializado
                    self.browser_agent = Agent(task=enhanced_task, llm=self.browser_llm, browser=self.browser)
                    result = await self.browser_agent.run()
                    return result
                else:
                    return f"❌ Não foi possível reinicializar o browser após erro: {e}"
            except Exception as retry_error:
                return f"❌ Erro na reinicialização do browser: {retry_error}"
    
    async def handle_navigation_command(self, task):
        """Processa comando de navegação"""
        print(f"\n🚀 NAVEGAÇÃO: {task}")
        print("=" * 50)
        
        # Passo 1: Navegação
        navigation_result = await self.navigate_with_persistent_browser(task, is_continuation=False)
        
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
            "result": explanation,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
        
        return explanation
    
    async def handle_continuation_command(self, task):
        """Processa comando de continuação de navegação"""
        print(f"\n🔄 CONTINUANDO NAVEGAÇÃO: {task}")
        print("=" * 50)
        
        if not self.browser_initialized:
            print("❌ Browser não está aberto. Use 'navegar:' para iniciar uma nova navegação.")
            return "❌ Browser não disponível"
        
        # Passo 1: Continuação da navegação
        navigation_result = await self.navigate_with_persistent_browser(task, is_continuation=True)
        
        # Passo 2: Análise com contexto
        print("\n🧠 Analisando resultados com contexto...")
        analysis_prompt = f"""
        Analise os resultados da navegação web considerando o contexto da conversa anterior.
        
        TAREFA: {task}
        RESULTADOS: {navigation_result}
        
        Use o contexto da conversa para:
        1. Explicar o que foi encontrado
        2. Conectar com informações anteriores
        3. Dar conclusões mais relevantes
        4. Sugerir próximos passos se aplicável
        """
        
        explanation = await self.ask_gemini_with_context(analysis_prompt, show_loading=False)
        
        # Salva na conversa
        self.conversation_history.append({
            "type": "navigation",
            "task": f"[CONTINUAÇÃO] {task}",
            "result": explanation,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
        
        return explanation
    
    async def handle_explanation_command(self, question):
        """Processa comando de explicação direta"""
        print(f"\n💭 EXPLICAÇÃO: {question}")
        print("=" * 50)
        
        response = await self.ask_gemini_with_context(question)
        
        # Salva na conversa
        self.conversation_history.append({
            "type": "explanation",
            "question": question,
            "result": response,
            "timestamp": datetime.now().strftime("%H:%M:%S")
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
            timestamp = entry.get('timestamp', 'N/A')
            if entry["type"] == "navigation":
                print(f"\n{i}. 🌐 NAVEGAÇÃO [{timestamp}]: {entry['task']}")
                print(f"   📊 Resultado: {entry['result'][:100]}...")
            elif entry["type"] == "explanation":
                print(f"\n{i}. 💭 EXPLICAÇÃO [{timestamp}]: {entry['question']}")
                print(f"   💡 Resposta: {entry['result'][:100]}...")
            else:
                print(f"\n{i}. 💬 CONVERSA [{timestamp}]: {entry['question']}")
                print(f"   🤖 Resposta: {entry['result'][:100]}...")
    
    def show_context(self):
        """Mostra o contexto atual que será enviado ao Gemini"""
        context = self.build_conversation_context()
        if context:
            print("\n🧠 CONTEXTO ATUAL:")
            print("=" * 50)
            print(context)
        else:
            print("📝 Nenhum contexto ainda.")
    
    def clear_history(self):
        """Limpa o histórico da conversa"""
        self.conversation_history = []
        print("🗑️ Histórico da conversa limpo!")
    
    async def process_user_input(self, user_input):
        """Processa entrada do usuário"""
        user_input = user_input.strip()
        
        if user_input.lower() in ['sair', 'quit', 'exit']:
            await self.close_browser()
            return False
        
        elif user_input.lower() == 'historico':
            self.show_history()
            return True
            
        elif user_input.lower() == 'contexto':
            self.show_context()
            return True
            
        elif user_input.lower() == 'limpar':
            self.clear_history()
            return True
            
        elif user_input.lower() == 'browser':
            print(f"\n🌐 STATUS DO BROWSER:")
            print("=" * 30)
            print(f"Status: {self.get_browser_status()}")
            print(f"Browser inicializado: {self.browser_initialized}")
            print(f"Browser objeto: {'Ativo' if self.browser is not None else 'None'}")
            print(f"Browser agent: {'Ativo' if self.browser_agent is not None else 'None'}")
            print(f"Browser LLM: {'Ativo' if self.browser_llm is not None else 'None'}")
            return True
            
        elif user_input.lower() == 'testar_browser':
            print(f"\n🧪 TESTANDO BROWSER:")
            print("=" * 30)
            if await self.check_browser_status():
                print("✅ Browser está ativo e funcionando!")
            else:
                print("❌ Browser não está ativo ou com problemas")
                print("🔄 Tente usar 'navegar:' para reinicializar")
            return True
            
        elif user_input.lower() == 'reiniciar_browser':
            print(f"\n🔄 REINICIANDO BROWSER:")
            print("=" * 30)
            await self.close_browser()
            print("🔄 Browser fechado. Inicializando novo...")
            if await self.initialize_browser():
                print("✅ Browser reinicializado com sucesso!")
            else:
                print("❌ Erro ao reinicializar browser")
            return True
            
        elif user_input.lower() == 'fechar_browser':
            await self.close_browser()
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
            
        elif user_input.startswith('continuar:'):
            task = user_input[10:].strip()
            if task:
                result = await self.handle_continuation_command(task)
                print(f"\n✅ RESULTADO DA CONTINUAÇÃO:")
                print("=" * 50)
                print(result)
            else:
                print("❌ Por favor, especifique uma tarefa para continuação.")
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
            # Conversa direta com contexto
            print(f"\n💬 CONVERSA: {user_input}")
            print("=" * 50)
            result = await self.ask_gemini_with_context(user_input)
            print(f"\n🤖 Gemini:")
            print(result)
            
            # Salva na conversa
            self.conversation_history.append({
                "type": "conversation",
                "question": user_input,
                "result": result,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
            return True
    
    async def start_conversation(self):
        """Inicia a conversa interativa"""
        self.print_banner()
        
        print("\n👋 Olá! Sou seu Agente Híbrido com Browser Persistente.")
        print("💡 Agora eu mantenho o browser aberto para navegações mais eficientes!")
        print("🌐 O browser será inicializado automaticamente na primeira navegação.")
        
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
                print("\n\n👋 Encerrando agente... Fechando browser...")
                await self.close_browser()
                break
            except Exception as e:
                print(f"\n❌ Erro inesperado: {e}")
                print("🔄 Continuando conversa...")

async def main():
    agent = PersistentBrowserHybridAgent()
    await agent.start_conversation()

if __name__ == "__main__":
    asyncio.run(main())