# Gestiona persona, historial de conversación y el cliente de LLM.

from __future__ import annotations

from cheapgpt.chat.conversation import Conversation, Message
from cheapgpt.chat.persona import MOODS, format_reply, system_prompt_for
from cheapgpt.llm.client import LLMClient

HELP_REPLY = (
    "Comandos: /ayuda (muestra esta ayuda) y /reiniciar (borra la conversacion).\n"
    "Humores del bot: " + ", ".join(MOODS) + "."
)
RESET_REPLY = "Conversacion reiniciada"


class CheapGPTBot:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm
        self._conversation = Conversation()

    def reply(self, message: str, mood: str) -> str:
        is_first_reply = len(self._conversation.messages) == 0
        self._conversation.add_user_message(message)
        raw_reply = self._llm.complete(system_prompt_for(mood), self._conversation.messages)
        formatted_reply = format_reply(raw_reply, mood, is_first_reply)
        self._conversation.add_bot_message(formatted_reply)
        return formatted_reply

    # Responde /ayuda y /reiniciar sin llamar al LLM. Devuelve None si el mensaje no es un comando.
    def handle_command(self, message: str) -> str | None:
        command = message.strip()
        if command == "/ayuda":
            reply = HELP_REPLY
        elif command == "/reiniciar":
            self._conversation.clear()
            reply = RESET_REPLY
        else:
            return None
        self._conversation.add_bot_message(reply)
        return reply

    @property
    def history(self) -> list[Message]:
        return self._conversation.messages
