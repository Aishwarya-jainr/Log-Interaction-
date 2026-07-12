import { useDispatch, useSelector } from 'react-redux';
import { useEffect, useRef, useState, useCallback } from 'react';
import {
  addUserMessage,
  addAssistantMessage,
  setLoading,
  setInputText,
} from '../store/chatSlice';
import {
  populateFromAI,
  setFollowUpSuggestions,
  setInteractionId,
  clearAiFilledFields,
} from '../store/interactionSlice';
import { chatAPI } from '../services/api';

export default function AIAssistantChat() {
  const dispatch = useDispatch();
  const { messages, isLoading, inputText } = useSelector((s) => s.chat);
  const interactionId = useSelector((s) => s.interaction.interactionId);
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => { scrollToBottom(); }, [messages, isLoading, scrollToBottom]);

  const handleSend = async () => {
    const text = inputText.trim();
    if (!text || isLoading) return;

    dispatch(addUserMessage(text));
    dispatch(setLoading(true));

    try {
      const { data } = await chatAPI.sendMessage(text, interactionId);

      // Auto-fill the form from extracted data
      if (data.extracted_data) {
        dispatch(populateFromAI(data.extracted_data));
        // Clear highlight after 3s
        setTimeout(() => dispatch(clearAiFilledFields()), 3000);
      }

      if (data.follow_up_suggestions?.length) {
        dispatch(setFollowUpSuggestions(data.follow_up_suggestions));
      }

      if (data.interaction_id) {
        dispatch(setInteractionId(data.interaction_id));
      }

      dispatch(addAssistantMessage(data.response));
    } catch (err) {
      const errMsg = err?.response?.data?.detail
        || err?.response?.data?.message
        || err?.message
        || 'Unknown error';
      console.error('Chat API error:', err);
      dispatch(
        addAssistantMessage(
          `⚠️ Error: ${errMsg}. Make sure the backend is running on port 8000 and your GROQ_API_KEY is set in backend/.env`
        )
      );
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const formatTime = (iso) => {
    return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chat-panel">
      {/* Header */}
      <div className="chat-panel-header">
        <div className="chat-panel-avatar">🤖</div>
        <div>
          <div className="chat-panel-title">AI Assistant</div>
          <div className="chat-panel-subtitle">Log interaction via chat</div>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages" id="chat-messages-container">
        {messages.map((msg) => (
          <div key={msg.id} className={`chat-message ${msg.role}`}>
            <div className="chat-bubble">{msg.text}</div>
            <div className="chat-timestamp">{formatTime(msg.timestamp)}</div>
          </div>
        ))}

        {/* Typing Indicator */}
        {isLoading && (
          <div className="chat-message assistant">
            <div className="typing-indicator">
              <div className="typing-dot" />
              <div className="typing-dot" />
              <div className="typing-dot" />
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <textarea
          id="chat-input-field"
          ref={textareaRef}
          className="chat-input"
          placeholder="Describe interaction..."
          value={inputText}
          onChange={(e) => dispatch(setInputText(e.target.value))}
          onKeyDown={handleKeyDown}
          rows={1}
          disabled={isLoading}
        />
        <button
          id="chat-send-btn"
          className="chat-send-btn"
          onClick={handleSend}
          disabled={isLoading || !inputText.trim()}
        >
          {isLoading ? (
            <span className="spinner" />
          ) : (
            <>⚡ Log</>
          )}
        </button>
      </div>
    </div>
  );
}
