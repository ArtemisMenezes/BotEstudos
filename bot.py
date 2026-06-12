import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# Carregando as variáveis de ambiente do arquivo .env
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_TOKEN')
GEMINI_KEY = os.getenv('Gemini_API_Key')

# Configurando a chave API do Gemini

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel(
    'gemini-2.5-flash',
    system_instruction="Você é um assistente de estudo para o usuário, fornecendo respostas claras e concisas para suas perguntas. Se o usuário fizer uma pergunta, responda de forma informativa e útil. Se o usuário pedir para criar um teste, elabore um teste com base no assunto solicitado. Se o usuário pedir para criar um resumo, forneça um resumo claro e objetivo do assunto em questão."
    )

# Memória para armazenar o histórico de conversas

conversation_history = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde ao comando /start. do Telegram"""

    await update.message.reply_text("Olá sou seu Assistente de Estudos. Estou aqui para te auxiliar com suas dúvidas. Como posso te ajudar hoje?")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recebe a mensagem do aluno e envia para a IA."""
    id_user = update.message.from_user.id
    user_text = update.message.text

    # Verifica se o usuário já tem um histórico de conversa na memória
    if id_user not in conversation_history:
        # se não tiver, cria um novo histórico para o usuário
        conversation_history[id_user] = model.start_chat(history=[])

    # Pega o histórico de chat específico desse usuário
    chat = conversation_history[id_user]

    # avisa ao telegram que o bot está digitando
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')

    try:
        # envia a mensagem para a IA
        answer = await chat.send_message_async(user_text)
        
        # responde a mensagem do usuário com a resposta da IA
        await update.message.reply_text(answer.text)
        
    except Exception as e:
        print(f"Erro: {e}")
        await update.message.reply_text("Ops! Erro de conexão. Tente novamente mais tarde.")

def main():
    """Função principal que liga o Bot."""
    # conecta no Telegram usando o Token
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

   
    # Ouve o comando /start
    app.add_handler(CommandHandler("start", start))
    # Ouve as mensagens de texto e chama a função handle_message para processá-las
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot Funcionando. Vá para o Telegram e mande uma mensagem.")
    # mantém o bot rodando e ouvindo sem parar
    app.run_polling()

if __name__ == '__main__':
    main()