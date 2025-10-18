# 🤖 Agente Híbrido com Browser Persistente

Um agente conversacional inteligente que combina navegação web automatizada com explicações contextuais usando Google Gemini API e browser-use.

## ✨ Características Principais

- 🌐 **Browser Persistente** - Mantém instância do Chrome aberta entre navegações
- 🧠 **Contexto Inteligente** - Lembra conversas e navegações anteriores
- 🔄 **Navegações Sequenciais** - Continua pesquisas de forma inteligente
- 💬 **Interface Conversacional** - Comunicação natural via terminal
- 🎯 **Análise Automática** - Explica resultados de forma clara e detalhada

## 🚀 Funcionalidades

### Comandos Principais
- `navegar: [tarefa]` - Navega na web e explica resultados
- `continuar: [tarefa]` - Continua navegação no browser atual
- `explicar: [pergunta]` - Apenas explicação (sem navegação)
- `historico` - Mostra histórico da conversa
- `browser` - Status do browser
- `testar_browser` - Testa conexão do browser
- `reiniciar_browser` - Reinicia browser (limpa cache)

### Recursos Avançados
- ✅ **Contexto de Conversa** - Usa histórico para respostas mais relevantes
- ✅ **Browser Persistente** - `keep_alive=True` mantém browser aberto
- ✅ **Recuperação Automática** - Reinicializa browser em caso de erro
- ✅ **Screenshots Automáticos** - Captura visual das páginas
- ✅ **Análise Inteligente** - Gemini analisa resultados da navegação

## 📋 Pré-requisitos

- Python 3.8+
- Google Chrome instalado
- Chave da API do Google Gemini

## 🛠️ Instalação

1. **Clone o repositório**
```bash
git clone <seu-repositorio>
cd newbrowser
```

2. **Instale as dependências**
```bash
pip install -r requirements.txt
```

3. **Configure a chave da API**
```bash
# Crie o arquivo .env
echo "GEMINI_API_KEY=sua_chave_aqui" > .env
```

## 🎯 Como Usar

### Executar o Agente
```bash
python agent_chat_hibrido_history_browser.py
```

### Exemplos de Uso

#### Navegação Básica
```
navegar: pesquise sobre a cotação do dólar
```

#### Navegação Sequencial
```
navegar: encontre preços do Bitcoin
continuar: agora compare com Ethereum
continuar: mostre gráficos de 30 dias
```

#### Conversa Contextual
```
explicar: o que você encontrou sobre Bitcoin?
```

#### Diagnóstico
```
browser          # Status do browser
testar_browser   # Testa conexão
reiniciar_browser # Reinicia se necessário
```

## 📁 Estrutura do Projeto

```
newbrowser/
├── agent_chat_hibrido_history_browser.py  # 🎯 Agente principal (RECOMENDADO)
├── agent_chat_hibrido_history.py          # Agente com contexto
├── agent_chat_hibrido.py                  # Agente conversacional básico
├── agent_simple.py                        # Agente híbrido simples
├── agent.py                               # Agente básico com API REST
├── requirements.txt                       # Dependências
├── .env                                   # Chaves de API (não versionado)
└── README.md                              # Este arquivo
```

## 🔧 Configuração Avançada

### Browser Persistente
O agente usa `keep_alive=True` para manter o browser aberto:
```python
browser = Browser(
    executable_path='C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    user_data_dir='%LOCALAPPDATA%\\Google\\Chrome\\User Data',
    profile_directory='Default',
    keep_alive=True,  # 🔑 Mantém browser aberto
    headless=False,   # Interface visível
    devtools=True     # Debug e monitoramento
)
```

### Contexto Inteligente
- **Histórico limitado**: Mantém últimos 10 itens para evitar token limit
- **Contexto de navegação**: Usa navegações anteriores para pesquisas mais relevantes
- **Análise contextual**: Gemini analisa resultados considerando conversa anterior

## 🐛 Solução de Problemas

### Browser não inicializa
```bash
# Verifique se o Chrome está instalado
# Use o comando de diagnóstico
testar_browser
```

### Timeouts em navegação
```bash
# Reinicie o browser
reiniciar_browser
```

### Erros de conexão
```bash
# Verifique sua chave da API no .env
# Teste a conexão
testar_browser
```

## 📊 Exemplo de Saída

```
🤖============================================================🤖
    AGENTE HÍBRIDO COM BROWSER PERSISTENTE
    (keep_alive=True - Browser permanece aberto)
🤖============================================================🤖

👋 Olá! Sou seu Agente Híbrido com Browser Persistente.
💡 Agora eu mantenho o browser aberto para navegações mais eficientes!

──────────────────────────────────────────────────
🤖 Você: navegar: pesquise sobre a cotação do dolar

🚀 NAVEGAÇÃO: pesquise sobre a cotação do dolar
==================================================
🌐 Inicializando browser persistente...
✅ Browser inicializado com keep_alive=True!
🔄 Browser permanecerá aberto entre navegações!

[INFO] Navegando para Google...
[INFO] Pesquisando "cotação do dolar"...
[INFO] Analisando resultados...

🧠 Analisando resultados...

✅ RESULTADO DA NAVEGAÇÃO:
==================================================
## Análise da Pesquisa sobre a Cotação do Dólar

**1. O que foi encontrado:**
- Cotação atual: R$ 5,45 (aproximadamente)
- Fonte: Wise.com
- Data: Informação atualizada

**2. Principais informações:**
- Taxa de câmbio USD/BRL
- Variação do dia
- Comparação com períodos anteriores

**3. Conclusões importantes:**
- Dólar está em alta/baixa
- Tendência de mercado
- Recomendações financeiras
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🙏 Agradecimentos

- [browser-use](https://github.com/browser-use/browser-use) - Automação de browser
- [Google Gemini API](https://ai.google.dev/) - IA conversacional
- [Python](https://python.org/) - Linguagem de programação

## 📞 Suporte

Se você encontrar algum problema ou tiver dúvidas:

1. Verifique a seção de [Solução de Problemas](#-solução-de-problemas)
2. Abra uma [Issue](../../issues) no GitHub
3. Consulte a [documentação do browser-use](https://docs.browser-use.com/)

---

**Desenvolvido com ❤️ para automação inteligente de navegação web**
